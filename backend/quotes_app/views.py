import csv
import json
import io
import requests
from bs4 import BeautifulSoup

from django.contrib.auth import authenticate
from django.http import HttpResponse, JsonResponse
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .models import Quote, Comment, Favourite, UserProfile
from .serializers import (
    RegisterSerializer, UserProfileSerializer,
    QuoteSerializer, CommentSerializer, FavouriteSerializer,
)

# ── Auth ──────────────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user  = serializer.save()
        token = Token.objects.create(user=user)
        return Response({'token': token.key, 'username': user.username},
                        status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'username': user.username})
    return Response({'error': 'Nieprawidłowy login lub hasło.'},
                    status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    request.user.auth_token.delete()
    return Response({'message': 'Wylogowano.'})


# ── User Profile ──────────────────────────────────────────────────────────────

@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile(request):
    prof = request.user.profile
    if request.method == 'GET':
        return Response(UserProfileSerializer(prof).data)
    serializer = UserProfileSerializer(prof, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ── Quotes ────────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticatedOrReadOnly])
def quotes_list(request):
    if request.method == 'GET':
        qs = Quote.objects.all()

        # Filtering
        author = request.query_params.get('author', '').strip()
        tag    = request.query_params.get('tag', '').strip()
        search = request.query_params.get('search', '').strip()

        if author:
            qs = qs.filter(author__icontains=author)
        if search:
            qs = qs.filter(text__icontains=search)
        if tag:
            # JSONField tag filtering – works with djongo/sqlite
            qs = [q for q in qs if tag.lower() in [t.lower() for t in q.tags]]

        serializer = QuoteSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

    # POST – user adds a quote
    serializer = QuoteSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save(added_by=request.user, source='user')
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'DELETE'])
@permission_classes([permissions.IsAuthenticatedOrReadOnly])
def quote_detail(request, pk):
    try:
        quote = Quote.objects.get(pk=pk)
    except Quote.DoesNotExist:
        return Response({'error': 'Nie znaleziono cytatu.'}, status=404)

    if request.method == 'GET':
        return Response(QuoteSerializer(quote, context={'request': request}).data)

    # DELETE – only owner or admin
    if quote.added_by != request.user and not request.user.is_staff:
        return Response({'error': 'Brak uprawnień.'}, status=403)
    quote.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ── Comments ──────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticatedOrReadOnly])
def comments(request, quote_pk):
    try:
        quote = Quote.objects.get(pk=quote_pk)
    except Quote.DoesNotExist:
        return Response({'error': 'Nie znaleziono cytatu.'}, status=404)

    if request.method == 'GET':
        serializer = CommentSerializer(quote.comments.all(), many=True)
        return Response(serializer.data)

    serializer = CommentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user, quote=quote)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def comment_delete(request, pk):
    try:
        comment = Comment.objects.get(pk=pk)
    except Comment.DoesNotExist:
        return Response(status=404)
    if comment.user != request.user and not request.user.is_staff:
        return Response({'error': 'Brak uprawnień.'}, status=403)
    comment.delete()
    return Response(status=204)


# ── Favourites ────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def favourites_list(request):
    favs = Favourite.objects.filter(user=request.user).select_related('quote')
    return Response(FavouriteSerializer(favs, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def favourite_toggle(request, quote_pk):
    try:
        quote = Quote.objects.get(pk=quote_pk)
    except Quote.DoesNotExist:
        return Response({'error': 'Nie znaleziono cytatu.'}, status=404)

    fav, created = Favourite.objects.get_or_create(user=request.user, quote=quote)
    if not created:
        fav.delete()
        return Response({'status': 'removed'})
    return Response({'status': 'added'}, status=201)


# ── Scraping ──────────────────────────────────────────────────────────────────

_scrape_cache = None

def do_scrape():
    global _scrape_cache
    if _scrape_cache is not None:
        return _scrape_cache

    quotes = []
    base_url = 'https://quotes.toscrape.com'
    url = base_url + '/page/1/'

    for _ in range(10):
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
        except Exception:
            break
        soup = BeautifulSoup(resp.text, 'html.parser')
        for div in soup.find_all('div', class_='quote'):
            text   = div.find('span', class_='text').get_text(strip=True)
            author = div.find('small', class_='author').get_text(strip=True)
            tags   = [t.get_text(strip=True) for t in div.find_all('a', class_='tag')]
            quotes.append({'text': text, 'author': author, 'tags': tags})
        nxt = soup.find('li', class_='next')
        if nxt:
            url = base_url + nxt.find('a')['href']
        else:
            break

    _scrape_cache = quotes
    return quotes


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def scrape_and_import(request):
    """Scrape quotes.toscrape.com and save to DB (skip duplicates)"""
    global _scrape_cache
    _scrape_cache = None  # force fresh scrape
    scraped = do_scrape()

    added = 0
    for q in scraped:
        if not Quote.objects.filter(text=q['text']).exists():
            Quote.objects.create(
                text=q['text'], author=q['author'],
                tags=q['tags'], source='scraped'
            )
            added += 1

    return Response({'scraped': len(scraped), 'added_to_db': added})


# ── Export ────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def export_csv(request):
    quotes = Quote.objects.all()
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="quotes.csv"'
    response.write('\ufeff')  # BOM for Excel

    writer = csv.writer(response)
    writer.writerow(['ID', 'Treść', 'Autor', 'Tagi', 'Źródło'])
    for q in quotes:
        writer.writerow([q.id, q.text, q.author, ', '.join(q.tags), q.source])

    return response


@api_view(['GET'])
@permission_classes([AllowAny])
def export_json_view(request):
    quotes = Quote.objects.all()
    data = [{'id': q.id, 'text': q.text, 'author': q.author,
             'tags': q.tags, 'source': q.source} for q in quotes]
    response = HttpResponse(
        json.dumps(data, ensure_ascii=False, indent=2),
        content_type='application/json; charset=utf-8'
    )
    response['Content-Disposition'] = 'attachment; filename="quotes.json"'
    return response


# ── Stats ─────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def stats(request):
    from django.contrib.auth.models import User
    return Response({
        'total_quotes':    Quote.objects.count(),
        'user_quotes':     Quote.objects.filter(source='user').count(),
        'scraped_quotes':  Quote.objects.filter(source='scraped').count(),
        'total_comments':  Comment.objects.count(),
        'total_users':     User.objects.count(),
        'total_favourites': Favourite.objects.count(),
    })
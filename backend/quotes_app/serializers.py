from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Quote, Comment, Favourite, UserProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model  = User
        fields = ['id', 'username', 'email', 'date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model  = User
        fields = ['username', 'email', 'password', 'password2']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError('Hasła nie są identyczne.')
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.get_or_create(user=user)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    username     = serializers.CharField(source='user.username', read_only=True)
    email        = serializers.CharField(source='user.email', read_only=True)
    date_joined  = serializers.DateTimeField(source='user.date_joined', read_only=True)
    quotes_count     = serializers.SerializerMethodField()
    favourites_count = serializers.SerializerMethodField()
    comments_count   = serializers.SerializerMethodField()

    class Meta:
        model  = UserProfile
        fields = [
            'username', 'email', 'date_joined',
            'bio', 'avatar',
            'quotes_count', 'favourites_count', 'comments_count',
        ]

    def get_quotes_count(self, obj):
        return obj.user.added_quotes.count()

    def get_favourites_count(self, obj):
        return obj.user.favourites.count()

    def get_comments_count(self, obj):
        return obj.user.comments.count()


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    avatar   = serializers.CharField(source='user.profile.avatar', read_only=True)

    class Meta:
        model  = Comment
        fields = ['id', 'username', 'avatar', 'text', 'created_at']
        read_only_fields = ['id', 'created_at']


class QuoteSerializer(serializers.ModelSerializer):
    added_by_username = serializers.CharField(
        source='added_by.username', read_only=True, default=None)
    comments_count = serializers.SerializerMethodField()
    is_favourite   = serializers.SerializerMethodField()
    comments       = CommentSerializer(many=True, read_only=True)

    class Meta:
        model  = Quote
        fields = [
            'id', 'text', 'author', 'tags', 'source',
            'added_by_username', 'created_at',
            'comments_count', 'is_favourite', 'comments',
        ]
        read_only_fields = ['id', 'created_at', 'source']

    def get_comments_count(self, obj):
        return obj.comments.count()

    def get_is_favourite(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favourited_by.filter(user=request.user).exists()
        return False


class FavouriteSerializer(serializers.ModelSerializer):
    quote = QuoteSerializer(read_only=True)

    class Meta:
        model  = Favourite
        fields = ['id', 'quote', 'created_at']
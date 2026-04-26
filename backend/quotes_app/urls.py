from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('auth/register/',  views.register,      name='register'),
    path('auth/login/',     views.login_view,     name='login'),
    path('auth/logout/',    views.logout_view,    name='logout'),

    # Profile
    path('profile/',        views.profile,        name='profile'),

    # Quotes
    path('quotes/',         views.quotes_list,    name='quotes-list'),
    path('quotes/<int:pk>/', views.quote_detail,  name='quote-detail'),

    # Comments
    path('quotes/<int:quote_pk>/comments/',        views.comments,        name='comments'),
    path('comments/<int:pk>/delete/',              views.comment_delete,  name='comment-delete'),

    # Favourites
    path('favourites/',                            views.favourites_list,    name='favourites'),
    path('quotes/<int:quote_pk>/favourite/',       views.favourite_toggle,   name='favourite-toggle'),

    # Scraping
    path('scrape/',         views.scrape_and_import, name='scrape'),

    # Export
    path('export/csv/',     views.export_csv,        name='export-csv'),
    path('export/json/',    views.export_json_view,  name='export-json'),

    # Stats
    path('stats/',          views.stats,             name='stats'),
]
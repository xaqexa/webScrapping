from django.db import models
from django.contrib.auth.models import User


class Quote(models.Model):
    """Cytat – może być ze scrapingu lub dodany przez użytkownika"""
    text    = models.TextField()
    author  = models.CharField(max_length=200)
    tags    = models.JSONField(default=list)
    source  = models.CharField(
        max_length=20,
        choices=[('scraped', 'Scraped'), ('user', 'User')],
        default='scraped'
    )
    added_by = models.ForeignKey(
        User, null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='added_quotes'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'"{self.text[:60]}..." – {self.author}'


class Comment(models.Model):
    """Komentarz użytkownika do cytatu"""
    quote   = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='comments')
    user    = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    text    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} on quote {self.quote.id}'


class Favourite(models.Model):
    """Ulubiony cytat użytkownika"""
    user  = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favourites')
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='favourited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'quote')

    def __str__(self):
        return f'{self.user.username} ♥ quote {self.quote.id}'


class UserProfile(models.Model):
    """Rozszerzony profil użytkownika"""
    user   = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio    = models.TextField(blank=True, default='')
    avatar = models.CharField(max_length=10, default='🧑')  # emoji avatar

    def __str__(self):
        return f'Profile of {self.user.username}'
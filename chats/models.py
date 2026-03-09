from django.db import models
from django.conf import settings
from likes.models import Match

User = settings.AUTH_USER_MODEL

class Message(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

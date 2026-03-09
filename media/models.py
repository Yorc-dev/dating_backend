from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Photo(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="photos/")
    is_main = models.BooleanField(default=False)

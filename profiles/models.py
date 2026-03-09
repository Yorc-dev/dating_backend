from django.contrib.gis.db import models
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

User = settings.AUTH_USER_MODEL

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    username = models.CharField(max_length=50)
    bio = models.TextField(blank=True)
    location = models.PointField(geography=True, null=True, blank=True)
    search_radius_km = models.PositiveIntegerField(default=10)
    last_online = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.username


# Автосоздание профиля при создании пользователя
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance, username=instance.username)

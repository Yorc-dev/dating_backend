from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Like(models.Model):
    from_user = models.ForeignKey(User, related_name="likes_from", on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name="likes_to", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("from_user", "to_user")


class Match(models.Model):
    users = models.ManyToManyField(User)
    created_at = models.DateTimeField(auto_now_add=True)

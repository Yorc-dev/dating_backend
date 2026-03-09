from django.urls import path
from .views import LikeView, MatchListView

urlpatterns = [
    path("like/<int:user_id>/", LikeView.as_view()),
    path("matches/", MatchListView.as_view()),
]

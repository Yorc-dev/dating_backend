from django.urls import path
from .views import ProfileMeView, UpdateLocationView, NearbyUsersView

urlpatterns = [
    path("me/", ProfileMeView.as_view()),
    path("location/", UpdateLocationView.as_view()),
    path("nearby/", NearbyUsersView.as_view()),
]

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import Profile
from .serializers import ProfileSerializer, ProfileLocationSerializer
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.geos import Point
from likes.models import Like

class ProfileMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        return Response(ProfileSerializer(profile).data)

    def put(self, request):
        profile = request.user.profile
        serializer = ProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class UpdateLocationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile = request.user.profile
        serializer = ProfileLocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.update(profile, serializer.validated_data)
        return Response({"status": "ok"})


class NearbyUsersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        if not profile.location:
            return Response({"error": "Location not set"}, status=400)

        point = profile.location
        radius = profile.search_radius_km * 1000

        qs = Profile.objects.exclude(user=request.user).filter(
            location__distance_lte=(point, radius)
        ).annotate(
            distance=Distance("location", point)
        )

        # исключаем уже лайкнутых
        liked_ids = Like.objects.filter(from_user=request.user).values_list("to_user_id", flat=True)
        qs = qs.exclude(user__id__in=liked_ids)

        qs = qs.order_by("distance")[:50]

        return Response(ProfileSerializer(qs, many=True).data)

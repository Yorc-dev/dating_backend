from rest_framework import serializers
from .models import Profile
from django.contrib.gis.geos import Point

class ProfileSerializer(serializers.ModelSerializer):
    lat = serializers.SerializerMethodField()
    lon = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = ("id", "username", "bio", "lat", "lon", "search_radius_km", "last_online")

    def get_lat(self, obj):
        return obj.location.y if obj.location else None

    def get_lon(self, obj):
        return obj.location.x if obj.location else None


class ProfileLocationSerializer(serializers.Serializer):
    lat = serializers.FloatField()
    lon = serializers.FloatField()

    def update(self, instance, validated_data):
        lat = validated_data["lat"]
        lon = validated_data["lon"]
        instance.location = Point(lon, lat)
        instance.save()
        return instance

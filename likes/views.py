from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.contrib.auth import get_user_model
from .models import Like, Match

User = get_user_model()

class LikeView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, user_id):
        from_user = request.user
        to_user = get_object_or_404(User, id=user_id)

        if from_user == to_user:
            return Response({"error": "Cannot like yourself"}, status=400)

        like, created = Like.objects.get_or_create(from_user=from_user, to_user=to_user)

        # проверяем взаимность
        if Like.objects.filter(from_user=to_user, to_user=from_user).exists():
            match_qs = Match.objects.filter(users=from_user).filter(users=to_user)
            if not match_qs.exists():
                match = Match.objects.create()
                match.users.set([from_user, to_user])

        return Response({"status": "ok"})


class MatchListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        matches = Match.objects.filter(users=request.user)
        result = []
        for m in matches:
            other = m.users.exclude(id=request.user.id).first()
            if other:
                result.append({
                    "match_id": m.id,
                    "user": {"id": other.id, "username": other.username}
                })
        return Response(result)

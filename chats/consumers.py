from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
import json
from django.contrib.auth import get_user_model
from apps.likes.models import Match
from .models import Message
from rest_framework_simplejwt.tokens import UntypedToken
from jwt import decode as jwt_decode
from django.conf import settings

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.match_id = self.scope["url_route"]["kwargs"]["match_id"]
        self.room_name = f"chat_{self.match_id}"

        token = self.scope['query_string'].decode().split('=')[-1]
        try:
            UntypedToken(token)
            self.user_id = jwt_decode(token, settings.SECRET_KEY, algorithms=["HS256"])["user_id"]
        except:
            await self.close()
            return

        self.user = await database_sync_to_async(User.objects.get)(id=self.user_id)

        match = await database_sync_to_async(Match.objects.get)(id=self.match_id)
        users_ids = await database_sync_to_async(lambda: list(match.users.values_list('id', flat=True)))()
        if self.user.id not in users_ids:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_name, self.channel_name)
        await self.accept()

    async def receive(self, text_data):
        data = json.loads(text_data)
        text = data.get("message")
        if not text:
            return

        # сохраняем сообщение
        match = await database_sync_to_async(Match.objects.get)(id=self.match_id)
        await database_sync_to_async(Message.objects.create)(match=match, sender=self.user, text=text)

        # отправляем всем в группе
        await self.channel_layer.group_send(
            self.room_name,
            {"type": "chat.message", "message": text, "sender": self.user.username}
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "message": event["message"],
            "sender": event["sender"]
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_name, self.channel_name)

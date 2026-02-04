from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path("ws/quiz/<str:room_code>/", consumers.QuizConsumer.as_asgi()),
]

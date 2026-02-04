import random
import string
from django.db import models
from django.contrib.auth.models import User

def generate_room_code():
    from .models import Room
    while True:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        if not Room.objects.filter(code=code).exists():
            return code

class Room(models.Model):
    code = models.CharField(max_length=10, unique=True, default=generate_room_code)
    player1 = models.ForeignKey(User, related_name="player1", on_delete=models.CASCADE)
    player2 = models.ForeignKey(User, related_name="player2", null=True, blank=True, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

    winner = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="won_rooms")

    def __str__(self):
        return self.code
class Question(models.Model):
    question = models.CharField(max_length=255)
    option1 = models.CharField(max_length=100)
    option2 = models.CharField(max_length=100)
    option3 = models.CharField(max_length=100)
    option4 = models.CharField(max_length=100)
    correct_answer = models.CharField(max_length=100)

    def __str__(self):
        return self.question
class RoomQuestion(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)

class PlayerScore(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.room.code} - {self.user.username} - {self.score}"



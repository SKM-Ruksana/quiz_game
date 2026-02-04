from django.contrib import admin
from .models import Room, Question, RoomQuestion, PlayerScore

admin.site.register(Room)
admin.site.register(Question)
admin.site.register(RoomQuestion)
admin.site.register(PlayerScore)

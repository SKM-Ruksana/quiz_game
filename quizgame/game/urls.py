from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),

    path('create-room/', views.create_room, name='create_room'),
    path('join-room/', views.join_room, name='join_room'),
    path('room/<str:code>/', views.room_wait, name='room_wait'),
    path('quiz/<str:code>/', views.quiz_view, name='quiz'),
    path('leaderboard/<str:code>/', views.leaderboard, name='leaderboard'),

]


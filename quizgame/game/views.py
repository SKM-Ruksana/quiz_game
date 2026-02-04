from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Room
import random
import string
from .models import Room, Question, RoomQuestion,PlayerScore
import random
import time
from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, RoomQuestion


def register_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        confirm = request.POST['confirm']

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(username=username, password=password)
        user.save()
        messages.success(request, "Registration successful. Please login.")
        return redirect('login')

    return render(request, 'register.html')


def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials")

    return render(request, 'login.html')


@login_required
def dashboard(request):
    return render(request, 'dashboard.html')


def logout_view(request):
    logout(request)
    return redirect('login')
@login_required
def create_room(request):
    room = Room.objects.create(player1=request.user, is_active=True)

    questions = list(Question.objects.all())
    selected = random.sample(questions, 15)

    for q in selected:
        RoomQuestion.objects.create(room=room, question=q)

    return redirect('room_wait', room.code)




@login_required
def join_room(request):
    if request.method == "POST":
        code = request.POST['code'].strip().upper()  # normalize code

        try:
            room = Room.objects.get(code=code)

            # Prevent same user joining his own room
            if room.player1 == request.user:
                messages.error(request, "You created this room. Wait for another player.")
                return redirect('join_room')

            # If player2 slot is empty → allow join
            if room.player2 is None:
                room.player2 = request.user
                room.save()
                return redirect('quiz', room.code)

            # If already joined
            elif room.player2 == request.user:
                return redirect('quiz', room.code)

            else:
                messages.error(request, "Room is already full")

        except Room.DoesNotExist:
            messages.error(request, "Invalid room code")

    return render(request, 'join_room.html')



@login_required
def room_wait(request, code):
    room = get_object_or_404(Room, code=code)

    if room.player2:
        return redirect('quiz', room.code)

    return render(request, 'room_wait.html', {'room': room})





import time
from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, RoomQuestion, PlayerScore

@login_required
def quiz_view(request, code):
    room = get_object_or_404(Room, code=code)
    room_questions = list(RoomQuestion.objects.filter(room=room))

    q_key = f"q_index_{code}"
    score_key = f"score_{code}"
    time_key = f"start_time_{code}"

    # initialize session for this room
    if q_key not in request.session:
        request.session[q_key] = 0
        request.session[score_key] = 0
        request.session[time_key] = time.time()

    q_index = request.session[q_key]

    # ⏱ TIME CHECK
    elapsed = time.time() - request.session[time_key]
    if elapsed >= 300:
        final_score = request.session[score_key]

        PlayerScore.objects.update_or_create(
            room=room,
            user=request.user,
            defaults={'score': final_score}
        )

        return redirect('leaderboard', code=code)

    # 🧮 QUESTION FINISHED CHECK
    if q_index >= len(room_questions):
        final_score = request.session[score_key]

        PlayerScore.objects.update_or_create(
            room=room,
            user=request.user,
            defaults={'score': final_score}
        )

        return redirect('leaderboard', code=code)

    current_question = room_questions[q_index].question

    if request.method == "POST":
        selected = request.POST.get('answer')
        correct = current_question.correct_answer

        if selected == correct:
            request.session[score_key] += 5

        request.session[q_key] += 1
        return redirect('quiz', code=code)

    remaining = 300 - int(elapsed)

    return render(request, 'quiz.html', {
        'question': current_question,
        'index': q_index + 1,
        'score': request.session[score_key],
        'remaining_time': remaining
    })


@login_required
def leaderboard(request, code):
    room = get_object_or_404(Room, code=code)
    scores = PlayerScore.objects.filter(room=room)

    winner = None

    if scores.count() == 2:
        p1, p2 = scores

        if p1.score > p2.score:
            winner = p1.user
        elif p2.score > p1.score:
            winner = p2.user
        else:
            winner = None  # draw

        # ✅ SAVE WINNER IN ROOM TABLE
        room.winner = winner
        room.is_active = False
        room.save()

    return render(request, 'leaderboard.html', {
        'scores': scores,
        'winner': winner.username if winner else "WAITING FOR OPPONENT"
    })



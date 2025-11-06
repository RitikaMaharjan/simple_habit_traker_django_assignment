from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from datetime import date
import json
from django.utils.timezone import now
from datetime import timedelta
from .permissions import IsOwner
from .forms import HabitForm, HabitRecordForm, UserUpdateForm, CustomPasswordChangeForm
from .models import Habit, HabitRecord

from rest_framework import viewsets
from .serializers import HabitSerializer, HabitRecordSerializer

# ===========================
# API ViewSets (DRF)
# ===========================

class HabitViewSet(viewsets.ModelViewSet):
    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    filterset_fields = ['name', 'created_at']
    permission_classes = [IsOwner]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

class HabitRecordViewSet(viewsets.ModelViewSet):
    queryset = HabitRecord.objects.all()
    serializer_class = HabitRecordSerializer

# ===========================
# Auth Views
# ===========================

def home(request):
    return render(request, 'tracker/home.html')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'tracker/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        messages.info(request, "You are already logged in.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = AuthenticationForm()

    return render(request, 'tracker/login.html', {'form': form})

# ===========================
# Habit Management
# ===========================

@login_required
def view_habits(request):
    habits = Habit.objects.filter(user=request.user).prefetch_related('records')
    habits = Habit.objects.filter(user=request.user)

    today = date.today()

    for habit in habits:
        # Check if record for today exists
        record, created = HabitRecord.objects.get_or_create(
            habit=habit,
            date=today,
            defaults={'completed': False}
        )
        # If created, it's automatically not completed

    # Pass habits to template as usual
    context = {'habits': habits}
    return render(request, 'tracker/view_habits.html', {'habits': habits})

@login_required
def add_habit(request):
    if request.method == 'POST':
        form = HabitForm(request.POST, request.FILES)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            return redirect('dashboard')
    else:
        form = HabitForm()
    return render(request, 'tracker/add_habit.html', {'form': form})

@login_required
def edit_habit(request, habit_id):
    habit = Habit.objects.get(id=habit_id, user=request.user)
    if request.method == 'POST':
        form = HabitForm(request.POST, request.FILES, instance=habit)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = HabitForm(instance=habit)
    return render(request, 'tracker/edit_habit.html', {'form': form})

@login_required
def delete_habit(request, habit_id):
    habit = Habit.objects.get(id=habit_id, user=request.user)
    if request.method == 'POST':
        habit.delete()
        return redirect('dashboard')
    return render(request, 'tracker/delete_habit.html', {'habit': habit})

@login_required
def mark_habit_complete(request, habit_id):
    if request.method == 'POST':
        habit = Habit.objects.filter(id=habit_id, user=request.user).first()
        if habit:
            today = date.today()
            record, created = HabitRecord.objects.get_or_create(habit=habit, date=today)
            record.completed = True
            record.save()
            messages.success(request, f"{habit.name} marked as complete for today!")
        else:
            messages.error(request, "Habit not found.")
    return redirect('view_habits') 

def mark_incomplete_habits():
    today = now().date()
    habits = Habit.objects.all()
    for habit in habits:
        if not HabitRecord.objects.filter(habit=habit, date=today).exists():
            HabitRecord.objects.create(habit=habit, date=today, completed=False)
            
@login_required
def view_streaks(request):
    habits = Habit.objects.filter(user=request.user).prefetch_related('records')

    streaks = []
    for habit in habits:
        records = habit.records.order_by('date')

        current_streak = 0
        longest_streak = 0
        last_date = None

        for record in records:
            if record.completed:
                if last_date and (record.date - last_date).days == 1:
                    current_streak += 1
                else:
                    current_streak = 1
                longest_streak = max(longest_streak, current_streak)
                last_date = record.date
            else:
                current_streak = 0
                last_date = None

        streaks.append({
            'habit': habit,
            'current_streak': current_streak,
            'longest_streak': longest_streak,
        })

    return render(request, 'tracker/view_streaks.html', {'streaks': streaks})

@login_required
def filter_records(request):
    habits = Habit.objects.filter(user=request.user)
    records = HabitRecord.objects.filter(habit__user=request.user)

    habit_id = request.GET.get('habit')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    completed = request.GET.get('completed')

    if habit_id:
        records = records.filter(habit_id=habit_id)

    if start_date:
        records = records.filter(date__gte=start_date)

    if end_date:
        records = records.filter(date__lte=end_date)

    if completed == 'true':
        records = records.filter(completed=True)
    elif completed == 'false':
        records = records.filter(completed=False)

    return render(request, 'tracker/filter_records.html', {
        'habits': habits,
        'records': records,
    })

# ===========================
# Dashboard View
# ===========================

@login_required(login_url='/login/')
def dashboard(request):
    user = request.user
    today = date.today()

    habits = Habit.objects.filter(user=user)
    selected_date = request.GET.get('date')
    selected_status = request.GET.get('status')

    records = HabitRecord.objects.filter(habit__user=user)
    if selected_date:
        records = records.filter(date=selected_date)
    if selected_status == 'completed':
        records = records.filter(completed=True)
    elif selected_status == 'incomplete':
        records = records.filter(completed=False)

    habits_with_streak = [(habit, habit.current_streak()) for habit in habits]

    reminders = [habit for habit in habits if not HabitRecord.objects.filter(habit=habit, date=today).exists()]

    # Chart data
    completed_count = records.filter(completed=True).count()
    incomplete_count = records.filter(completed=False).count()
    chart_data = {
        "labels": ["Completed", "Not Completed"],
        "data": [completed_count, incomplete_count],
    }

    return render(request, 'tracker/dashboard.html', {
        'habits': habits,
        'records': records,
        'selected_date': selected_date,
        'selected_status': selected_status,
        'habits_with_streak': habits_with_streak,
        'reminders': reminders,
        'chart_data': json.dumps(chart_data),  # ✔️ ensure it's JSON string
    })

# ===========================
# Profile View
# ===========================

@login_required
def profile(request):
    user = request.user
    habits = Habit.objects.filter(user=user)
    total_habits = habits.count()

    longest_streaks = {}
    for habit in habits:
        if hasattr(habit, 'longest_streak'):
            longest_streaks[habit.name] = habit.longest_streak()
        else:
            longest_streaks[habit.name] = habit.current_streak()

    total_records = HabitRecord.objects.filter(habit__user=user).count()
    completed_records = HabitRecord.objects.filter(habit__user=user, completed=True).count()
    completion_rate = (completed_records / total_records) * 100 if total_records else 0

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=user)
        pass_form = CustomPasswordChangeForm(user, request.POST)

        if user_form.is_valid() and pass_form.is_valid():
            user_form.save()
            updated_user = pass_form.save()
            update_session_auth_hash(request, updated_user)
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=user)
        pass_form = CustomPasswordChangeForm(user)

    context = {
        'user': user,
        'total_habits': total_habits,
        'longest_streaks': longest_streaks,
        'completion_rate': round(completion_rate, 2),
        'user_form': user_form,
        'pass_form': pass_form,
    }

    return render(request, 'tracker/profile.html', context)

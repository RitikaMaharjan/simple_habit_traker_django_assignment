from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta, date
from django.utils import timezone


class Habit(models.Model):
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tracker_habits', null=True, blank=True)
    name = models.CharField(max_length=100, default="Unnamed Habit")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='habit_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reminder_time = models.TimeField(null=True, blank=True)
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES, default='daily')

    def __str__(self):
        return self.name

    def current_streak(self):
        records = self.records.filter(completed=True).order_by('-date')
        streak = 0
        today = date.today()

        for record in records:
            if record.date == today - timedelta(days=streak):
                streak += 1
            else:
                break
        return streak

class HabitRecord(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='records')
    date = models.DateField()
    completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.habit.name} on {self.date}: {'Done' if self.completed else 'Not Done'}"

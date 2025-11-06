from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from tracker.models import Habit
from django.contrib.auth.models import User
from datetime import date

class Command(BaseCommand):
    help = 'Send daily habit reminder emails'

    def handle(self, *args, **kwargs):
        today = date.today()
        users = User.objects.all()

        for user in users:
            habits = Habit.objects.filter(user=user)
            if habits.exists() and user.email:
                habit_names = '\n'.join(habit.name for habit in habits)
                message = f"Hi {user.username},\n\nHere's your reminder to complete your habits today ({today}):\n\n{habit_names}"
                
                send_mail(
                    'Your Daily Habit Reminder',
                    message,
                    'noreply@habits.com',
                    [user.email],
                    fail_silently=False,
                )

        self.stdout.write(self.style.SUCCESS('Reminder emails sent.'))

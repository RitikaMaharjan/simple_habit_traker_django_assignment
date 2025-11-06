from django import forms
from .models import Habit
from .models import HabitRecord
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ['name', 'description', 'image', 'reminder_time', 'frequency']




class HabitRecordForm(forms.ModelForm):
    class Meta:
        model = HabitRecord
        fields = ['habit', 'date', 'completed']
        widgets = {
    'habit': forms.HiddenInput(),
    'date': forms.HiddenInput(),
    'completed': forms.CheckboxInput(),
}
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']


class CustomPasswordChangeForm(PasswordChangeForm):
    pass  # You can customize it if needed
        




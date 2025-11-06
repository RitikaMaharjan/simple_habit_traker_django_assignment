from rest_framework import serializers
from .models import Habit
from .models import HabitCompletion


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = ['id', 'user', 'name', 'description','image', 'created_at', 'is_active']
        read_only_fields = ['id', 'user', 'created_at']

class HabitCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitCompletion
        fields = ['id', 'habit', 'date', 'completed']


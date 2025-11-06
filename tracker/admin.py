from django.contrib import admin
from .models import Habit, HabitRecord

@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'frequency', 'created_at')
    search_fields = ('name', 'user__username')
    list_filter = ('frequency', 'created_at')

@admin.register(HabitRecord)
class HabitRecordAdmin(admin.ModelAdmin):
    list_display = ('habit', 'date', 'completed')
    search_fields = ('habit__name',)
    list_filter = ('date', 'completed')

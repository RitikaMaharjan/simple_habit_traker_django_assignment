from django.urls import path
from .views import (
    home, register, login_view, profile, dashboard,
    add_habit, edit_habit, delete_habit,
    view_habits, view_streaks, filter_records, mark_habit_complete,
)

urlpatterns = [
    path('', home, name='home'),
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('profile/', profile, name='profile'),
    path('dashboard/', dashboard, name='dashboard'),
    path('add/', add_habit, name='add_habit'),
    path('edit/<int:habit_id>/', edit_habit, name='edit_habit'),
    path('delete/<int:habit_id>/', delete_habit, name='delete_habit'),
    path('complete/<int:habit_id>/', mark_habit_complete, name='mark_habit_complete'),
    path('habits/', view_habits, name='view_habits'),
    path('streaks/', view_streaks, name='view_streaks'),
    path('filter/', filter_records, name='filter_records'),
]

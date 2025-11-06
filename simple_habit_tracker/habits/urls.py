from django.urls import path
from .views import HabitListCreateView, HabitDetailView
from .views import HabitCompletionView

urlpatterns = [
    path('', HabitListCreateView.as_view(), name='habit-list-create'),
    path('<int:pk>/', HabitDetailView.as_view(), name='habit-detail'),
    path('completions/', HabitCompletionView.as_view(), name='habit-completion'),
]





from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import HabitViewSet, HabitRecordViewSet

router = DefaultRouter()
router.register(r'habits', HabitViewSet)
router.register(r'habitrecords', HabitRecordViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

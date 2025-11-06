from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),

    # API routes
    path('api/tracker/', include('tracker.api_urls')),
    path('api/users/', include('users.urls')),
    path('api/habits/', include('habits.urls')),

    # Redirect /api/ to Swagger UI (optional)
    path('api/', lambda request: redirect('swagger-ui')),

    # API docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/docs/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # Frontend routes (includes your homepage)
    path('', include('tracker.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

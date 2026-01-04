# mindcompanion/urls.py
from django.contrib import admin
from django.urls import path, include

# ADD THESE:
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('chat/', include('apps.chatapp.urls')),
    path('mood/', include('apps.mood.urls')),
]

# Serve media in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

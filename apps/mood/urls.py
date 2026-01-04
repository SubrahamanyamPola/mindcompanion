from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/mood-series', views.api_mood_series, name='api_mood_series'),
]

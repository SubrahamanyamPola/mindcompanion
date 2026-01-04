from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_page, name='chat_page'),
    path('api/chat', views.api_chat, name='api_chat'),
    path('api/camera-emotion', views.api_camera_emotion, name='api_camera_emotion'),
]

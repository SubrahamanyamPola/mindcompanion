from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),          # edit form (what you see now)
    path('me/', views.profile_detail, name='profile_detail'),      # NEW overview page
]

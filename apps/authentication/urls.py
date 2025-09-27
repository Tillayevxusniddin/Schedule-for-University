# apps/authentication/urls.py

from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'authentication'

urlpatterns = [
    # Custom authentication views
    path('login/', views.custom_login_view, name='custom_login'),
    path('logout/', views.custom_logout_view, name='custom_logout'),
    path('profile/', views.profile_view, name='profile'),
    path('change-password/', views.change_password_view, name='change_password'),
    
    # AJAX endpoints
    path('api/check-username/', views.check_username_availability, name='check_username'),
]

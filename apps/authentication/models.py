# apps/authentication/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    """
    Django'ning standart User modelini kengaytiruvchi maxsus foydalanuvchi modeli.
    Foydalanuvchining rolini (admin, teacher, student) saqlash uchun 'role' maydoni qo'shilgan.
    """
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
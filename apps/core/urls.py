# apps/core/urls.py

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # API endpoints
    path('api/faculties/', views.api_faculties, name='api_faculties'),
    path('api/faculties/<int:faculty_id>/groups/', views.api_groups_by_faculty, name='api_groups_by_faculty'),
    path('api/faculties/<int:faculty_id>/teachers/', views.api_teachers_by_faculty, name='api_teachers_by_faculty'),
    path('api/faculties/<int:faculty_id>/lessons/', views.api_lessons_by_faculty, name='api_lessons_by_faculty'),
    path('api/rooms/available/', views.api_available_rooms, name='api_available_rooms'),
    path('api/schedule/conflicts/', views.api_schedule_conflicts, name='api_schedule_conflicts'),
    
    # Public views
    path('public-schedule/', views.public_schedule_view, name='public_schedule'),
    path('statistics/', views.statistics_view, name='statistics'),
    path('search/', views.search_view, name='search'),
]

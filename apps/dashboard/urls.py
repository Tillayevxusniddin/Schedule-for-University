# apps/dashboard/urls.py

from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Authentication redirect for compatibility
    path('login/', views.login_redirect_view, name='login'),
    
    # Dashboard URLs
    path('', views.dashboard_view, name='home'),
    path('student/', views.student_dashboard_view, name='student_dashboard'),
    path('teacher/', views.teacher_dashboard_view, name='teacher_dashboard'),
    path('admin/', views.admin_dashboard_view, name='admin_dashboard'),
    
    # Legacy compatibility URLs
    path('student/schedule/', views.student_schedule_view, name='student'),
    path('teacher/schedule/', views.teacher_schedule_view, name='teacher'),
    
    # Additional dashboard views
    path('calendar/', views.schedule_calendar_view, name='calendar'),
    path('weekly/', views.weekly_overview_view, name='weekly'),
    
    # Admin CRUD URLs
    path('admin/manage/', views.admin_manage_view, name='admin_manage'),
    
    # Faculty Management
    path('admin/faculties/', views.faculty_list_view, name='faculty_list'),
    path('admin/faculties/add/', views.faculty_add_view, name='faculty_add'),
    path('admin/faculties/<int:pk>/edit/', views.faculty_edit_view, name='faculty_edit'),
    path('admin/faculties/<int:pk>/delete/', views.faculty_delete_view, name='faculty_delete'),
    
    # Group Management
    path('admin/groups/', views.group_list_view, name='group_list'),
    path('admin/groups/add/', views.group_add_view, name='group_add'),
    path('admin/groups/<int:pk>/edit/', views.group_edit_view, name='group_edit'),
    path('admin/groups/<int:pk>/delete/', views.group_delete_view, name='group_delete'),
    
    # Teacher Management
    path('admin/teachers/', views.teacher_list_view, name='teacher_list'),
    path('admin/teachers/add/', views.teacher_add_view, name='teacher_add'),
    path('admin/teachers/<int:pk>/edit/', views.teacher_edit_view, name='teacher_edit'),
    path('admin/teachers/<int:pk>/delete/', views.teacher_delete_view, name='teacher_delete'),
    
    # Student Management
    path('admin/students/', views.student_list_view, name='student_list'),
    path('admin/students/add/', views.student_add_view, name='student_add'),
    path('admin/students/<int:pk>/edit/', views.student_edit_view, name='student_edit'),
    path('admin/students/<int:pk>/delete/', views.student_delete_view, name='student_delete'),
    
    # Lesson Management
    path('admin/lessons/', views.lesson_list_view, name='lesson_list'),
    path('admin/lessons/add/', views.lesson_add_view, name='lesson_add'),
    path('admin/lessons/<int:pk>/edit/', views.lesson_edit_view, name='lesson_edit'),
    path('admin/lessons/<int:pk>/delete/', views.lesson_delete_view, name='lesson_delete'),
    
    # Room Management
    path('admin/rooms/', views.room_list_view, name='room_list'),
    path('admin/rooms/add/', views.room_add_view, name='room_add'),
    path('admin/rooms/<int:pk>/edit/', views.room_edit_view, name='room_edit'),
    path('admin/rooms/<int:pk>/delete/', views.room_delete_view, name='room_delete'),
    
    # Schedule Management
    path('admin/schedules/', views.schedule_list_view, name='schedule_list'),
    path('admin/schedules/add/', views.schedule_add_view, name='schedule_add'),
    path('admin/schedules/<int:pk>/edit/', views.schedule_edit_view, name='schedule_edit'),
    path('admin/schedules/<int:pk>/delete/', views.schedule_delete_view, name='schedule_delete'),
]
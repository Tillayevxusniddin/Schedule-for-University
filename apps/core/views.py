# apps/core/views.py

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Prefetch
from django.core.paginator import Paginator
from django.contrib.admin.views.decorators import staff_member_required
from datetime import datetime, timedelta
import json

from .models import (
    Faculty, Group, Room, Lesson, Student, Teacher, 
    Schedule, Admin
)

# API Views for AJAX requests

@require_http_methods(["GET"])
def api_faculties(request):
    """
    API endpoint to get all faculties.
    """
    faculties = Faculty.objects.all().values('id', 'name')
    return JsonResponse({
        'success': True,
        'faculties': list(faculties)
    })

@require_http_methods(["GET"])
def api_groups_by_faculty(request, faculty_id):
    """
    API endpoint to get groups by faculty.
    """
    try:
        faculty = get_object_or_404(Faculty, id=faculty_id)
        groups = faculty.groups.all().values('id', 'name', 'course_year')
        return JsonResponse({
            'success': True,
            'groups': list(groups)
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@require_http_methods(["GET"])
def api_teachers_by_faculty(request, faculty_id):
    """
    API endpoint to get teachers by faculty.
    """
    try:
        faculty = get_object_or_404(Faculty, id=faculty_id)
        teachers = faculty.teachers.all().values(
            'id', 'first_name', 'last_name', 'position'
        )
        return JsonResponse({
            'success': True,
            'teachers': list(teachers)
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@require_http_methods(["GET"])
def api_lessons_by_faculty(request, faculty_id):
    """
    API endpoint to get lessons by faculty.
    """
    try:
        faculty = get_object_or_404(Faculty, id=faculty_id)
        lessons = faculty.lessons.all().values(
            'id', 'name', 'lesson_type', 'credits'
        )
        return JsonResponse({
            'success': True,
            'lessons': list(lessons)
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@require_http_methods(["GET"])
def api_available_rooms(request):
    """
    API endpoint to check room availability for a specific time slot.
    """
    day_of_week = request.GET.get('day_of_week')
    time_slot = request.GET.get('time_slot')
    academic_year = request.GET.get('academic_year', '2025-2026')
    semester = request.GET.get('semester', '1')
    exclude_schedule_id = request.GET.get('exclude_schedule_id')
    
    if not day_of_week or not time_slot:
        return JsonResponse({
            'success': False,
            'error': 'Day of week and time slot are required'
        })
    
    # Get occupied rooms for the time slot
    occupied_rooms_query = Schedule.objects.filter(
        day_of_week=day_of_week,
        time_slot=time_slot,
        academic_year=academic_year,
        semester=semester,
        is_active=True
    )
    
    if exclude_schedule_id:
        occupied_rooms_query = occupied_rooms_query.exclude(id=exclude_schedule_id)
    
    occupied_room_ids = occupied_rooms_query.values_list('room_id', flat=True)
    
    # Get available rooms
    available_rooms = Room.objects.exclude(
        id__in=occupied_room_ids
    ).values('id', 'number', 'room_type', 'capacity', 'has_projector', 'has_computer')
    
    return JsonResponse({
        'success': True,
        'available_rooms': list(available_rooms)
    })

@login_required
@require_http_methods(["GET"])
def api_schedule_conflicts(request):
    """
    API endpoint to check for schedule conflicts.
    """
    group_id = request.GET.get('group_id')
    teacher_id = request.GET.get('teacher_id')
    room_id = request.GET.get('room_id')
    day_of_week = request.GET.get('day_of_week')
    time_slot = request.GET.get('time_slot')
    academic_year = request.GET.get('academic_year', '2025-2026')
    semester = request.GET.get('semester', '1')
    exclude_schedule_id = request.GET.get('exclude_schedule_id')
    
    conflicts = []
    
    if not all([group_id, teacher_id, room_id, day_of_week, time_slot]):
        return JsonResponse({
            'success': False,
            'error': 'All parameters are required'
        })
    
    base_query = Schedule.objects.filter(
        day_of_week=day_of_week,
        time_slot=time_slot,
        academic_year=academic_year,
        semester=semester,
        is_active=True
    )
    
    if exclude_schedule_id:
        base_query = base_query.exclude(id=exclude_schedule_id)
    
    # Check room conflict
    room_conflict = base_query.filter(room_id=room_id).first()
    if room_conflict:
        conflicts.append({
            'type': 'room',
            'message': f'Xona {room_conflict.room.number} bu vaqtda band',
            'conflicting_schedule': str(room_conflict)
        })
    
    # Check teacher conflict
    teacher_conflict = base_query.filter(teacher_id=teacher_id).first()
    if teacher_conflict:
        conflicts.append({
            'type': 'teacher',
            'message': f'O\'qituvchi bu vaqtda band',
            'conflicting_schedule': str(teacher_conflict)
        })
    
    # Check group conflict
    group_conflict = base_query.filter(group_id=group_id).first()
    if group_conflict:
        conflicts.append({
            'type': 'group',
            'message': f'Guruh bu vaqtda band',
            'conflicting_schedule': str(group_conflict)
        })
    
    return JsonResponse({
        'success': True,
        'has_conflicts': len(conflicts) > 0,
        'conflicts': conflicts
    })

# Public Information Views

def public_schedule_view(request):
    """
    Public view for browsing schedules without authentication.
    """
    faculties = Faculty.objects.all()
    groups = Group.objects.select_related('faculty').all()
    
    selected_group_id = request.GET.get('group')
    selected_day = request.GET.get('day', 'monday')
    
    schedule_entries = []
    selected_group = None
    
    if selected_group_id:
        try:
            selected_group = get_object_or_404(Group, id=selected_group_id)
            schedule_entries = Schedule.objects.filter(
                group=selected_group,
                day_of_week=selected_day,
                academic_year='2025-2026',
                semester='1',
                is_active=True
            ).select_related('lesson', 'teacher', 'room').order_by('time_slot')
        except Group.DoesNotExist:
            pass
    
    context = {
        'faculties': faculties,
        'groups': groups,
        'schedule_entries': schedule_entries,
        'selected_group': selected_group,
        'selected_day': selected_day,
        'days_of_week': {
            'monday': 'Dushanba',
            'tuesday': 'Seshanba',
            'wednesday': 'Chorshanba',
            'thursday': 'Payshanba',
            'friday': 'Juma',
            'saturday': 'Shanba'
        }
    }
    
    return render(request, 'core/public_schedule.html', context)

@login_required
def statistics_view(request):
    """
    Statistics dashboard for admins and teachers.
    """
    if request.user.role not in ['admin', 'teacher'] and not request.user.is_superuser:
        return render(request, 'error.html', {
            'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'
        })
    
    # Basic statistics
    stats = {
        'total_students': Student.objects.count(),
        'total_teachers': Teacher.objects.count(),
        'total_faculties': Faculty.objects.count(),
        'total_groups': Group.objects.count(),
        'total_lessons': Lesson.objects.count(),
        'total_rooms': Room.objects.count(),
        'total_schedules': Schedule.objects.filter(is_active=True).count(),
    }
    
    # Faculty statistics
    faculty_stats = Faculty.objects.annotate(
        student_count=Count('students'),
        teacher_count=Count('teachers'),
        group_count=Count('groups'),
        lesson_count=Count('lessons')
    ).order_by('name')
    
    # Weekly schedule distribution
    weekly_stats = {}
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
    for day in days:
        weekly_stats[day] = Schedule.objects.filter(
            day_of_week=day,
            is_active=True
        ).count()
    
    # Room utilization
    room_stats = Room.objects.annotate(
        usage_count=Count('schedules', filter=Q(schedules__is_active=True))
    ).order_by('-usage_count')
    
    context = {
        'stats': stats,
        'faculty_stats': faculty_stats,
        'weekly_stats': weekly_stats,
        'room_stats': room_stats,
        'days_uzbek': {
            'monday': 'Dushanba',
            'tuesday': 'Seshanba', 
            'wednesday': 'Chorshanba',
            'thursday': 'Payshanba',
            'friday': 'Juma',
            'saturday': 'Shanba'
        }
    }
    
    return render(request, 'core/statistics.html', context)

@login_required
def search_view(request):
    """
    Global search functionality.
    """
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'all')
    
    results = {
        'students': [],
        'teachers': [],
        'groups': [],
        'lessons': [],
        'rooms': [],
        'schedules': []
    }
    
    if query and len(query) >= 2:
        if search_type in ['all', 'students']:
            results['students'] = Student.objects.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(student_id__icontains=query) |
                Q(email__icontains=query)
            ).select_related('group', 'faculty')[:10]
        
        if search_type in ['all', 'teachers']:
            results['teachers'] = Teacher.objects.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(teacher_id__icontains=query) |
                Q(email__icontains=query)
            ).select_related('faculty')[:10]
        
        if search_type in ['all', 'groups']:
            results['groups'] = Group.objects.filter(
                Q(name__icontains=query)
            ).select_related('faculty')[:10]
        
        if search_type in ['all', 'lessons']:
            results['lessons'] = Lesson.objects.filter(
                Q(name__icontains=query)
            ).select_related('faculty')[:10]
        
        if search_type in ['all', 'rooms']:
            results['rooms'] = Room.objects.filter(
                Q(number__icontains=query)
            )[:10]
        
        if search_type in ['all', 'schedules']:
            results['schedules'] = Schedule.objects.filter(
                Q(lesson__name__icontains=query) |
                Q(group__name__icontains=query) |
                Q(teacher__first_name__icontains=query) |
                Q(teacher__last_name__icontains=query) |
                Q(room__number__icontains=query)
            ).select_related('lesson', 'group', 'teacher', 'room')[:10]
    
    context = {
        'query': query,
        'search_type': search_type,
        'results': results,
        'total_results': sum(len(r) for r in results.values())
    }
    
    return render(request, 'core/search.html', context)

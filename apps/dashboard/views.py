# apps/dashboard/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Prefetch
from django.core.paginator import Paginator
from django.contrib import messages
from apps.core.models import Schedule, Student, Teacher, Faculty, Group, Lesson, Room
from apps.authentication.models import CustomUser
from datetime import datetime, timedelta
import calendar

def login_redirect_view(request):
    """Redirect to the custom login view"""
    return redirect('authentication:custom_login')

# Uzbek tilidagi hafta kunlari uchun lug'at
DAYS_OF_WEEK_UZ = {
    'monday': 'Dushanba',
    'tuesday': 'Seshanba',
    'wednesday': 'Chorshanba',
    'thursday': 'Payshanba',
    'friday': 'Juma',
    'saturday': 'Shanba',
    'sunday': 'Yakshanba',
}

@login_required
def dashboard_view(request):
    """
    Bu asosiy ko'rinish (view).
    Foydalanuvchi roliga qarab uni tegishli sahifaga yo'naltiradi.
    """
    user = request.user
    if user.role == 'student':
        return student_schedule_view(request)
    elif user.role == 'teacher':
        return teacher_schedule_view(request)
    elif user.role == 'admin' or user.is_superuser:
        return admin_dashboard_view(request)
    else:
        # Agar noma'lum rol bo'lsa, tizimdan chiqarib yuboramiz
        return redirect('authentication:custom_logout')

@login_required
def student_dashboard_view(request):
    """
    Student uchun asosiy boshqaruv paneli.
    """
    if request.user.role != 'student':
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    try:
        student = Student.objects.select_related('group', 'faculty').get(user=request.user)
    except Student.DoesNotExist:
        return render(request, 'error.html', {'message': 'Talaba profili topilmadi.'})
    
    # Joriy hafta uchun dars jadvali
    current_academic_year = '2025-2026'
    current_semester = '1'
    
    weekly_schedule = {}
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            day_schedules = Schedule.objects.filter(
                group=student.group,
                day_of_week=day_key,
                academic_year=current_academic_year,
                semester=current_semester,
                is_active=True
            ).select_related('lesson', 'teacher', 'room').order_by('time_slot')
            
            weekly_schedule[day_key] = {
                'name': day_name,
                'schedules': list(day_schedules),
                'count': day_schedules.count()
            }
    
    # Talabaning barcha fanlari
    all_lessons = Lesson.objects.filter(
        schedules__group=student.group,
        schedules__is_active=True
    ).distinct().select_related('faculty')
    
    # Bugungi darslar
    today = datetime.now()
    today_day = today.strftime('%A').lower()
    today_schedules = Schedule.objects.filter(
        group=student.group,
        day_of_week=today_day,
        academic_year=current_academic_year,
        semester=current_semester,
        is_active=True
    ).select_related('lesson', 'teacher', 'room').order_by('time_slot')
    
    context = {
        'student': student,
        'weekly_schedule': weekly_schedule,
        'all_lessons': all_lessons,
        'today_schedules': today_schedules,
        'today_uz': DAYS_OF_WEEK_UZ.get(today_day, ''),
        'group': student.group,
        'faculty': student.faculty,
    }
    
    return render(request, 'dashboard/student_dashboard.html', context)

@login_required
def teacher_dashboard_view(request):
    """
    Teacher uchun asosiy boshqaruv paneli.
    """
    if request.user.role != 'teacher':
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    try:
        teacher = Teacher.objects.select_related('faculty').get(user=request.user)
    except Teacher.DoesNotExist:
        return render(request, 'error.html', {'message': 'O\'qituvchi profili topilmadi.'})
    
    # Joriy hafta uchun dars jadvali
    current_academic_year = '2025-2026'
    current_semester = '1'
    
    weekly_schedule = {}
    total_weekly_hours = 0
    
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            day_schedules = Schedule.objects.filter(
                teacher=teacher,
                day_of_week=day_key,
                academic_year=current_academic_year,
                semester=current_semester,
                is_active=True
            ).select_related('lesson', 'group', 'room').order_by('time_slot')
            
            weekly_schedule[day_key] = {
                'name': day_name,
                'schedules': list(day_schedules),
                'count': day_schedules.count()
            }
            total_weekly_hours += day_schedules.count() * 1.5
    
    # O'qituvchining barcha guruhlari
    taught_groups = Group.objects.filter(
        schedules__teacher=teacher,
        schedules__is_active=True
    ).distinct().select_related('faculty')
    
    # O'qituvchining fanlar statistikasi
    lesson_stats = teacher.lessons.annotate(
        schedule_count=Count('schedules', filter=Q(schedules__teacher=teacher, schedules__is_active=True))
    ).order_by('-schedule_count')
    
    # Bugungi darslar
    today = datetime.now()
    today_day = today.strftime('%A').lower()
    today_schedules = Schedule.objects.filter(
        teacher=teacher,
        day_of_week=today_day,
        academic_year=current_academic_year,
        semester=current_semester,
        is_active=True
    ).select_related('lesson', 'group', 'room').order_by('time_slot')
    
    context = {
        'teacher': teacher,
        'weekly_schedule': weekly_schedule,
        'total_weekly_hours': total_weekly_hours,
        'taught_groups': taught_groups,
        'lesson_stats': lesson_stats,
        'today_schedules': today_schedules,
        'today_uz': DAYS_OF_WEEK_UZ.get(today_day, ''),
        'faculty': teacher.faculty,
    }
    
    return render(request, 'dashboard/teacher_dashboard.html', context)

@login_required
def student_schedule_view(request):
    """
    Talaba roliga ega foydalanuvchi uchun dars jadvalini ko'rsatadi.
    """
    try:
        # Tizimga kirgan foydalanuvchiga bog'langan talaba profilini topamiz
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        # Agar profil topilmasa (masalan, admin kirgan bo'lsa), xatolik sahifasini ko'rsatamiz
        return render(request, 'error.html', {'message': 'Sizga tegishli talaba profili topilmadi.'})

    # Joriy o'quv yili va semestrni avtomatik aniqlash
    current_academic_year = "2025-2026"
    current_semester = "1"

    # Foydalanuvchi tanlagan kunni URL'dan olamiz (?day=monday)
    today_weekday_index = datetime.today().weekday()
    default_day = calendar.day_name[today_weekday_index].lower()
    selected_day_en = request.GET.get('day', default_day)

    # Ma'lumotlar bazasidan kerakli dars jadvalini so'raymiz
    schedule_entries = Schedule.objects.filter(
        group=student.group,
        day_of_week=selected_day_en,
        academic_year=current_academic_year,
        semester=current_semester,
        is_active=True
    ).select_related('lesson', 'teacher', 'room').order_by('time_slot')

    # Haftalik jadval (barcha kunlar uchun)
    weekly_schedule = {}
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            day_schedule = Schedule.objects.filter(
                group=student.group,
                day_of_week=day_key,
                academic_year=current_academic_year,
                semester=current_semester,
                is_active=True
            ).select_related('lesson', 'teacher', 'room').order_by('time_slot')
            weekly_schedule[day_key] = {
                'name': day_name,
                'schedules': list(day_schedule),
                'count': day_schedule.count()
            }

    # Keyingi darslar (bugundan keyin)
    upcoming_classes = Schedule.objects.filter(
        group=student.group,
        academic_year=current_academic_year,
        semester=current_semester,
        is_active=True
    ).select_related('lesson', 'teacher', 'room').order_by('day_of_week', 'time_slot')[:5]

    context = {
        'student': student,
        'schedule_entries': schedule_entries,
        'weekly_schedule': weekly_schedule,
        'upcoming_classes': upcoming_classes,
        'days_of_week': DAYS_OF_WEEK_UZ,
        'selected_day_en': selected_day_en,
        'selected_day_uz': DAYS_OF_WEEK_UZ.get(selected_day_en, ''),
        'current_academic_year': current_academic_year,
        'current_semester': current_semester,
    }
    return render(request, 'dashboard/student_schedule.html', context)

@login_required
def teacher_schedule_view(request):
    """
    O'qituvchi roliga ega foydalanuvchi uchun dars jadvalini ko'rsatadi.
    """
    try:
        teacher = Teacher.objects.get(user=request.user)
    except Teacher.DoesNotExist:
        return render(request, 'error.html', {'message': "Sizga tegishli o'qituvchi profili topilmadi."})
    
    current_academic_year = "2025-2026"
    current_semester = "1"

    today_weekday_index = datetime.today().weekday()
    default_day = calendar.day_name[today_weekday_index].lower()
    selected_day_en = request.GET.get('day', default_day)

    schedule_entries = Schedule.objects.filter(
        teacher=teacher,
        day_of_week=selected_day_en,
        academic_year=current_academic_year,
        semester=current_semester,
        is_active=True
    ).select_related('lesson', 'group', 'room').order_by('time_slot')

    # Haftalik jadval (barcha kunlar uchun)
    weekly_schedule = {}
    total_weekly_hours = 0
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            day_schedule = Schedule.objects.filter(
                teacher=teacher,
                day_of_week=day_key,
                academic_year=current_academic_year,
                semester=current_semester,
                is_active=True
            ).select_related('lesson', 'group', 'room').order_by('time_slot')
            weekly_schedule[day_key] = {
                'name': day_name,
                'schedules': list(day_schedule),
                'count': day_schedule.count()
            }
            total_weekly_hours += day_schedule.count() * 1.5  # Har bir para 1.5 soat

    # O'qituvchining barcha guruhlari
    taught_groups = Group.objects.filter(
        schedules__teacher=teacher,
        schedules__is_active=True
    ).distinct().select_related('faculty')

    # O'qituvchining fanlar statistikasi
    lesson_stats = teacher.lessons.annotate(
        schedule_count=Count('schedules', filter=Q(schedules__teacher=teacher, schedules__is_active=True))
    ).order_by('-schedule_count')

    context = {
        'teacher': teacher,
        'schedule_entries': schedule_entries,
        'weekly_schedule': weekly_schedule,
        'total_weekly_hours': total_weekly_hours,
        'taught_groups': taught_groups,
        'lesson_stats': lesson_stats,
        'days_of_week': DAYS_OF_WEEK_UZ,
        'selected_day_en': selected_day_en,
        'selected_day_uz': DAYS_OF_WEEK_UZ.get(selected_day_en, ''),
        'current_academic_year': current_academic_year,
        'current_semester': current_semester,
    }
    return render(request, 'dashboard/teacher_schedule.html', context)

@login_required
def admin_dashboard_view(request):
    """
    Admin uchun boshqaruv paneli.
    """
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    # Asosiy statistikalar
    stats = {
        'total_students': Student.objects.count(),
        'total_teachers': Teacher.objects.count(),
        'total_faculties': Faculty.objects.count(),
        'total_groups': Group.objects.count(),
        'total_lessons': Lesson.objects.count(),
        'total_rooms': Room.objects.count(),
        'active_schedules': Schedule.objects.filter(is_active=True).count(),
        'total_schedules': Schedule.objects.count(),
    }
    
    # Fakultet bo'yicha statistika
    faculty_stats = Faculty.objects.annotate(
        student_count=Count('students'),
        teacher_count=Count('teachers'),
        group_count=Count('groups'),
        lesson_count=Count('lessons')
    ).order_by('name')
    
    # Haftalik jadval taqsimoti
    weekly_distribution = {}
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            count = Schedule.objects.filter(day_of_week=day_key, is_active=True).count()
            weekly_distribution[day_key] = {
                'name': day_name,
                'count': count
            }
    
    # Eng ko'p ishlatiladigan xonalar
    popular_rooms = Room.objects.annotate(
        usage_count=Count('schedules', filter=Q(schedules__is_active=True))
    ).filter(usage_count__gt=0).order_by('-usage_count')[:10]
    
    # Eng ko'p dars o'tadigan o'qituvchilar
    active_teachers = Teacher.objects.annotate(
        class_count=Count('schedules', filter=Q(schedules__is_active=True))
    ).filter(class_count__gt=0).order_by('-class_count')[:10]
    
    # So'nggi qo'shilgan ma'lumotlar
    recent_students = Student.objects.select_related('group', 'faculty').order_by('-created_at')[:5]
    recent_schedules = Schedule.objects.select_related(
        'group', 'lesson', 'teacher', 'room'
    ).order_by('-created_at')[:10]
    
    context = {
        'stats': stats,
        'faculty_stats': faculty_stats,
        'weekly_distribution': weekly_distribution,
        'popular_rooms': popular_rooms,
        'active_teachers': active_teachers,
        'recent_students': recent_students,
        'recent_schedules': recent_schedules,
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)

@login_required
@require_http_methods(["GET"])
def schedule_calendar_view(request):
    """
    Kalendar ko'rinishida jadval.
    """
    # Get filter parameters
    faculty_id = request.GET.get('faculty')
    group_id = request.GET.get('group')
    teacher_id = request.GET.get('teacher')
    room_id = request.GET.get('room')
    
    # Base queryset
    schedule_queryset = Schedule.objects.filter(
        academic_year='2025-2026',
        semester='1',
        is_active=True
    ).select_related('lesson', 'group', 'teacher', 'room')
    
    # Apply filters
    if faculty_id:
        schedule_queryset = schedule_queryset.filter(group__faculty_id=faculty_id)
    if group_id:
        schedule_queryset = schedule_queryset.filter(group_id=group_id)
    if teacher_id:
        schedule_queryset = schedule_queryset.filter(teacher_id=teacher_id)
    if room_id:
        schedule_queryset = schedule_queryset.filter(room_id=room_id)
    
    # Organize by day and time
    calendar_data = {}
    time_slots = Schedule.TIME_SLOTS
    
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            calendar_data[day_key] = {
                'name': day_name,
                'slots': {}
            }
            for time_slot, time_display in time_slots:
                schedules = schedule_queryset.filter(
                    day_of_week=day_key,
                    time_slot=time_slot
                )
                calendar_data[day_key]['slots'][time_slot] = {
                    'time_display': time_display,
                    'schedules': list(schedules)
                }
    
    # Filter options
    faculties = Faculty.objects.all()
    groups = Group.objects.select_related('faculty').all()
    teachers = Teacher.objects.select_related('faculty').all()
    rooms = Room.objects.all()
    
    context = {
        'calendar_data': calendar_data,
        'time_slots': time_slots,
        'faculties': faculties,
        'groups': groups,
        'teachers': teachers,
        'rooms': rooms,
        'selected_faculty': faculty_id,
        'selected_group': group_id,
        'selected_teacher': teacher_id,
        'selected_room': room_id,
    }
    
    return render(request, 'dashboard/schedule_calendar.html', context)

@login_required
def weekly_overview_view(request):
    """
    Haftalik umumiy ko'rinish.
    """
    # Bu view barcha foydalanuvchilar uchun ochiq
    current_academic_year = "2025-2026"
    current_semester = "1"
    
    # Get user-specific data
    user_schedules = []
    if request.user.role == 'student':
        try:
            student = Student.objects.get(user=request.user)
            user_schedules = Schedule.objects.filter(
                group=student.group,
                academic_year=current_academic_year,
                semester=current_semester,
                is_active=True
            ).select_related('lesson', 'teacher', 'room')
        except Student.DoesNotExist:
            pass
    elif request.user.role == 'teacher':
        try:
            teacher = Teacher.objects.get(user=request.user)
            user_schedules = Schedule.objects.filter(
                teacher=teacher,
                academic_year=current_academic_year,
                semester=current_semester,
                is_active=True
            ).select_related('lesson', 'group', 'room')
        except Teacher.DoesNotExist:
            pass
    
    # Organize schedules by day
    weekly_data = {}
    for day_key, day_name in DAYS_OF_WEEK_UZ.items():
        if day_key != 'sunday':
            day_schedules = [s for s in user_schedules if s.day_of_week == day_key]
            day_schedules.sort(key=lambda x: x.time_slot)
            weekly_data[day_key] = {
                'name': day_name,
                'schedules': day_schedules,
                'count': len(day_schedules)
            }
    
    context = {
        'weekly_data': weekly_data,
        'total_classes': len(user_schedules),
        'current_academic_year': current_academic_year,
        'current_semester': current_semester,
    }
    
    return render(request, 'dashboard/weekly_overview.html', context)


# ===================== ADMIN CRUD VIEWS =====================

@login_required
def admin_manage_view(request):
    """Admin management overview page."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    # Statistics for the management overview
    stats = {
        'faculties': Faculty.objects.count(),
        'groups': Group.objects.count(),
        'teachers': Teacher.objects.count(),
        'students': Student.objects.count(),
        'lessons': Lesson.objects.count(),
        'rooms': Room.objects.count(),
        'schedules': Schedule.objects.count(),
        'active_schedules': Schedule.objects.filter(is_active=True).count(),
    }
    
    context = {
        'stats': stats,
    }
    
    return render(request, 'dashboard/admin_manage.html', context)


# Faculty CRUD Views
@login_required
def faculty_list_view(request):
    """List all faculties with pagination."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    faculties = Faculty.objects.annotate(
        teacher_count=Count('teachers'),
        student_count=Count('students'),
        group_count=Count('groups'),
        lesson_count=Count('lessons')
    ).order_by('name')
    
    # Pagination
    paginator = Paginator(faculties, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'faculties': page_obj,
    }
    
    return render(request, 'dashboard/faculty_list.html', context)


@login_required
def faculty_add_view(request):
    """Add new faculty."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            faculty = Faculty.objects.create(name=name)
            messages.success(request, f'Fakultet "{faculty.name}" muvaffaqiyatli qo\'shildi.')
            return redirect('dashboard:faculty_list')
        else:
            messages.error(request, 'Fakultet nomi kiritilishi shart.')
    
    return render(request, 'dashboard/faculty_form.html', {'action': 'add'})


@login_required
def faculty_edit_view(request, pk):
    """Edit existing faculty."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    faculty = get_object_or_404(Faculty, pk=pk)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            faculty.name = name
            faculty.save()
            messages.success(request, f'Fakultet "{faculty.name}" muvaffaqiyatli yangilandi.')
            return redirect('dashboard:faculty_list')
        else:
            messages.error(request, 'Fakultet nomi kiritilishi shart.')
    
    context = {
        'faculty': faculty,
        'action': 'edit'
    }
    
    return render(request, 'dashboard/faculty_form.html', context)


@login_required
def faculty_delete_view(request, pk):
    """Delete faculty."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    faculty = get_object_or_404(Faculty, pk=pk)
    
    if request.method == 'POST':
        faculty_name = faculty.name
        faculty.delete()
        messages.success(request, f'Fakultet "{faculty_name}" muvaffaqiyatli o\'chirildi.')
        return redirect('dashboard:faculty_list')
    
    context = {
        'faculty': faculty,
        'related_objects': {
            'teachers': faculty.teachers.count(),
            'students': faculty.students.count(),
            'groups': faculty.groups.count(),
            'lessons': faculty.lessons.count(),
        }
    }
    
    return render(request, 'dashboard/faculty_delete.html', context)


# Group CRUD Views
@login_required
def group_list_view(request):
    """List all groups with pagination."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    groups = Group.objects.select_related('faculty').annotate(
        student_count=Count('students')
    ).order_by('faculty__name', 'name')
    
    # Pagination
    paginator = Paginator(groups, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'groups': page_obj,
    }
    
    return render(request, 'dashboard/group_list.html', context)


@login_required
def group_add_view(request):
    """Add new group."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    if request.method == 'POST':
        name = request.POST.get('name')
        faculty_id = request.POST.get('faculty')
        course_year = request.POST.get('course_year')
        
        if name and faculty_id and course_year:
            try:
                faculty = Faculty.objects.get(id=faculty_id)
                group = Group.objects.create(
                    name=name,
                    faculty=faculty,
                    course_year=int(course_year)
                )
                messages.success(request, f'Guruh "{group.name}" muvaffaqiyatli qo\'shildi.')
                return redirect('dashboard:group_list')
            except Faculty.DoesNotExist:
                messages.error(request, 'Noto\'g\'ri fakultet tanlandi.')
            except ValueError:
                messages.error(request, 'Kurs raqami noto\'g\'ri.')
        else:
            messages.error(request, 'Barcha maydonlar to\'ldirilishi shart.')
    
    faculties = Faculty.objects.all().order_by('name')
    context = {
        'faculties': faculties,
        'action': 'add'
    }
    
    return render(request, 'dashboard/group_form.html', context)


@login_required
def group_edit_view(request, pk):
    """Edit existing group."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    group = get_object_or_404(Group, pk=pk)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        faculty_id = request.POST.get('faculty')
        course_year = request.POST.get('course_year')
        
        if name and faculty_id and course_year:
            try:
                faculty = Faculty.objects.get(id=faculty_id)
                group.name = name
                group.faculty = faculty
                group.course_year = int(course_year)
                group.save()
                messages.success(request, f'Guruh "{group.name}" muvaffaqiyatli yangilandi.')
                return redirect('dashboard:group_list')
            except Faculty.DoesNotExist:
                messages.error(request, 'Noto\'g\'ri fakultet tanlandi.')
            except ValueError:
                messages.error(request, 'Kurs raqami noto\'g\'ri.')
        else:
            messages.error(request, 'Barcha maydonlar to\'ldirilishi shart.')
    
    faculties = Faculty.objects.all().order_by('name')
    context = {
        'group': group,
        'faculties': faculties,
        'action': 'edit'
    }
    
    return render(request, 'dashboard/group_form.html', context)


@login_required
def group_delete_view(request, pk):
    """Delete group."""
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    group = get_object_or_404(Group, pk=pk)
    
    if request.method == 'POST':
        group_name = group.name
        group.delete()
        messages.success(request, f'Guruh "{group_name}" muvaffaqiyatli o\'chirildi.')
        return redirect('dashboard:group_list')
    
    context = {
        'group': group,
        'related_objects': {
            'students': group.students.count(),
            'schedules': group.schedules.count(),
        }
    }
    
    return render(request, 'dashboard/group_delete.html', context)


# Teacher Management Views
@login_required
def teacher_list_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    teachers = Teacher.objects.select_related('user', 'faculty').all().order_by('last_name', 'first_name')
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        teachers = teachers.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(teacher_id__icontains=search_query) |
            Q(faculty__name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(teachers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'title': 'O\'qituvchilar'
    }
    return render(request, 'dashboard/teacher_list.html', context)



from .forms import TeacherForm, StudentForm, LessonForm, RoomForm, ScheduleForm

@login_required
def teacher_add_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:teacher_list')
    else:
        form = TeacherForm()
    return render(request, 'dashboard/teacher_form.html', {'form': form, 'title': "O'qituvchi Qo'shish"})

@login_required
def teacher_edit_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    return render(request, 'dashboard/coming_soon.html', {'title': 'O\'qituvchini Tahrirlash'})

@login_required
def teacher_delete_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    return render(request, 'dashboard/coming_soon.html', {'title': 'O\'qituvchini O\'chirish'})

# Student Management Views
@login_required
def student_list_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    students = Student.objects.select_related('user', 'group', 'faculty').all().order_by('last_name', 'first_name')
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(student_id__icontains=search_query) |
            Q(group__name__icontains=search_query) |
            Q(faculty__name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(students, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'title': 'Talabalar'
    }
    return render(request, 'dashboard/student_list.html', context)


@login_required
def student_add_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:student_list')
    else:
        form = StudentForm()
    return render(request, 'dashboard/student_form.html', {'form': form, 'title': "Talaba Qo'shish", 'cancel_url': '/admin/students/'})


@login_required
def student_edit_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    from apps.core.models import Student
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('dashboard:student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'dashboard/student_form.html', {'form': form, 'title': "Talabani Tahrirlash", 'cancel_url': '/admin/students/'})


@login_required
def student_delete_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    from apps.core.models import Student
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        return redirect('dashboard:student_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': student, 'title': "Talabani O'chirish", 'cancel_url': '/admin/students/'})

# Lesson Management Views
@login_required
def lesson_list_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    lessons = Lesson.objects.select_related('faculty').all().order_by('faculty__name', 'name')
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        lessons = lessons.filter(
            Q(name__icontains=search_query) |
            Q(faculty__name__icontains=search_query) |
            Q(lesson_type__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(lessons, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'title': 'Fanlar'
    }
    return render(request, 'dashboard/lesson_list.html', context)


@login_required
def lesson_add_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:lesson_list')
    else:
        form = LessonForm()
    return render(request, 'dashboard/lesson_form.html', {'form': form, 'title': "Fan Qo'shish", 'cancel_url': '/admin/lessons/'})


@login_required
def lesson_edit_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            return redirect('dashboard:lesson_list')
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'dashboard/lesson_form.html', {'form': form, 'title': "Fanni Tahrirlash", 'cancel_url': '/admin/lessons/'})


@login_required
def lesson_delete_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    lesson = get_object_or_404(Lesson, pk=pk)
    if request.method == 'POST':
        lesson.delete()
        return redirect('dashboard:lesson_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': lesson, 'title': "Fanni O'chirish", 'cancel_url': '/admin/lessons/'})

# Room Management Views
@login_required
def room_list_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    rooms = Room.objects.all().order_by('number')
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        rooms = rooms.filter(
            Q(number__icontains=search_query) |
            Q(room_type__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(rooms, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'title': 'Xonalar'
    }
    return render(request, 'dashboard/room_list.html', context)


@login_required
def room_add_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    if request.method == 'POST':
        form = RoomForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:room_list')
    else:
        form = RoomForm()
    return render(request, 'dashboard/room_form.html', {'form': form, 'title': "Xona Qo'shish", 'cancel_url': '/admin/rooms/'})


@login_required
def room_edit_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            return redirect('dashboard:room_list')
    else:
        form = RoomForm(instance=room)
    return render(request, 'dashboard/room_form.html', {'form': form, 'title': "Xonani Tahrirlash", 'cancel_url': '/admin/rooms/'})


@login_required
def room_delete_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        room.delete()
        return redirect('dashboard:room_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': room, 'title': "Xonani O'chirish", 'cancel_url': '/admin/rooms/'})

# Schedule Management Views
@login_required
def schedule_list_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    
    schedules = Schedule.objects.select_related(
        'group', 'lesson', 'teacher', 'room'
    ).all().order_by('day_of_week', 'time_slot', 'group__name')
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        schedules = schedules.filter(
            Q(group__name__icontains=search_query) |
            Q(lesson__name__icontains=search_query) |
            Q(teacher__first_name__icontains=search_query) |
            Q(teacher__last_name__icontains=search_query) |
            Q(room__number__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(schedules, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'title': 'Dars Jadvallari'
    }
    return render(request, 'dashboard/schedule_list.html', context)


@login_required
def schedule_add_view(request):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    if request.method == 'POST':
        form = ScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard:schedule_list')
    else:
        form = ScheduleForm()
    return render(request, 'dashboard/schedule_form.html', {'form': form, 'title': "Jadval Qo'shish", 'cancel_url': '/admin/schedules/'})


@login_required
def schedule_edit_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    schedule = get_object_or_404(Schedule, pk=pk)
    if request.method == 'POST':
        form = ScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            return redirect('dashboard:schedule_list')
    else:
        form = ScheduleForm(instance=schedule)
    return render(request, 'dashboard/schedule_form.html', {'form': form, 'title': "Jadvalni Tahrirlash", 'cancel_url': '/admin/schedules/'})


@login_required
def schedule_delete_view(request, pk):
    if request.user.role not in ['admin'] and not request.user.is_superuser:
        return render(request, 'error.html', {'message': 'Bu sahifaga kirish uchun ruxsatingiz yo\'q.'})
    schedule = get_object_or_404(Schedule, pk=pk)
    if request.method == 'POST':
        schedule.delete()
        return redirect('dashboard:schedule_list')
    return render(request, 'dashboard/confirm_delete.html', {'object': schedule, 'title': "Jadvalni O'chirish", 'cancel_url': '/admin/schedules/'})
from django.contrib import admin
from .models import Faculty, Group, Room, Lesson, Student, Teacher, Admin, Schedule

@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'faculty', 'course_year')
    list_filter = ('faculty', 'course_year')
    search_fields = ('name',)

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('number', 'room_type', 'capacity', 'has_projector')
    list_filter = ('room_type', 'has_projector')
    search_fields = ('number',)

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('name', 'lesson_type', 'faculty', 'credits')
    list_filter = ('faculty', 'lesson_type')
    search_fields = ('name',)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'group', 'faculty')
    list_filter = ('group__faculty', 'group')
    search_fields = ('first_name', 'last_name', 'student_id')

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'position', 'faculty')
    list_filter = ('faculty', 'position')
    search_fields = ('first_name', 'last_name', 'teacher_id')

@admin.register(Admin)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'admin_id', 'email')
    search_fields = ('first_name', 'last_name', 'admin_id')

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('group', 'lesson', 'teacher', 'room', 'day_of_week', 'time_slot')
    list_filter = ('group__faculty', 'group', 'teacher', 'day_of_week', 'academic_year', 'semester')
    search_fields = ('group__name', 'lesson__name', 'teacher__first_name', 'teacher__last_name')
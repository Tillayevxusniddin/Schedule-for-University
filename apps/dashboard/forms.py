
from django import forms
from apps.core.models import Teacher, Student, Lesson, Room, Schedule

class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = [
            'first_name', 'last_name', 'teacher_id', 'position', 'faculty', 'lessons', 'phone', 'email'
        ]
        widgets = {
            'lessons': forms.CheckboxSelectMultiple,
        }

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['first_name', 'last_name', 'student_id', 'group', 'faculty', 'phone', 'email']

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['name', 'lesson_type', 'credits', 'faculty']

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['number', 'room_type', 'capacity', 'has_projector', 'has_computer']

class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['lesson', 'teacher', 'group', 'room', 'day_of_week', 'time_slot', 'semester', 'academic_year', 'is_active']

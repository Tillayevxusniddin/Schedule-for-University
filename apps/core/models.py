# apps/core/models.py

from django.db import models
from django.conf import settings # CustomUser modelini chaqirish uchun

class Faculty(models.Model):
    """Fakultetlar uchun model."""
    name = models.CharField(max_length=200, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Faculties"

    def __str__(self):
        return self.name

class Group(models.Model):
    """O'quv guruhlari uchun model."""
    name = models.CharField(max_length=100, unique=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='groups')
    course_year = models.IntegerField(default=1)  # Kurs: 1, 2, 3, 4
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.faculty.name}"

class Room(models.Model):
    """Auditoriyalar (xonalar) uchun model."""
    ROOM_TYPES = [
        ('lecture', 'Lecture Hall'),
        ('lab', 'Laboratory'),
        ('seminar', 'Seminar Room'),
        ('computer', 'Computer Lab'),
    ]

    number = models.CharField(max_length=20, unique=True)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, default='lecture')
    capacity = models.IntegerField(default=30)
    has_projector = models.BooleanField(default=False)
    has_computer = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Room {self.number} ({self.get_room_type_display()})"

class Lesson(models.Model):
    """Fanlar (darslar) uchun model."""
    LESSON_TYPES = [
        ('lecture', 'Lecture'),
        ('seminar', 'Seminar'),
        ('lab', 'Laboratory'),
        ('practice', 'Practice'),
    ]

    name = models.CharField(max_length=200)
    lesson_type = models.CharField(max_length=20, choices=LESSON_TYPES, default='lecture')
    credits = models.IntegerField(default=3)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='lessons')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['name', 'faculty']

    def __str__(self):
        return f"{self.name} ({self.get_lesson_type_display()})"

class Student(models.Model):
    """Talabalar profili uchun model."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    student_id = models.CharField(max_length=20, unique=True)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='students')
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='students')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.group.name})"

class Teacher(models.Model):
    """O'qituvchilar profili uchun model."""
    POSITIONS = [
        ('assistant', 'Assistant'),
        ('lecturer', 'Lecturer'),
        ('senior_lecturer', 'Senior Lecturer'),
        ('professor', 'Professor'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='teacher_profile')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    teacher_id = models.CharField(max_length=20, unique=True)
    position = models.CharField(max_length=20, choices=POSITIONS, default='lecturer')
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='teachers')
    lessons = models.ManyToManyField(Lesson, related_name='teachers', blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.get_position_display()})"

class Admin(models.Model):
    """Admin profili uchun model."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='admin_profile')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    admin_id = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Admin: {self.first_name} {self.last_name}"

class Schedule(models.Model):
    """Dars jadvali uchun asosiy model."""
    DAYS_OF_WEEK = [
        ('monday', 'Dushanba'),
        ('tuesday', 'Seshanba'),
        ('wednesday', 'Chorshanba'),
        ('thursday', 'Payshanba'),
        ('friday', 'Juma'),
        ('saturday', 'Shanba'),
    ]

    TIME_SLOTS = [
        ('08:00-09:30', '1-para (08:00-09:30)'),
        ('09:40-11:10', '2-para (09:40-11:10)'),
        ('11:20-12:50', '3-para (11:20-12:50)'),
        ('13:00-14:30', '4-para (13:00-14:30)'),
        ('14:40-16:10', '5-para (14:40-16:10)'),
        ('16:20-17:50', '6-para (16:20-17:50)'),
    ]

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='schedules', db_index=True)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='schedules', db_index=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name='schedules', db_index=True)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='schedules', db_index=True)
    day_of_week = models.CharField(max_length=10, choices=DAYS_OF_WEEK, db_index=True)
    time_slot = models.CharField(max_length=20, choices=TIME_SLOTS)
    semester = models.CharField(max_length=10, default='1')  # Masalan: "1", "2"
    academic_year = models.CharField(max_length=10, default='2025-2026') # Masalan: "2024-2025"
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [
            # Bir vaqtda, bir xonada faqat bitta dars bo'lishi mumkin
            ['room', 'day_of_week', 'time_slot', 'academic_year', 'semester'],
            # Bir vaqtda, bir o'qituvchi faqat bitta darsda bo'lishi mumkin
            ['teacher', 'day_of_week', 'time_slot', 'academic_year', 'semester'],
            # Bir vaqtda, bir guruh faqat bitta darsda bo'lishi mumkin
            ['group', 'day_of_week', 'time_slot', 'academic_year', 'semester']
        ]
        ordering = ['time_slot']

    def __str__(self):
        return f"{self.group.name} - {self.lesson.name} ({self.day_of_week} {self.time_slot})"
#!/usr/bin/env python3
"""
Script to populate the university schedule database with dummy data.
Run this script from the project root directory.
"""

import os
import django
import random
from datetime import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.db import models
from apps.authentication.models import CustomUser
from apps.core.models import Faculty, Group, Lesson, Room, Teacher, Student, Schedule

def clear_old_data():
    """Clear all existing data from database."""
    print("🗑️ Clearing old data...")
    
    # Delete in proper order to avoid foreign key constraints
    Schedule.objects.all().delete()
    Student.objects.all().delete()
    Teacher.objects.all().delete()
    Lesson.objects.all().delete()
    Room.objects.all().delete()
    Group.objects.all().delete()
    Faculty.objects.all().delete()
    CustomUser.objects.all().delete()
    
    print("✅ Old data cleared successfully!")

def create_admin():
    """Create admin user."""
    print("👑 Creating admin user...")
    
    admin = CustomUser.objects.create_user(
        username='admin',
        email='admin@university.uz',
        password='admin123',
        first_name='System',
        last_name='Administrator',
        role='admin',
        is_superuser=True,
        is_staff=True
    )
    
    print(f"✅ Admin created: {admin.username}")
    return admin

def create_faculties():
    """Create faculties."""
    print("🏛️ Creating faculties...")
    
    faculty_names = [
        'Informatika va Axborot Texnologiyalari',
        'Iqtisodiyot va Menejment', 
        'Xorijiy Tillar',
        'Matematika va Fizika',
        'Kimyo va Biologiya'
    ]
    
    faculties = []
    for name in faculty_names:
        faculty = Faculty.objects.create(name=name)
        faculties.append(faculty)
        print(f"  ✓ {faculty.name}")
    
    return faculties

def create_rooms():
    """Create rooms."""
    print("🏫 Creating rooms...")
    
    rooms = []
    room_types = ['lecture', 'lab', 'seminar', 'computer']
    
    # Regular lecture halls
    for i in range(101, 111):
        room = Room.objects.create(
            number=str(i),
            room_type='lecture',
            capacity=random.randint(30, 50),
            has_projector=True,
            has_computer=random.choice([True, False])
        )
        rooms.append(room)
    
    # Computer labs
    for i in range(201, 206):
        room = Room.objects.create(
            number=str(i),
            room_type='computer',
            capacity=random.randint(15, 25),
            has_projector=True,
            has_computer=True
        )
        rooms.append(room)
    
    # Seminar rooms
    for i in range(301, 306):
        room = Room.objects.create(
            number=str(i),
            room_type='seminar',
            capacity=random.randint(15, 30),
            has_projector=random.choice([True, False]),
            has_computer=False
        )
        rooms.append(room)
    
    # Laboratory rooms
    for i in range(401, 406):
        room = Room.objects.create(
            number=str(i),
            room_type='lab',
            capacity=random.randint(20, 30),
            has_projector=False,
            has_computer=True
        )
        rooms.append(room)
    
    print(f"✅ Created {len(rooms)} rooms")
    return rooms

def create_groups(faculties):
    """Create groups."""
    print("👥 Creating groups...")
    
    groups = []
    group_prefixes = {
        'Informatika va Axborot Texnologiyalari': 'IT',
        'Iqtisodiyot va Menejment': 'EM',
        'Xorijiy Tillar': 'FL',
        'Matematika va Fizika': 'MP',
        'Kimyo va Biologiya': 'CB'
    }
    
    for faculty in faculties:
        prefix = group_prefixes.get(faculty.name, 'XX')
        for year in [21, 22, 23, 24]:  # Different years
            for group_num in [1, 2]:  # 2 groups per year per faculty
                group_name = f"{prefix}-{year}-{group_num}"
                course_year = 2025 - (2000 + year) + 1  # Calculate course year
                if course_year <= 4:  # Only create valid course years
                    group = Group.objects.create(
                        name=group_name,
                        faculty=faculty,
                        course_year=course_year
                    )
                    groups.append(group)
                    print(f"  ✓ {group.name} ({group.course_year}-kurs)")
    
    return groups

def create_lessons(faculties):
    """Create lessons for each faculty."""
    print("📚 Creating lessons...")
    
    lessons_by_faculty = {
        'Informatika va Axborot Texnologiyalari': [
            'Dasturlash asoslari', 'Ma\'lumotlar bazasi', 'Web dasturlash',
            'Algoritmlar va ma\'lumotlar tuzilishi', 'Kompyuter tarmoqlari',
            'Dasturiy injiniring', 'Sun\'iy intellekt', 'Mobil dasturlash'
        ],
        'Iqtisodiyot va Menejment': [
            'Iqtisodiyot nazariyasi', 'Menejment asoslari', 'Marketing',
            'Moliya va kredit', 'Buxgalteriya hisobi', 'Biznes rejalashtirish',
            'Xalqaro iqtisodiyot', 'Investitsiya loyihalari'
        ],
        'Xorijiy Tillar': [
            'Ingliz tili', 'Nemis tili', 'Fransuz tili', 'Xitoy tili',
            'Tarjima nazariyasi', 'Lingvistika', 'Adabiyotshunoslik',
            'Til o\'qitish metodikasi'
        ],
        'Matematika va Fizika': [
            'Oliy matematika', 'Chiziqli algebra', 'Matematik analiz',
            'Fizika', 'Nazariy mexanika', 'Kvant fizikasi',
            'Statistika', 'Ehtimollar nazariyasi'
        ],
        'Kimyo va Biologiya': [
            'Umumiy kimyo', 'Organik kimyo', 'Analitik kimyo',
            'Biologiya', 'Genetika', 'Ekologiya',
            'Biokimyo', 'Mikrobiologiya'
        ]
    }
    
    lessons = []
    lesson_types = ['lecture', 'seminar', 'lab']
    
    for faculty in faculties:
        faculty_lessons = lessons_by_faculty.get(faculty.name, [])
        for lesson_name in faculty_lessons:
            lesson = Lesson.objects.create(
                name=lesson_name,
                faculty=faculty,
                lesson_type=random.choice(lesson_types),
                credits=random.randint(2, 4)
            )
            lessons.append(lesson)
            print(f"  ✓ {lesson.name} ({lesson.faculty.name})")
    
    return lessons

def create_teachers(faculties):
    """Create 10 teachers."""
    print("👨‍🏫 Creating teachers...")
    
    teacher_data = [
        ('akmal_karimov', 'Akmal', 'Karimov', 'akmal.karimov@university.uz', 'professor'),
        ('nigora_ahmadova', 'Nigora', 'Ahmadova', 'nigora.ahmadova@university.uz', 'senior_lecturer'),
        ('sardor_nazarov', 'Sardor', 'Nazarov', 'sardor.nazarov@university.uz', 'lecturer'),
        ('malika_tosheva', 'Malika', 'Tosheva', 'malika.tosheva@university.uz', 'lecturer'),
        ('javohir_rahimov', 'Javohir', 'Rahimov', 'javohir.rahimov@university.uz', 'professor'),
        ('dilorom_karimova', 'Dilorom', 'Karimova', 'dilorom.karimova@university.uz', 'senior_lecturer'),
        ('bobur_salimov', 'Bobur', 'Salimov', 'bobur.salimov@university.uz', 'lecturer'),
        ('zarina_hasanova', 'Zarina', 'Hasanova', 'zarina.hasanova@university.uz', 'lecturer'),
        ('ulugbek_mirzaev', 'Ulug\'bek', 'Mirzaev', 'ulugbek.mirzaev@university.uz', 'professor'),
        ('feruza_abdullaeva', 'Feruza', 'Abdullaeva', 'feruza.abdullaeva@university.uz', 'senior_lecturer')
    ]
    
    teachers = []
    for i, (username, first_name, last_name, email, position) in enumerate(teacher_data):
        # Create user account
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password='teacher123',
            first_name=first_name,
            last_name=last_name,
            role='teacher'
        )
        
        # Create teacher profile
        faculty = faculties[i % len(faculties)]  # Distribute across faculties
        teacher = Teacher.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            faculty=faculty,
            position=position,
            teacher_id=f"T{2024}{str(i+1).zfill(3)}",
            phone=f"+998{random.randint(900000000, 999999999)}",
            email=email
        )
        teachers.append(teacher)
        print(f"  ✓ {teacher.first_name} {teacher.last_name} ({teacher.faculty.name})")
    
    return teachers

def create_students(groups):
    """Create 10 students."""
    print("👨‍🎓 Creating students...")
    
    student_data = [
        ('murod_toshev', 'Murod', 'Toshev', 'murod.toshev@student.uz'),
        ('lobar_karimova', 'Lobar', 'Karimova', 'lobar.karimova@student.uz'),
        ('javohir_student', 'Javohir', 'Rahmonov', 'javohir.rahmonov@student.uz'),
        ('dilnoza_abdullayeva', 'Dilnoza', 'Abdullayeva', 'dilnoza.abdullayeva@student.uz'),
        ('bekzod_saidov', 'Bekzod', 'Saidov', 'bekzod.saidov@student.uz'),
        ('madina_yusufova', 'Madina', 'Yusufova', 'madina.yusufova@student.uz'),
        ('aziz_karimov', 'Aziz', 'Karimov', 'aziz.karimov@student.uz'),
        ('gulnora_hasanova', 'Gulnora', 'Hasanova', 'gulnora.hasanova@student.uz'),
        ('otabek_mirzaev', 'Otabek', 'Mirzaev', 'otabek.mirzaev@student.uz'),
        ('sevara_norova', 'Sevara', 'Norova', 'sevara.norova@student.uz')
    ]
    
    students = []
    for i, (username, first_name, last_name, email) in enumerate(student_data):
        # Create user account
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password='student123',
            first_name=first_name,
            last_name=last_name,
            role='student'
        )
        
        # Create student profile
        group = groups[i % len(groups)]  # Distribute across groups
        student = Student.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            group=group,
            faculty=group.faculty,
            student_id=f"ST{2024}{str(i+1).zfill(4)}",
            phone=f"+998{random.randint(900000000, 999999999)}",
            email=email
        )
        students.append(student)
        print(f"  ✓ {student.first_name} {student.last_name} ({student.group.name})")
    
    return students

def create_schedules(groups, teachers, lessons, rooms):
    """Create schedule entries."""
    print("📅 Creating schedules...")
    
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
    time_slots = ['08:00-09:30', '09:40-11:10', '11:20-12:50', '13:00-14:30', '14:40-16:10']
    
    schedules = []
    
    # Create schedules for each group
    for group in groups[:10]:  # Limit to first 10 groups to avoid too much data
        # Get lessons from the same faculty
        faculty_lessons = [l for l in lessons if l.faculty == group.faculty]
        if not faculty_lessons:
            continue
            
        # Get teachers from the same faculty
        faculty_teachers = [t for t in teachers if t.faculty == group.faculty]
        if not faculty_teachers:
            continue
        
        # Create 3-5 classes per week for each group
        classes_per_week = random.randint(3, 5)
        used_slots = set()
        
        for _ in range(classes_per_week):
            day = random.choice(days)
            time_slot = random.choice(time_slots)
            
            # Avoid conflicts for the same group
            slot_key = (day, time_slot)
            if slot_key in used_slots:
                continue
            used_slots.add(slot_key)
            
            lesson = random.choice(faculty_lessons)
            teacher = random.choice(faculty_teachers)
            room = random.choice(rooms)
            
            # Check for conflicts (same teacher, same room at same time)
            conflict = Schedule.objects.filter(
                day_of_week=day,
                time_slot=time_slot,
                academic_year='2025-2026',
                semester='1'
            ).filter(
                models.Q(teacher=teacher) | models.Q(room=room)
            ).exists()
            
            if not conflict:
                schedule = Schedule.objects.create(
                    group=group,
                    lesson=lesson,
                    teacher=teacher,
                    room=room,
                    day_of_week=day,
                    time_slot=time_slot,
                    academic_year='2025-2026',
                    semester='1',
                    is_active=True
                )
                schedules.append(schedule)
                print(f"  ✓ {group.name} - {lesson.name} ({day} {time_slot})")
    
    return schedules

def assign_lessons_to_teachers(teachers, lessons):
    """Assign lessons to teachers."""
    print("🔗 Assigning lessons to teachers...")
    
    for teacher in teachers:
        # Get lessons from teacher's faculty
        faculty_lessons = [l for l in lessons if l.faculty == teacher.faculty]
        
        # Assign 2-4 lessons to each teacher
        num_lessons = min(random.randint(2, 4), len(faculty_lessons))
        assigned_lessons = random.sample(faculty_lessons, num_lessons)
        
        teacher.lessons.set(assigned_lessons)
        print(f"  ✓ {teacher.first_name} {teacher.last_name}: {len(assigned_lessons)} lessons")

def main():
    """Main function to populate all data."""
    print("🚀 Starting database population...")
    
    # Clear old data first
    clear_old_data()
    
    # Create new data
    admin = create_admin()
    faculties = create_faculties()
    rooms = create_rooms()
    groups = create_groups(faculties)
    lessons = create_lessons(faculties)
    teachers = create_teachers(faculties)
    students = create_students(groups)
    
    # Assign lessons to teachers
    assign_lessons_to_teachers(teachers, lessons)
    
    # Create schedules
    schedules = create_schedules(groups, teachers, lessons, rooms)
    
    print("\n🎉 Database population completed successfully!")
    print(f"📊 Summary:")
    print(f"   - 1 Admin user")
    print(f"   - {len(faculties)} Faculties")
    print(f"   - {len(groups)} Groups")
    print(f"   - {len(lessons)} Lessons")
    print(f"   - {len(rooms)} Rooms")
    print(f"   - {len(teachers)} Teachers")
    print(f"   - {len(students)} Students")
    print(f"   - {len(schedules)} Schedule entries")
    
    print(f"\n🔑 Login credentials:")
    print(f"   Admin: username=admin, password=admin123")
    print(f"   Teachers: password=teacher123")
    print(f"   Students: password=student123")

if __name__ == '__main__':
    main()

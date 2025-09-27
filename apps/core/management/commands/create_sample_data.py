# apps/core/management/commands/create_sample_data.py

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.core.models import (
    Faculty, Group, Room, Lesson, Student, Teacher, Admin, Schedule
)

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample data for the university schedule system'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating sample data...'))

        # Create Faculties
        faculties_data = [
            'Informatika va Axborot Texnologiyalari',
            'Iqtisodiyot va Menejment',
            'Muhandislik',
            'Filologiya va Tilshunoslik',
        ]
        
        faculties = {}
        for faculty_name in faculties_data:
            faculty, created = Faculty.objects.get_or_create(name=faculty_name)
            faculties[faculty_name] = faculty
            if created:
                self.stdout.write(f'Created faculty: {faculty_name}')

        # Create Rooms
        rooms_data = [
            {'number': '101', 'room_type': 'lecture', 'capacity': 50, 'has_projector': True},
            {'number': '102', 'room_type': 'lecture', 'capacity': 40, 'has_projector': True},
            {'number': '201', 'room_type': 'lab', 'capacity': 25, 'has_computer': True},
            {'number': '202', 'room_type': 'computer', 'capacity': 30, 'has_computer': True, 'has_projector': True},
            {'number': '301', 'room_type': 'seminar', 'capacity': 20},
            {'number': '302', 'room_type': 'lecture', 'capacity': 60, 'has_projector': True},
        ]
        
        rooms = {}
        for room_data in rooms_data:
            room, created = Room.objects.get_or_create(
                number=room_data['number'],
                defaults=room_data
            )
            rooms[room_data['number']] = room
            if created:
                self.stdout.write(f'Created room: {room_data["number"]}')

        # Create Groups
        groups_data = [
            {'name': 'IT-21', 'faculty': faculties['Informatika va Axborot Texnologiyalari'], 'course_year': 3},
            {'name': 'IT-22', 'faculty': faculties['Informatika va Axborot Texnologiyalari'], 'course_year': 3},
            {'name': 'EK-21', 'faculty': faculties['Iqtisodiyot va Menejment'], 'course_year': 3},
            {'name': 'MU-21', 'faculty': faculties['Muhandislik'], 'course_year': 3},
        ]
        
        groups = {}
        for group_data in groups_data:
            group, created = Group.objects.get_or_create(
                name=group_data['name'],
                defaults=group_data
            )
            groups[group_data['name']] = group
            if created:
                self.stdout.write(f'Created group: {group_data["name"]}')

        # Create Lessons
        lessons_data = [
            {'name': 'Web Dasturlash', 'lesson_type': 'lab', 'credits': 4, 'faculty': faculties['Informatika va Axborot Texnologiyalari']},
            {'name': 'Ma\'lumotlar Bazasi', 'lesson_type': 'lecture', 'credits': 3, 'faculty': faculties['Informatika va Axborot Texnologiyalari']},
            {'name': 'Algoritm va Ma\'lumotlar Tuzilishi', 'lesson_type': 'practice', 'credits': 4, 'faculty': faculties['Informatika va Axborot Texnologiyalari']},
            {'name': 'Mikroiqtisodiyot', 'lesson_type': 'lecture', 'credits': 3, 'faculty': faculties['Iqtisodiyot va Menejment']},
            {'name': 'Matematik Analiz', 'lesson_type': 'lecture', 'credits': 4, 'faculty': faculties['Muhandislik']},
        ]
        
        lessons = {}
        for lesson_data in lessons_data:
            lesson, created = Lesson.objects.get_or_create(
                name=lesson_data['name'],
                faculty=lesson_data['faculty'],
                defaults=lesson_data
            )
            lessons[lesson_data['name']] = lesson
            if created:
                self.stdout.write(f'Created lesson: {lesson_data["name"]}')

        # Create Users and Profiles
        # Create Teachers
        teachers_data = [
            {
                'username': 'a_karimov',
                'email': 'a.karimov@university.uz',
                'password': 'teacher123',
                'first_name': 'Akmal',
                'last_name': 'Karimov',
                'teacher_id': 'T001',
                'position': 'senior_lecturer',
                'faculty': faculties['Informatika va Axborot Texnologiyalari'],
                'lessons': ['Web Dasturlash', 'Ma\'lumotlar Bazasi']
            },
            {
                'username': 'n_ahmed',
                'email': 'n.ahmed@university.uz',
                'password': 'teacher123',
                'first_name': 'Nigora',
                'last_name': 'Ahmadova',
                'teacher_id': 'T002',
                'position': 'lecturer',
                'faculty': faculties['Informatika va Axborot Texnologiyalari'],
                'lessons': ['Algoritm va Ma\'lumotlar Tuzilishi']
            },
            {
                'username': 's_nazarov',
                'email': 's.nazarov@university.uz',
                'password': 'teacher123',
                'first_name': 'Sardor',
                'last_name': 'Nazarov',
                'teacher_id': 'T003',
                'position': 'professor',
                'faculty': faculties['Iqtisodiyot va Menejment'],
                'lessons': ['Mikroiqtisodiyot']
            },
        ]

        teachers = {}
        for teacher_data in teachers_data:
            user, created = User.objects.get_or_create(
                username=teacher_data['username'],
                defaults={
                    'email': teacher_data['email'],
                    'first_name': teacher_data['first_name'],
                    'last_name': teacher_data['last_name'],
                    'role': 'teacher'
                }
            )
            if created:
                user.set_password(teacher_data['password'])
                user.save()
                
            teacher, created = Teacher.objects.get_or_create(
                user=user,
                defaults={
                    'first_name': teacher_data['first_name'],
                    'last_name': teacher_data['last_name'],
                    'teacher_id': teacher_data['teacher_id'],
                    'position': teacher_data['position'],
                    'faculty': teacher_data['faculty'],
                    'email': teacher_data['email'],
                }
            )
            
            # Add lessons to teacher
            for lesson_name in teacher_data['lessons']:
                if lesson_name in lessons:
                    teacher.lessons.add(lessons[lesson_name])
            
            teachers[teacher_data['teacher_id']] = teacher
            if created:
                self.stdout.write(f'Created teacher: {teacher_data["first_name"]} {teacher_data["last_name"]}')

        # Create Students
        students_data = [
            {
                'username': 'm_toshev',
                'email': 'm.toshev@student.uz',
                'password': 'student123',
                'first_name': 'Murod',
                'last_name': 'Toshev',
                'student_id': 'S001',
                'group': groups['IT-21'],
                'faculty': faculties['Informatika va Axborot Texnologiyalari'],
            },
            {
                'username': 'l_karimova',
                'email': 'l.karimova@student.uz',
                'password': 'student123',
                'first_name': 'Lobar',
                'last_name': 'Karimova',
                'student_id': 'S002',
                'group': groups['IT-21'],
                'faculty': faculties['Informatika va Axborot Texnologiyalari'],
            },
            {
                'username': 'j_rahimov',
                'email': 'j.rahimov@student.uz',
                'password': 'student123',
                'first_name': 'Javohir',
                'last_name': 'Rahimov',
                'student_id': 'S003',
                'group': groups['IT-22'],
                'faculty': faculties['Informatika va Axborot Texnologiyalari'],
            },
        ]

        students = {}
        for student_data in students_data:
            user, created = User.objects.get_or_create(
                username=student_data['username'],
                defaults={
                    'email': student_data['email'],
                    'first_name': student_data['first_name'],
                    'last_name': student_data['last_name'],
                    'role': 'student'
                }
            )
            if created:
                user.set_password(student_data['password'])
                user.save()
                
            student, created = Student.objects.get_or_create(
                user=user,
                defaults={
                    'first_name': student_data['first_name'],
                    'last_name': student_data['last_name'],
                    'student_id': student_data['student_id'],
                    'group': student_data['group'],
                    'faculty': student_data['faculty'],
                    'email': student_data['email'],
                }
            )
            students[student_data['student_id']] = student
            if created:
                self.stdout.write(f'Created student: {student_data["first_name"]} {student_data["last_name"]}')

        # Create Schedule entries
        schedule_data = [
            # Monday IT-21
            {
                'group': groups['IT-21'],
                'lesson': lessons['Web Dasturlash'],
                'teacher': teachers['T001'],
                'room': rooms['202'],
                'day_of_week': 'monday',
                'time_slot': '08:00-09:30',
            },
            {
                'group': groups['IT-21'],
                'lesson': lessons['Ma\'lumotlar Bazasi'],
                'teacher': teachers['T001'],
                'room': rooms['101'],
                'day_of_week': 'monday',
                'time_slot': '09:40-11:10',
            },
            {
                'group': groups['IT-21'],
                'lesson': lessons['Algoritm va Ma\'lumotlar Tuzilishi'],
                'teacher': teachers['T002'],
                'room': rooms['201'],
                'day_of_week': 'monday',
                'time_slot': '11:20-12:50',
            },
            # Tuesday IT-21
            {
                'group': groups['IT-21'],
                'lesson': lessons['Web Dasturlash'],
                'teacher': teachers['T001'],
                'room': rooms['202'],
                'day_of_week': 'tuesday',
                'time_slot': '09:40-11:10',
            },
            {
                'group': groups['IT-21'],
                'lesson': lessons['Algoritm va Ma\'lumotlar Tuzilishi'],
                'teacher': teachers['T002'],
                'room': rooms['301'],
                'day_of_week': 'tuesday',
                'time_slot': '13:00-14:30',
            },
            # Wednesday IT-21
            {
                'group': groups['IT-21'],
                'lesson': lessons['Ma\'lumotlar Bazasi'],
                'teacher': teachers['T001'],
                'room': rooms['201'],
                'day_of_week': 'wednesday',
                'time_slot': '08:00-09:30',
            },
        ]

        for schedule_item in schedule_data:
            schedule, created = Schedule.objects.get_or_create(
                group=schedule_item['group'],
                lesson=schedule_item['lesson'],
                teacher=schedule_item['teacher'],
                room=schedule_item['room'],
                day_of_week=schedule_item['day_of_week'],
                time_slot=schedule_item['time_slot'],
                academic_year='2025-2026',
                semester='1',
                defaults={'is_active': True}
            )
            if created:
                self.stdout.write(f'Created schedule: {schedule_item["group"].name} - {schedule_item["lesson"].name}')

        self.stdout.write(
            self.style.SUCCESS(
                '\n' + '='*50 + '\n'
                'Sample data created successfully!\n'
                '\nLogin credentials:\n'
                '- Superuser: Xusniddin (password set during creation)\n'
                '- Teacher: a_karimov / teacher123\n'
                '- Teacher: n_ahmed / teacher123\n'
                '- Teacher: s_nazarov / teacher123\n'
                '- Student: m_toshev / student123\n'
                '- Student: l_karimova / student123\n'
                '- Student: j_rahimov / student123\n'
                '\nYou can now run: python manage.py runserver\n'
                '='*50
            )
        )

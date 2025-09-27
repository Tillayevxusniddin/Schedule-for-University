# apps/core/management/commands/system_status.py

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.core.models import Faculty, Group, Room, Lesson, Student, Teacher, Admin, Schedule

User = get_user_model()

class Command(BaseCommand):
    help = 'Display system status and statistics'

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(
                '\n' + '='*60 + '\n'
                '🎓 UNIVERSITY SCHEDULE SYSTEM STATUS\n'
                '='*60
            )
        )

        # Count statistics
        stats = {
            'Users': User.objects.count(),
            'Students': Student.objects.count(),
            'Teachers': Teacher.objects.count(),
            'Admins': Admin.objects.count(),
            'Faculties': Faculty.objects.count(),
            'Groups': Group.objects.count(),
            'Rooms': Room.objects.count(),
            'Lessons': Lesson.objects.count(),
            'Schedule Entries': Schedule.objects.count(),
            'Active Schedules': Schedule.objects.filter(is_active=True).count(),
        }

        # Display statistics
        self.stdout.write('\n📊 DATABASE STATISTICS:')
        for key, value in stats.items():
            self.stdout.write(f'   {key}: {value}')

        # Display faculties and their groups
        self.stdout.write('\n🏛️ FACULTIES & GROUPS:')
        for faculty in Faculty.objects.prefetch_related('groups'):
            group_count = faculty.groups.count()
            self.stdout.write(f'   📚 {faculty.name} ({group_count} groups)')
            for group in faculty.groups.all()[:3]:  # Show first 3 groups
                self.stdout.write(f'      └── {group.name} (Course {group.course_year})')
            if group_count > 3:
                self.stdout.write(f'      └── ... and {group_count - 3} more')

        # Display sample users
        self.stdout.write('\n👥 SAMPLE USERS:')
        
        # Teachers
        teachers = Teacher.objects.select_related('user')[:3]
        if teachers:
            self.stdout.write('   👨‍🏫 Teachers:')
            for teacher in teachers:
                self.stdout.write(f'      • {teacher.first_name} {teacher.last_name} ({teacher.user.username})')
        
        # Students
        students = Student.objects.select_related('user', 'group')[:3]
        if students:
            self.stdout.write('   👨‍🎓 Students:')
            for student in students:
                self.stdout.write(f'      • {student.first_name} {student.last_name} - {student.group.name} ({student.user.username})')

        # Current week schedule summary
        from collections import defaultdict
        schedule_by_day = defaultdict(int)
        for schedule in Schedule.objects.filter(is_active=True):
            schedule_by_day[schedule.day_of_week] += 1

        if schedule_by_day:
            self.stdout.write('\n📅 WEEKLY SCHEDULE SUMMARY:')
            days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
            day_names = {
                'monday': 'Dushanba',
                'tuesday': 'Seshanba', 
                'wednesday': 'Chorshanba',
                'thursday': 'Payshanba',
                'friday': 'Juma',
                'saturday': 'Shanba'
            }
            for day in days:
                count = schedule_by_day.get(day, 0)
                self.stdout.write(f'   {day_names[day]}: {count} classes')

        self.stdout.write(
            self.style.SUCCESS(
                '\n' + '='*60 + '\n'
                '✅ System is operational!\n'
                '🌐 Access: http://127.0.0.1:8000/\n'
                '⚙️  Admin: http://127.0.0.1:8000/admin/\n'
                '='*60
            )
        )

# University Schedule Management System 🎓

A Django-based web application for managing university schedules with role-based access control for students, teachers, and administrators.

## Features

### 🔐 Authentication & Authorization

- Custom user model with role-based access (Admin, Teacher, Student)
- Secure login/logout system
- Role-specific dashboard redirects

### 👨‍🎓 Student Features

- View personal class schedule by day
- Filter schedule by weekdays
- Beautiful responsive interface
- Group and faculty information display

### 👨‍🏫 Teacher Features

- View teaching schedule by day
- See assigned classes and rooms
- Student group information
- Professional position display

### 🏛️ Admin Features

- Full Django admin interface
- Manage all entities (Faculties, Groups, Rooms, Lessons, Users)
- Comprehensive schedule management
- Data integrity with constraints

### 📊 Core Models

- **Faculty**: University departments
- **Group**: Student groups with course years
- **Room**: Classrooms with type and capacity
- **Lesson**: Subjects with types and credits
- **Schedule**: Class timetable with conflict prevention
- **User Profiles**: Student, Teacher, and Admin profiles

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- pip

### Installation

1. **Clone the repository:**

```bash
git clone <repository-url>
cd university_schedule
```

2. **Create and activate virtual environment:**

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Apply database migrations:**

```bash
python manage.py migrate
```

5. **Create sample data:**

```bash
python manage.py create_sample_data
```

6. **Create superuser (optional):**

```bash
python manage.py createsuperuser
```

7. **Run the development server:**

```bash
python manage.py runserver
```

8. **Access the application:**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 👥 Sample Login Credentials

After running `create_sample_data`, you can use these accounts:

### Teachers

- **Username:** `a_karimov` | **Password:** `teacher123`
- **Username:** `n_ahmed` | **Password:** `teacher123`
- **Username:** `s_nazarov` | **Password:** `teacher123`

### Students

- **Username:** `m_toshev` | **Password:** `student123`
- **Username:** `l_karimova` | **Password:** `student123`
- **Username:** `j_rahimov` | **Password:** `student123`

### Admin

- **Username:** Set during superuser creation

## 🏗️ Project Structure

```
university_schedule/
├── apps/
│   ├── authentication/      # Custom user authentication
│   ├── core/               # Core models and business logic
│   └── dashboard/          # Main dashboard views
├── config/                 # Django settings and main URLs
├── templates/              # HTML templates
│   ├── base.html          # Base template
│   ├── login.html         # Login page
│   ├── error.html         # Error page
│   └── dashboard/         # Dashboard templates
├── static/                # Static files (CSS, JS, images)
├── manage.py              # Django management script
└── requirements.txt       # Python dependencies
```

## 🎨 Technology Stack

- **Backend:** Django 4.2
- **Database:** SQLite (development)
- **Frontend:** Bootstrap 5.3.3
- **Language:** Python 3.12
- **UI Language:** Uzbek

## 📈 Next Steps for Development

### Immediate Improvements

1. **Add API endpoints** for mobile app integration
2. **Implement bulk schedule import** from Excel/CSV
3. **Add email notifications** for schedule changes
4. **Create attendance tracking** system
5. **Add schedule conflict detection** UI warnings

### Advanced Features

1. **Real-time notifications** with Django Channels
2. **Mobile app** with Flutter/React Native
3. **Advanced reporting** with charts and analytics
4. **Multi-language support** (Uzbek, Russian, English)
5. **Integration with university systems** (LMS, grade management)

### Technical Enhancements

1. **PostgreSQL** for production database
2. **Redis** for caching and sessions
3. **Celery** for background tasks
4. **Docker** containerization
5. **CI/CD pipeline** with GitHub Actions

## 🔧 Development Commands

```bash
# Create new Django app
python manage.py startapp <app_name>

# Make migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files (production)
python manage.py collectstatic

# Run tests
python manage.py test

# Create sample data
python manage.py create_sample_data
```

## 📝 Database Schema

### Key Relationships

- **User** → **Student/Teacher/Admin** (One-to-One)
- **Faculty** → **Groups, Lessons, Students, Teachers** (One-to-Many)
- **Group** → **Students** (One-to-Many)
- **Teacher** → **Lessons** (Many-to-Many)
- **Schedule** → **Group, Lesson, Teacher, Room** (Many-to-One)

### Constraints

- Unique schedules per room, teacher, and group per time slot
- Email uniqueness across all user types
- Faculty-specific lessons and groups

## 🐛 Troubleshooting

### Common Issues

1. **ImportError: No module named 'apps'**

   - Ensure you're in the project root directory
   - Check virtual environment activation

2. **Database locked errors**

   - Stop the development server
   - Delete `db.sqlite3` and re-run migrations

3. **Static files not loading**
   - Run `python manage.py collectstatic`
   - Check `STATIC_ROOT` and `STATIC_URL` settings

## 📄 License

This project is for educational purposes. Feel free to use and modify as needed.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

---

Built with ❤️ using Django

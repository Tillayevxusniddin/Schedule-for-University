# apps/authentication/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth import get_user_model
from apps.core.models import Student, Teacher, Admin

User = get_user_model()

def custom_login_view(request):
    """
    Custom login view with enhanced functionality.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me')
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Set session expiry based on remember me
                if not remember_me:
                    request.session.set_expiry(0)  # Browser session
                else:
                    request.session.set_expiry(86400 * 30)  # 30 days
                
                messages.success(request, f'Xush kelibsiz, {user.first_name or user.username}!')
                
                # Redirect based on user role
                next_page = request.GET.get('next')
                if next_page:
                    return redirect(next_page)
                
                # Role-based redirection
                if user.role == 'admin':
                    return redirect('dashboard:admin_dashboard')
                elif user.role == 'teacher':
                    return redirect('dashboard:teacher_dashboard')
                elif user.role == 'student':
                    return redirect('dashboard:student_dashboard')
                else:
                    return redirect('dashboard:home')
            else:
                messages.error(request, 'Login yoki parol noto\'g\'ri. Qayta urinib ko\'ring.')
        else:
            messages.error(request, 'Login va parolni kiriting.')
    
    return render(request, 'authentication/login.html')

@login_required
def custom_logout_view(request):
    """
    Custom logout view with message.
    """
    user_name = request.user.first_name or request.user.username
    logout(request)
    messages.info(request, f'Tizimdan muvaffaqiyatli chiqdingiz. Xayr, {user_name}!')
    return redirect('authentication:custom_login')

@login_required
def profile_view(request):
    """
    User profile view based on role.
    """
    user = request.user
    context = {'user': user}
    
    try:
        if user.role == 'student':
            profile = Student.objects.get(user=user)
            context.update({
                'profile': profile,
                'profile_type': 'student',
                'group': profile.group,
                'faculty': profile.faculty
            })
        elif user.role == 'teacher':
            profile = Teacher.objects.get(user=user)
            lessons = profile.lessons.all()
            context.update({
                'profile': profile,
                'profile_type': 'teacher',
                'lessons': lessons,
                'faculty': profile.faculty
            })
        elif user.role == 'admin':
            try:
                profile = Admin.objects.get(user=user)
                context.update({
                    'profile': profile,
                    'profile_type': 'admin'
                })
            except Admin.DoesNotExist:
                # For superusers without admin profile
                context.update({
                    'profile_type': 'superuser'
                })
    except (Student.DoesNotExist, Teacher.DoesNotExist):
        context.update({'profile_type': 'incomplete'})
    
    return render(request, 'authentication/profile.html', context)

@require_http_methods(["GET"])
def check_username_availability(request):
    """
    AJAX view to check username availability.
    """
    username = request.GET.get('username', '').strip()
    if not username:
        return JsonResponse({'available': False, 'message': 'Username is required'})
    
    is_available = not User.objects.filter(username=username).exists()
    message = 'Username available' if is_available else 'Username already taken'
    
    return JsonResponse({
        'available': is_available,
        'message': message
    })

@login_required
def change_password_view(request):
    """
    Change password view.
    """
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        user = request.user
        
        if not user.check_password(current_password):
            messages.error(request, 'Joriy parol noto\'g\'ri.')
        elif new_password != confirm_password:
            messages.error(request, 'Yangi parollar mos kelmaydi.')
        elif len(new_password) < 8:
            messages.error(request, 'Parol kamida 8 ta belgidan iborat bo\'lishi kerak.')
        else:
            user.set_password(new_password)
            user.save()
            messages.success(request, 'Parol muvaffaqiyatli o\'zgartirildi. Qayta kiring.')
            return redirect('login')
    
    return render(request, 'authentication/change_password.html')

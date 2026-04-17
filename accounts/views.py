from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg

from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm
from .models import User
from courses.models import Course, Enrolment
from assignments.models import Assignment, Submission
from grades.models import Grade
from notifications.models import Notification


def register_view(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            Notification.objects.create(
                recipient=user,
                title='Welcome to EduTrack Pro!',
                message=f'Hello {user.first_name}, your account has been created successfully. Explore your dashboard to get started.',
                notification_type='info',
            )
            messages.success(request, 'Registration successful! Welcome to EduTrack Pro.')
            return redirect('accounts:dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('accounts:dashboard')
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Handle user logout."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    """Role-based dashboard."""
    user = request.user
    context = {'user': user}

    if user.is_student:
        enrolments = Enrolment.objects.filter(student=user).select_related('course', 'course__instructor')
        enrolled_courses = [e.course for e in enrolments]
        submissions = Submission.objects.filter(student=user).select_related('assignment')
        grades = Grade.objects.filter(student=user).select_related('assignment', 'assignment__course')
        pending_assignments = Assignment.objects.filter(
            course__in=enrolled_courses
        ).exclude(
            submissions__student=user
        ).order_by('due_date')[:5]

        context.update({
            'enrolled_courses': enrolled_courses,
            'total_courses': len(enrolled_courses),
            'total_submissions': submissions.count(),
            'total_grades': grades.count(),
            'recent_grades': grades.order_by('-graded_at')[:5],
            'pending_assignments': pending_assignments,
        })

    elif user.is_instructor:
        courses = Course.objects.filter(instructor=user).annotate(
            student_count=Count('enrolments')
        )
        total_students = Enrolment.objects.filter(course__instructor=user).count()
        assignments = Assignment.objects.filter(course__instructor=user)
        pending_submissions = Submission.objects.filter(
            assignment__course__instructor=user,
            grade__isnull=True,
        ).select_related('student', 'assignment')[:10]

        context.update({
            'courses': courses,
            'total_courses': courses.count(),
            'total_students': total_students,
            'total_assignments': assignments.count(),
            'pending_submissions': pending_submissions,
        })

    elif user.is_admin_user:
        context.update({
            'total_users': User.objects.count(),
            'total_students': User.objects.filter(role='student').count(),
            'total_instructors': User.objects.filter(role='instructor').count(),
            'total_courses': Course.objects.count(),
            'total_assignments': Assignment.objects.count(),
            'total_submissions': Submission.objects.count(),
            'recent_users': User.objects.order_by('-date_joined')[:10],
            'recent_courses': Course.objects.order_by('-created_at')[:10],
        })

    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    """View and edit user profile."""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})

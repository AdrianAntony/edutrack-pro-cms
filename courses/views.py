from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Course, Enrolment, CourseMaterial, Announcement
from .forms import CourseForm, CourseMaterialForm, AnnouncementForm
from notifications.models import Notification


def role_required(roles):
    """Decorator to restrict access by role."""
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('accounts:dashboard')
            return view_func(request, *args, **kwargs)
        wrapper.__name__ = view_func.__name__
        return wrapper
    return decorator


@login_required
def course_list(request):
    """List all available courses."""
    courses = Course.objects.filter(is_active=True).select_related('instructor')
    enrolled_course_ids = []
    if request.user.is_student:
        enrolled_course_ids = Enrolment.objects.filter(
            student=request.user
        ).values_list('course_id', flat=True)

    context = {
        'courses': courses,
        'enrolled_course_ids': list(enrolled_course_ids),
    }
    return render(request, 'courses/course_list.html', context)


@login_required
@role_required(['instructor'])
def course_create(request):
    """Create a new course (instructor only)."""
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, f'Course "{course.title}" created successfully!')
            return redirect('courses:course_detail', pk=course.pk)
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'action': 'Create'})


@login_required
@role_required(['instructor'])
def course_edit(request, pk):
    """Edit an existing course (instructor only, own courses)."""
    course = get_object_or_404(Course, pk=pk, instructor=request.user)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, f'Course "{course.title}" updated successfully!')
            return redirect('courses:course_detail', pk=course.pk)
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'action': 'Edit', 'course': course})


@login_required
def course_detail(request, pk):
    """View course details, materials, and announcements."""
    course = get_object_or_404(Course.objects.select_related('instructor'), pk=pk)
    is_enrolled = False
    if request.user.is_student:
        is_enrolled = Enrolment.objects.filter(student=request.user, course=course).exists()

    materials = course.materials.all()
    announcements = course.announcements.all()[:10]
    enrolled_students = Enrolment.objects.filter(course=course).select_related('student')

    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'materials': materials,
        'announcements': announcements,
        'enrolled_students': enrolled_students,
    }
    return render(request, 'courses/course_detail.html', context)


@login_required
@role_required(['student'])
def course_enrol(request, pk):
    """Enrol a student in a course."""
    course = get_object_or_404(Course, pk=pk, is_active=True)

    if course.is_full:
        messages.warning(request, 'This course is full.')
        return redirect('courses:course_detail', pk=pk)

    enrolment, created = Enrolment.objects.get_or_create(
        student=request.user,
        course=course,
    )

    if created:
        Notification.objects.create(
            recipient=request.user,
            title='Enrolment Successful',
            message=f'You have been enrolled in {course.code} - {course.title}.',
            notification_type='success',
        )
        Notification.objects.create(
            recipient=course.instructor,
            title='New Student Enrolled',
            message=f'{request.user.get_full_name() or request.user.username} has enrolled in {course.code}.',
            notification_type='info',
        )
        messages.success(request, f'Successfully enrolled in {course.title}!')
    else:
        messages.info(request, 'You are already enrolled in this course.')

    return redirect('courses:course_detail', pk=pk)


@login_required
@role_required(['student'])
def course_unenrol(request, pk):
    """Remove student enrolment from a course."""
    course = get_object_or_404(Course, pk=pk)
    enrolment = Enrolment.objects.filter(student=request.user, course=course)
    if enrolment.exists():
        enrolment.delete()
        messages.success(request, f'You have unenrolled from {course.title}.')
    return redirect('courses:course_list')


@login_required
@role_required(['instructor'])
def add_material(request, pk):
    """Upload course material (instructor only)."""
    course = get_object_or_404(Course, pk=pk, instructor=request.user)
    if request.method == 'POST':
        form = CourseMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.course = course
            material.save()
            # Notify enrolled students
            for enrolment in course.enrolments.all():
                Notification.objects.create(
                    recipient=enrolment.student,
                    title='New Course Material',
                    message=f'New material "{material.title}" has been added to {course.code}.',
                    notification_type='info',
                )
            messages.success(request, 'Material uploaded successfully!')
            return redirect('courses:course_detail', pk=pk)
    else:
        form = CourseMaterialForm()
    return render(request, 'courses/add_material.html', {'form': form, 'course': course})


@login_required
@role_required(['instructor'])
def add_announcement(request, pk):
    """Post a course announcement (instructor only)."""
    course = get_object_or_404(Course, pk=pk, instructor=request.user)
    if request.method == 'POST':
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.course = course
            announcement.author = request.user
            announcement.save()
            # Notify enrolled students
            for enrolment in course.enrolments.all():
                Notification.objects.create(
                    recipient=enrolment.student,
                    title='New Announcement',
                    message=f'{course.code}: {announcement.title}',
                    notification_type='info',
                )
            messages.success(request, 'Announcement posted successfully!')
            return redirect('courses:course_detail', pk=pk)
    else:
        form = AnnouncementForm()
    return render(request, 'courses/add_announcement.html', {'form': form, 'course': course})

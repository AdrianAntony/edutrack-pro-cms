from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Assignment, Submission
from .forms import AssignmentForm, SubmissionForm
from courses.models import Course, Enrolment
from notifications.models import Notification


@login_required
def assignment_list(request, course_pk):
    """List assignments for a course."""
    course = get_object_or_404(Course, pk=course_pk)
    assignments = Assignment.objects.filter(course=course)

    # Check enrolment for students
    if request.user.is_student:
        is_enrolled = Enrolment.objects.filter(student=request.user, course=course).exists()
        if not is_enrolled:
            messages.warning(request, 'You must be enrolled in this course to view assignments.')
            return redirect('courses:course_detail', pk=course_pk)

    context = {
        'course': course,
        'assignments': assignments,
    }
    return render(request, 'assignments/assignment_list.html', context)


@login_required
def assignment_create(request, course_pk):
    """Create assignment (instructor only)."""
    course = get_object_or_404(Course, pk=course_pk, instructor=request.user)
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.course = course
            assignment.save()
            # Notify enrolled students
            for enrolment in course.enrolments.all():
                Notification.objects.create(
                    recipient=enrolment.student,
                    title='New Assignment',
                    message=f'New assignment "{assignment.title}" in {course.code}. Due: {assignment.due_date.strftime("%b %d, %Y %H:%M")}',
                    notification_type='warning',
                )
            messages.success(request, f'Assignment "{assignment.title}" created!')
            return redirect('assignments:assignment_list', course_pk=course_pk)
    else:
        form = AssignmentForm()
    return render(request, 'assignments/assignment_form.html', {'form': form, 'course': course})


@login_required
def assignment_detail(request, pk):
    """View assignment details and submit."""
    assignment = get_object_or_404(Assignment.objects.select_related('course', 'course__instructor'), pk=pk)
    course = assignment.course
    submission = None
    submissions = None

    if request.user.is_student:
        submission = Submission.objects.filter(assignment=assignment, student=request.user).first()
    elif request.user == course.instructor or request.user.is_admin_user:
        submissions = Submission.objects.filter(assignment=assignment).select_related('student')

    context = {
        'assignment': assignment,
        'course': course,
        'submission': submission,
        'submissions': submissions,
    }
    return render(request, 'assignments/assignment_detail.html', context)


@login_required
def submit_assignment(request, pk):
    """Submit an assignment (student only)."""
    assignment = get_object_or_404(Assignment, pk=pk)
    course = assignment.course

    # Check enrolment
    if not Enrolment.objects.filter(student=request.user, course=course).exists():
        messages.error(request, 'You must be enrolled in this course.')
        return redirect('courses:course_list')

    # Check existing submission
    existing = Submission.objects.filter(assignment=assignment, student=request.user).first()

    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES, instance=existing)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = request.user
            submission.save()
            # Notify instructor
            Notification.objects.create(
                recipient=course.instructor,
                title='New Submission',
                message=f'{request.user.get_full_name() or request.user.username} submitted "{assignment.title}" in {course.code}.',
                notification_type='info',
            )
            messages.success(request, 'Assignment submitted successfully!')
            return redirect('assignments:assignment_detail', pk=pk)
    else:
        form = SubmissionForm(instance=existing)

    return render(request, 'assignments/submit_assignment.html', {
        'form': form,
        'assignment': assignment,
        'course': course,
        'existing': existing,
    })


@login_required
def view_submissions(request, pk):
    """View all submissions for an assignment (instructor only)."""
    assignment = get_object_or_404(Assignment, pk=pk, course__instructor=request.user)
    submissions = Submission.objects.filter(assignment=assignment).select_related('student')

    context = {
        'assignment': assignment,
        'submissions': submissions,
        'course': assignment.course,
    }
    return render(request, 'assignments/view_submissions.html', context)

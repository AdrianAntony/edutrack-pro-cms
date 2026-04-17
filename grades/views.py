from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Grade
from .forms import GradeForm
from assignments.models import Assignment, Submission
from notifications.models import Notification


@login_required
def grade_submission(request, submission_pk):
    """Grade a student's submission (instructor only)."""
    submission = get_object_or_404(
        Submission.objects.select_related('assignment', 'assignment__course', 'student'),
        pk=submission_pk,
    )
    assignment = submission.assignment
    course = assignment.course

    # Only the course instructor can grade
    if request.user != course.instructor:
        messages.error(request, 'You do not have permission to grade this submission.')
        return redirect('accounts:dashboard')

    # Check for existing grade
    existing_grade = Grade.objects.filter(submission=submission).first()

    if request.method == 'POST':
        form = GradeForm(request.POST, instance=existing_grade)
        if form.is_valid():
            grade = form.save(commit=False)
            grade.assignment = assignment
            grade.student = submission.student
            grade.submission = submission
            grade.graded_by = request.user
            grade.save()
            # Notify student
            Notification.objects.create(
                recipient=submission.student,
                title='Assignment Graded',
                message=f'Your submission for "{assignment.title}" in {course.code} has been graded. Score: {grade.marks}/{assignment.max_marks}',
                notification_type='success',
            )
            messages.success(request, f'Grade submitted: {grade.marks}/{assignment.max_marks}')
            return redirect('assignments:view_submissions', pk=assignment.pk)
    else:
        form = GradeForm(instance=existing_grade)

    return render(request, 'grades/grade_submission.html', {
        'form': form,
        'submission': submission,
        'assignment': assignment,
        'course': course,
        'existing_grade': existing_grade,
    })


@login_required
def student_grades(request):
    """View all grades for the logged-in student."""
    if not request.user.is_student:
        messages.error(request, 'Only students can view grades.')
        return redirect('accounts:dashboard')

    grades = Grade.objects.filter(student=request.user).select_related(
        'assignment', 'assignment__course', 'graded_by'
    )

    # Calculate overall stats
    total_marks = sum(float(g.marks) for g in grades) if grades else 0
    total_max = sum(g.assignment.max_marks for g in grades) if grades else 0
    overall_percentage = round((total_marks / total_max) * 100, 1) if total_max > 0 else 0

    context = {
        'grades': grades,
        'total_marks': total_marks,
        'total_max': total_max,
        'overall_percentage': overall_percentage,
    }
    return render(request, 'grades/student_grades.html', context)


@login_required
def course_grades(request, course_pk):
    """View all grades for a course (instructor only)."""
    from courses.models import Course
    course = get_object_or_404(Course, pk=course_pk, instructor=request.user)
    grades = Grade.objects.filter(
        assignment__course=course
    ).select_related('assignment', 'student')

    context = {
        'course': course,
        'grades': grades,
    }
    return render(request, 'grades/course_grades.html', context)

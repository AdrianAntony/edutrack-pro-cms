from django.db import models
from django.conf import settings
from assignments.models import Assignment, Submission


class Grade(models.Model):
    """Grade assigned by instructor for a submission."""

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='grades',
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='grades',
        limit_choices_to={'role': 'student'},
    )
    submission = models.OneToOneField(
        Submission,
        on_delete=models.CASCADE,
        related_name='grade',
    )
    marks = models.DecimalField(max_digits=5, decimal_places=2)
    feedback = models.TextField(blank=True, default='')
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='graded_assignments',
        limit_choices_to={'role': 'instructor'},
    )
    graded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['assignment', 'student']
        ordering = ['-graded_at']

    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}: {self.marks}/{self.assignment.max_marks}"

    @property
    def percentage(self):
        if self.assignment.max_marks > 0:
            return round((float(self.marks) / self.assignment.max_marks) * 100, 1)
        return 0

    @property
    def letter_grade(self):
        pct = self.percentage
        if pct >= 90:
            return 'A+'
        elif pct >= 80:
            return 'A'
        elif pct >= 70:
            return 'B'
        elif pct >= 60:
            return 'C'
        elif pct >= 50:
            return 'D'
        else:
            return 'F'

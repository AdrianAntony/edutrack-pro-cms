from django.contrib import admin
from .models import Grade


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'marks', 'graded_by', 'graded_at')
    list_filter = ('graded_at',)
    search_fields = ('student__username', 'assignment__title')

from django.urls import path
from . import views

app_name = 'grades'

urlpatterns = [
    path('submission/<int:submission_pk>/grade/', views.grade_submission, name='grade_submission'),
    path('my-grades/', views.student_grades, name='student_grades'),
    path('course/<int:course_pk>/', views.course_grades, name='course_grades'),
]

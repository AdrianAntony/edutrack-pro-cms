from django.urls import path
from . import views

app_name = 'assignments'

urlpatterns = [
    path('course/<int:course_pk>/', views.assignment_list, name='assignment_list'),
    path('course/<int:course_pk>/create/', views.assignment_create, name='assignment_create'),
    path('<int:pk>/', views.assignment_detail, name='assignment_detail'),
    path('<int:pk>/submit/', views.submit_assignment, name='submit_assignment'),
    path('<int:pk>/submissions/', views.view_submissions, name='view_submissions'),
]

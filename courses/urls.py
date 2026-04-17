from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('create/', views.course_create, name='course_create'),
    path('<int:pk>/', views.course_detail, name='course_detail'),
    path('<int:pk>/edit/', views.course_edit, name='course_edit'),
    path('<int:pk>/enrol/', views.course_enrol, name='course_enrol'),
    path('<int:pk>/unenrol/', views.course_unenrol, name='course_unenrol'),
    path('<int:pk>/material/add/', views.add_material, name='add_material'),
    path('<int:pk>/announcement/add/', views.add_announcement, name='add_announcement'),
]

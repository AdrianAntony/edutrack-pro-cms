from django import forms
from .models import Course, CourseMaterial, Announcement


class CourseForm(forms.ModelForm):
    """Form for creating and editing courses."""

    class Meta:
        model = Course
        fields = ['title', 'code', 'description', 'category', 'credits', 'max_students']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Course title'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., CS101'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Course description'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Computer Science'}),
            'credits': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'max_students': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }


class CourseMaterialForm(forms.ModelForm):
    """Form for uploading course materials."""

    class Meta:
        model = CourseMaterial
        fields = ['title', 'description', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Material title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief description'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }


class AnnouncementForm(forms.ModelForm):
    """Form for creating course announcements."""

    class Meta:
        model = Announcement
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Announcement title'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Announcement content'}),
        }

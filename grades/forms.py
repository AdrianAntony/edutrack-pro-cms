from django import forms
from .models import Grade


class GradeForm(forms.ModelForm):
    """Form for grading a submission."""

    class Meta:
        model = Grade
        fields = ['marks', 'feedback']
        widgets = {
            'marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.5',
                'min': '0',
                'placeholder': 'Enter marks',
            }),
            'feedback': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Provide feedback to the student',
            }),
        }

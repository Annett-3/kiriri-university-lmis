from django import forms
from .models import Assignment, CustomUser

class AssignmentForm(forms.ModelForm):

    class Meta:
        model  = Assignment
        fields = [
            'course',
            'title',
            'description',
            'file',
            'max_marks',
            'due_date',
        ]

        widgets = {
            'course': forms.Select(attrs={
                'class': 'form-control'
            }),

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter assignment title'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Enter assignment instructions or description'
            }),

            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),

            'max_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'e.g. 100'
            }),

            'due_date': forms.DateTimeInput(
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local'
                },
                format='%Y-%m-%dT%H:%M'
            ),
        }
        


class ProfileForm(forms.ModelForm):

    class Meta:
        model = CustomUser
        fields = [
            'first_name',
            'last_name',
            'email',
            'phone',
            'profile_picture',
            'faculty',
            'programme',
            'year_of_study',
            'semester',
        ]

        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'profile_picture': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'faculty': forms.Select(attrs={
                'class': 'form-control'
            }),
            'programme': forms.Select(attrs={
                'class': 'form-control'
            }),
            'year_of_study': forms.Select(attrs={
                'class': 'form-control'
            }),
            'semester': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

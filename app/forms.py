from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
User = get_user_model()

from .models import Attendance, ClassRoom

class UserSignupForm(UserCreationForm):
    Role_choices = [
        ('teacher', 'Teacher'),
        ('student', 'Student'),
        ('admin', 'Admin')
    ]
    
    role = forms.ChoiceField(
        choices=Role_choices, 
        required=True, 
        widget=forms.Select(attrs={'class':'form-select', 'id': 'role-select'})
    )

    firstname = forms.CharField(required=True, widget=forms.TextInput(attrs={'class':'form-control'}))
    lastname = forms.CharField(required=True, widget=forms.TextInput(attrs={'class':'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class':'form-control'}))
    
    roll_number = forms.CharField(
        required=False, 
        widget=forms.NumberInput(attrs={'class':'form-control'})
    )
    classroom = forms.ModelChoiceField(
        queryset=ClassRoom.objects.all(), 
        required=False, 
        widget=forms.Select(attrs={'class':'form-select'})
    )

    class Meta:
        model = User
        fields = ['firstname', 'lastname', 'email', 'role', 'roll_number', 'classroom']

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        roll_number = cleaned_data.get('roll_number')
        classroom = cleaned_data.get('classroom')

        if role == 'student':
            if not roll_number:
                self.add_error('roll_number', "Roll Number is required for students.")
            if not classroom:
                self.add_error('classroom', "Classroom is required for students.")
        
        return cleaned_data
        
    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['firstname']
        user.last_name = self.cleaned_data['lastname']
        user.role = self.cleaned_data['role']
        
        if user.role == 'student':
            user.roll_number = self.cleaned_data['roll_number']
            user.classroom = self.cleaned_data['classroom']
            
        if commit:
            user.save()
        return user
            
class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status', 'notes']
        widgets = {
            'student': forms.Select(attrs={'class':'form-select'}),
            'date': forms.DateInput(attrs={'type':'date', 'class':'form-control'}),
            'status': forms.Select(attrs={'class':'form-select'}),
            'notes': forms.TextInput(attrs={'class':'form-control', 'placeholder':'Optional notes'}),
        }

class StudentSearchForm(forms.Form):
    classroom = forms.ModelChoiceField(queryset=ClassRoom.objects.all(), required=False, widget=forms.Select(attrs={'class':'form-select'}))
    roll_number = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class':'form-control','placeholder':'Roll number'}))


class StudentForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'roll_number', 'classroom']
        widgets = {
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name': forms.TextInput(attrs={'class':'form-control'}),
            'roll_number': forms.NumberInput(attrs={'class':'form-control'}), 
            'classroom': forms.Select(attrs={'class':'form-select'}),
        }
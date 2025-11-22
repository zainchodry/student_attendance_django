from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    Role_choices = [
        ('teacher', 'Teacher'),
        ('student', 'Student'),
        ('admin', 'Admin')
    ]
    role = models.CharField(max_length=30, choices=Role_choices, default='student')
    roll_number = models.IntegerField(null=True, blank=True) # Added blank=True for consistency
    classroom = models.ForeignKey('ClassRoom', null=True, blank=True, on_delete=models.SET_NULL, related_name='students')

    def __str__(self):
        return self.username


class ClassRoom(models.Model):
    name = models.CharField(max_length=100, unique=True)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='classrooms')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('P', 'Present'),
        ('A', 'Absent'),
        ('L', 'Late'),
        ('E', 'Excused'),
    ]
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P')
    notes = models.CharField(max_length=200, blank=True)
    marked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    marked_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.student} | {self.date} | {self.get_status_display()}"
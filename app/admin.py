from django.contrib import admin
from .models import User    

from django.contrib import admin
from .models import ClassRoom, Attendance


@admin.register(ClassRoom)
class ClassRoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'teacher')
    search_fields = ('name',)


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'status', 'marked_by', 'marked_at')
    list_filter = ('status', 'date')
    search_fields = ('student__first_name', 'student__last_name', 'student__roll_number')

admin.site.register(User)
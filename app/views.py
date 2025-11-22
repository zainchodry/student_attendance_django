from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .models import ClassRoom, Attendance, User
from .forms import UserSignupForm, StudentSearchForm, StudentForm 
from datetime import date


ROLE_STUDENT = "student"
ROLE_TEACHER = "teacher"

def is_teacher(user):
    return user.role == ROLE_TEACHER

def is_student(user):
    return user.role == ROLE_STUDENT

def signup(request):
    if request.method == 'POST':
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.save()
            messages.success(request, "Signup successful!")
            return redirect('login')
    else:
        form = UserSignupForm()
    return render(request, 'app/signup.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome {user.username}")
            return redirect('student_list')
    else:
        form = AuthenticationForm()
    return render(request, 'app/login.html', {'form': form})

@login_required
def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('login')


@login_required
def student_list(request):
    if is_student(request.user):
        return redirect('student_attendance', student_id=request.user.id)

    students = User.objects.filter(role='student').select_related('classroom')
    
    form = StudentSearchForm(request.GET)
    if form.is_valid():
        classroom = form.cleaned_data.get('classroom')
        roll_number = form.cleaned_data.get('roll_number')
        
        if classroom:
            students = students.filter(classroom=classroom)
        
        if roll_number:
            students = students.filter(roll_number=roll_number)

    return render(request, 'app/student_list.html', {'students': students, 'form': form})
@login_required
def add_student(request):
    if is_student(request.user):
        messages.error(request, "You are not allowed.")
        return redirect('student_attendance', student_id=request.user.id)

    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            new_student = form.save(commit=False)
            new_student.role = ROLE_STUDENT
            new_student.save()
            messages.success(request, "Student added successfully!")
            return redirect('student_list')
    else:
        form = StudentForm()

    return render(request, 'app/add_student.html', {'form': form})

@login_required
def update_student(request, student_id):
    if not is_teacher(request.user):
        messages.error(request, "You are not allowed.")
        return redirect('student_attendance', student_id=request.user.id)

    student = get_object_or_404(User.objects.filter(role=ROLE_STUDENT), id=student_id)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student) 
        if form.is_valid():
            form.save()
            messages.success(request, "Student updated successfully!")
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)

    return render(request, 'app/update_student.html', {'form': form, 'student': student})

@login_required
def delete_student(request, student_id):
    if not is_teacher(request.user):
        messages.error(request, "You are not allowed.")
        return redirect('student_attendance', student_id=request.user.id)

    student = get_object_or_404(User.objects.filter(role=ROLE_STUDENT), id=student_id)
    student.delete()
    messages.success(request, "Student deleted successfully!")
    return redirect('student_list')

@login_required
def mark_attendance(request, classroom_id):
    if not is_teacher(request.user):
        messages.error(request, "You are not allowed.")
        return redirect('student_attendance', student_id=request.user.id)

    classroom = get_object_or_404(ClassRoom, id=classroom_id)
    students = classroom.students.filter(role=ROLE_STUDENT).order_by('roll_number')

    if request.method == 'POST':
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            if status:
                Attendance.objects.update_or_create(
                    student=student,
                    date=date.today(),
                    defaults={'status': status, 'marked_by': request.user}
                )
        messages.success(request, "Attendance marked successfully!")
        return redirect('student_list')

    return render(request, 'app/mark_attendance.html', {
        'classroom': classroom,
        'students': students,
        'today': date.today()
    })

@login_required
def student_attendance(request, student_id):
    if is_student(request.user):
        if request.user.id != student_id:
            messages.error(request, "You can view only your own attendance.")
            return redirect('student_attendance', student_id=request.user.id)
        
        student = request.user 
        attendances = student.attendances.all().order_by('-date')

        return render(request, 'app/student_attendance.html', {
            'student': student,
            'attendances': attendances
        })
    
    elif is_teacher(request.user):
        student = get_object_or_404(User.objects.filter(role=ROLE_STUDENT), id=student_id)
        attendances = student.attendances.all().order_by('-date')

        return render(request, 'app/student_attendance.html', {
            'student': student,
            'attendances': attendances
        })
    
    return redirect('student_list')


@login_required
def report(request):
    if not is_teacher(request.user):
        messages.error(request, "You are not allowed.")
        return redirect('student_attendance', student_id=request.user.id)

    attendances = Attendance.objects.select_related('student', 'student__classroom').order_by('-date', 'student__roll_number')
    
    return render(request, 'app/report.html', {'attendances': attendances})


@login_required
def classroom_list(request):
    """Lists all classrooms for teachers to select one for marking attendance."""
    if not is_teacher(request.user):
        messages.error(request, "You are not allowed.")
        return redirect('student_attendance', student_id=request.user.id)
    
    classrooms = ClassRoom.objects.all().order_by('name')
    
    return render(request, 'app/classroom_list.html', {'classrooms': classrooms})
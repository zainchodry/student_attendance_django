from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('add-student/', views.add_student, name='add_student'),
    path('update-student/<int:student_id>/', views.update_student, name='update_student'),
    path('delete-student/<int:student_id>/', views.delete_student, name='delete_student'),
    path('mark/<int:classroom_id>/', views.mark_attendance, name='mark_attendance'),
    path('student-attendance/<int:student_id>/', views.student_attendance, name='student_attendance'),
    path('report/', views.report, name='report'),
    path('signup/', views.signup, name='signup'),
    path('accounts/login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='userlogout'),
    path('classrooms/', views.classroom_list, name='classroom_list'),
]

"""
URL Configuration for Attendance App
Includes both traditional views and REST API endpoints
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .api_views import (
    StudentViewSet, FacultyViewSet, CourseViewSet, AttendanceViewSet,
    register_student_face, recognize_and_mark_attendance, system_stats
)

# REST API Router
router = DefaultRouter()
router.register(r'students', StudentViewSet, basename='student')
router.register(r'faculty', FacultyViewSet, basename='faculty')
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'attendance', AttendanceViewSet, basename='attendance')

urlpatterns = [
    # Authentication
    path('', views.loginPage, name='login'),
    path('login/', views.loginPage, name='login'),
    path('logout/', views.logoutUser, name='logout'),
    
    # Admin Dashboard
    path('admin-home/', views.home, name='home'),
    path('admin/add-student/', views.admin_add_student, name='admin_add_student'),
    path('admin/add-faculty/', views.admin_add_faculty, name='admin_add_faculty'),
    path('update-student-redirect/', views.updateStudentRedirect, name='update_student_redirect'),
    path('update-student/', views.updateStudent, name='update_student'),
    
    # Student Views
    path('student-home/', views.student_home, name='student_home'),
    path('student-dashboard/', views.studentDashboard, name='student_dashboard'),
    path('student/attendance-history/<str:reg_id>/', views.student_attendance_history, name='student_attendance_history'),
    path('add-student/', views.add_student, name='add_student'),
    path('view-students/', views.view_students, name='view_students'),
    
    # Faculty Views
    path('faculty-home/', views.faculty_home, name='faculty_home'),
    path('faculty-dashboard/', views.facultyDashboard, name='faculty_dashboard'),
    path('faculty-profile/', views.facultyProfile, name='faculty_profile'),
    path('add-faculty/', views.add_faculty, name='add_faculty'),
    path('view-faculty/', views.view_faculty, name='view_faculty'),
    
    # Attendance Views
    path('mark-attendance/', views.mark_attendance, name='mark_attendance'),
    path('attendance-history/', views.attendance_history, name='attendance_history'),
    path('view-attendance/', views.view_attendance, name='view_attendance'),
    path('search-attendance/', views.searchAttendence, name='search_attendance'),
    path('face-recognition/', views.face_recognition_attendance, name='face_recognition_attendance'),
    
    # ============= REST API ENDPOINTS =============
    
    # API Router
    path('api/', include(router.urls)),
    
    # Face Recognition APIs
    path('api/face/register/', register_student_face, name='api_register_face'),
    path('api/face/recognize/', recognize_and_mark_attendance, name='api_recognize_face'),
    
    # System Stats API
    path('api/system/stats/', system_stats, name='api_system_stats'),
    
    # Additional Custom Endpoints
    path('api/students/<int:pk>/attendance-history/', StudentViewSet.as_view({'get': 'attendance_history'}), name='api_student_attendance_history'),
    path('api/students/<int:pk>/course-wise/', StudentViewSet.as_view({'get': 'course_wise_attendance'}), name='api_student_course_wise'),
    path('api/students/<int:pk>/dashboard/', StudentViewSet.as_view({'get': 'dashboard'}), name='api_student_dashboard'),
]

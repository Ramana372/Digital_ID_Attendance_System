from django.contrib import admin
from .models import Faculty, Student, Course, Attendance


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['registration_id', 'first_name', 'last_name', 'branch', 'year', 'section', 'digital_id', 'has_face']
    list_filter = ['branch', 'year', 'section']
    search_fields = ['registration_id', 'first_name', 'last_name', 'email', 'digital_id']
    readonly_fields = ['digital_id']
    
    def has_face(self, obj):
        return obj.face_embedding is not None
    has_face.boolean = True
    has_face.short_description = 'Face Registered'


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ['uid', 'first_name', 'last_name', 'email', 'phone']
    search_fields = ['uid', 'first_name', 'last_name', 'email']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['course_id', 'course_name', 'faculty', 'branch', 'year', 'section']
    list_filter = ['branch', 'year', 'section']
    search_fields = ['course_id', 'course_name']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'date', 'time', 'status', 'marked_by', 'has_blockchain_txn']
    list_filter = ['status', 'marked_by', 'date', 'course']
    search_fields = ['student__registration_id', 'student__first_name', 'student__last_name', 'course__course_name']
    date_hierarchy = 'date'
    
    def has_blockchain_txn(self, obj):
        return obj.blockchain_txn is not None and obj.blockchain_txn != ''
    has_blockchain_txn.boolean = True
    has_blockchain_txn.short_description = 'On Blockchain'
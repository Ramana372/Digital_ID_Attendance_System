from rest_framework import serializers
from .models import Student, Faculty, Course, Attendance
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class StudentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    attendance_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = [
            'id', 'user', 'registration_id', 'first_name', 'last_name', 
            'email', 'branch', 'year', 'section', 'profile_pic', 
            'digital_id', 'wallet_address', 'attendance_percentage'
        ]
        read_only_fields = ['digital_id']
    
    def get_attendance_percentage(self, obj):
        """Calculate overall attendance percentage"""
        total = Attendance.objects.filter(student=obj).count()
        if total == 0:
            return 0
        present = Attendance.objects.filter(student=obj, status='Present').count()
        return round((present / total) * 100, 2)


class StudentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating students without user initially"""
    class Meta:
        model = Student
        fields = [
            'registration_id', 'first_name', 'last_name', 
            'email', 'branch', 'year', 'section', 'wallet_address'
        ]


class FacultySerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Faculty
        fields = [
            'id', 'user', 'uid', 'first_name', 'last_name', 
            'email', 'phone', 'profile_pic', 'profile_info'
        ]


class CourseSerializer(serializers.ModelSerializer):
    faculty_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id', 'course_id', 'course_name', 'faculty', 'faculty_name',
            'branch', 'year', 'section'
        ]
    
    def get_faculty_name(self, obj):
        if obj.faculty:
            return f"{obj.faculty.first_name} {obj.faculty.last_name}"
        return None


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    course_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'student', 'student_name', 'course', 'course_name',
            'faculty', 'date', 'time', 'status', 'blockchain_txn', 'marked_by'
        ]
        read_only_fields = ['blockchain_txn']
    
    def get_student_name(self, obj):
        return f"{obj.student.first_name} {obj.student.last_name}"
    
    def get_course_name(self, obj):
        return obj.course.course_name


class AttendanceDetailSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    course = CourseSerializer(read_only=True)
    faculty_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'student', 'course', 'faculty', 'faculty_name',
            'date', 'time', 'status', 'blockchain_txn', 'marked_by'
        ]
    
    def get_faculty_name(self, obj):
        if obj.faculty:
            return f"{obj.faculty.first_name} {obj.faculty.last_name}"
        return None


class CourseAttendanceStatsSerializer(serializers.Serializer):
    """Serializer for course-wise attendance statistics"""
    course = CourseSerializer()
    total_classes = serializers.IntegerField()
    attended_classes = serializers.IntegerField()
    attendance_percentage = serializers.FloatField()
    status_breakdown = serializers.DictField()


class FaceRegistrationSerializer(serializers.Serializer):
    """Serializer for face registration"""
    registration_id = serializers.CharField()
    face_image = serializers.ImageField()


class FaceRecognitionSerializer(serializers.Serializer):
    """Serializer for face recognition request"""
    image = serializers.ImageField()
    course_id = serializers.CharField(required=False)
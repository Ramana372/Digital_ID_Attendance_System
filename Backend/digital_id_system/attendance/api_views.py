"""
REST API Views for Digital ID and Attendance System
Provides endpoints for Student, Faculty, and Admin dashboards
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, login
from django.db.models import Count, Q
from datetime import datetime, date
from django.shortcuts import get_object_or_404
import logging

from .models import Student, Faculty, Course, Attendance
from .serializers import (
    StudentSerializer, StudentCreateSerializer, FacultySerializer,
    CourseSerializer, AttendanceSerializer, AttendanceDetailSerializer,
    CourseAttendanceStatsSerializer, FaceRegistrationSerializer,
    FaceRecognitionSerializer
)
from .recognizer import FaceRecognitionSystem
from blockchain.blockchain_operations import get_blockchain_storage

logger = logging.getLogger(__name__)


# ============= STUDENT API VIEWS =============

class StudentViewSet(viewsets.ModelViewSet):
    """
    Student CRUD operations and dashboard APIs
    """
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter students based on user role"""
        user = self.request.user
        if user.is_superuser:
            return Student.objects.all()
        elif hasattr(user, 'faculty_profile'):
            # Faculty can see students in their courses
            faculty = user.faculty_profile
            courses = Course.objects.filter(faculty=faculty)
            return Student.objects.filter(
                branch__in=courses.values_list('branch', flat=True),
                year__in=courses.values_list('year', flat=True)
            ).distinct()
        elif hasattr(user, 'student_profile'):
            # Students can only see their own profile
            return Student.objects.filter(id=user.student_profile.id)
        return Student.objects.none()
    
    @action(detail=True, methods=['get'])
    def attendance_history(self, request, pk=None):
        """Get complete attendance history for a student"""
        student = self.get_object()
        attendances = Attendance.objects.filter(student=student).order_by('-date')
        
        # Apply filters
        course_id = request.query_params.get('course_id')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if course_id:
            attendances = attendances.filter(course__course_id=course_id)
        if start_date:
            attendances = attendances.filter(date__gte=start_date)
        if end_date:
            attendances = attendances.filter(date__lte=end_date)
        
        serializer = AttendanceDetailSerializer(attendances, many=True)
        
        # Calculate statistics
        total = attendances.count()
        present = attendances.filter(status='Present').count()
        absent = attendances.filter(status='Absent').count()
        percentage = round((present / total) * 100, 2) if total > 0 else 0
        
        return Response({
            'student': StudentSerializer(student).data,
            'attendance_records': serializer.data,
            'statistics': {
                'total_classes': total,
                'present': present,
                'absent': absent,
                'percentage': percentage
            }
        })
    
    @action(detail=True, methods=['get'])
    def course_wise_attendance(self, request, pk=None):
        """Get attendance statistics for each course"""
        student = self.get_object()
        courses = Course.objects.filter(
            branch=student.branch,
            year=student.year,
            section=student.section
        )
        
        course_stats = []
        for course in courses:
            attendances = Attendance.objects.filter(student=student, course=course)
            total = attendances.count()
            present = attendances.filter(status='Present').count()
            absent = attendances.filter(status='Absent').count()
            late = attendances.filter(status='Late').count()
            
            percentage = round((present / total) * 100, 2) if total > 0 else 0
            
            course_stats.append({
                'course': CourseSerializer(course).data,
                'total_classes': total,
                'attended_classes': present,
                'attendance_percentage': percentage,
                'status_breakdown': {
                    'present': present,
                    'absent': absent,
                    'late': late
                }
            })
        
        return Response({
            'student': StudentSerializer(student).data,
            'course_statistics': course_stats
        })
    
    @action(detail=True, methods=['get'])
    def dashboard(self, request, pk=None):
        """Complete student dashboard data"""
        student = self.get_object()
        
        # Overall attendance
        all_attendance = Attendance.objects.filter(student=student)
        total = all_attendance.count()
        present = all_attendance.filter(status='Present').count()
        overall_percentage = round((present / total) * 100, 2) if total > 0 else 0
        
        # Recent attendance
        recent_attendance = all_attendance.order_by('-date')[:10]
        
        # Course-wise stats
        courses = Course.objects.filter(
            branch=student.branch,
            year=student.year,
            section=student.section
        )
        
        course_stats = []
        for course in courses:
            attendances = Attendance.objects.filter(student=student, course=course)
            total_course = attendances.count()
            present_course = attendances.filter(status='Present').count()
            percentage_course = round((present_course / total_course) * 100, 2) if total_course > 0 else 0
            
            course_stats.append({
                'course': CourseSerializer(course).data,
                'total_classes': total_course,
                'attended': present_course,
                'percentage': percentage_course
            })
        
        return Response({
            'student': StudentSerializer(student).data,
            'overall_statistics': {
                'total_classes': total,
                'present': present,
                'absent': total - present,
                'percentage': overall_percentage
            },
            'recent_attendance': AttendanceDetailSerializer(recent_attendance, many=True).data,
            'course_statistics': course_stats
        })


# ============= FACULTY API VIEWS =============

class FacultyViewSet(viewsets.ModelViewSet):
    """
    Faculty CRUD operations and dashboard APIs
    """
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        """Get all courses taught by this faculty"""
        faculty = self.get_object()
        courses = Course.objects.filter(faculty=faculty)
        serializer = CourseSerializer(courses, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_attendance_manual(self, request, pk=None):
        """
        Manually mark attendance for a student
        Used when face recognition is optional
        """
        faculty = self.get_object()
        
        student_id = request.data.get('student_id')
        course_id = request.data.get('course_id')
        status_val = request.data.get('status', 'Present')
        
        try:
            student = Student.objects.get(registration_id=student_id)
            course = Course.objects.get(course_id=course_id)
            
            # Check if attendance already marked today
            today = date.today()
            attendance, created = Attendance.objects.get_or_create(
                student=student,
                course=course,
                date=today,
                defaults={
                    'faculty': faculty,
                    'time': datetime.now().time(),
                    'status': status_val,
                    'marked_by': 'Manual'
                }
            )
            
            if not created:
                return Response({
                    'success': False,
                    'message': 'Attendance already marked for today'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # ===== BLOCKCHAIN INTEGRATION =====
            # Store attendance on blockchain if marked as Present
            blockchain_result = None
            if status_val == 'Present':
                try:
                    blockchain_storage = get_blockchain_storage()
                    blockchain_result = blockchain_storage.store_attendance_async_safe(
                        student_reg_id=student.registration_id,
                        course_id=course.course_id,
                        date_str=str(today),
                        time_str=str(datetime.now().time())
                    )
                    
                    # Save transaction hash if successful
                    if blockchain_result['success']:
                        attendance.blockchain_txn = blockchain_result['transaction_hash']
                        attendance.save()
                        logger.info(
                            f"Attendance stored on blockchain for {student.registration_id}. "
                            f"TxHash: {blockchain_result['transaction_hash']}"
                        )
                    else:
                        logger.warning(
                            f"Blockchain storage failed for {student.registration_id}: "
                            f"{blockchain_result['error']}"
                        )
                
                except Exception as e:
                    logger.error(f"Error storing attendance on blockchain: {e}", exc_info=True)
                    # Continue without blockchain - database record is saved
            
            # Prepare response
            response_data = {
                'success': True,
                'message': 'Attendance marked successfully',
                'attendance': AttendanceSerializer(attendance).data
            }
            
            # Add blockchain info if available
            if blockchain_result:
                response_data['blockchain'] = blockchain_result
            
            return Response(response_data)
        
        except Student.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Student not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Course.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Course not found'
            }, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def view_student_attendance(self, request, pk=None):
        """View attendance of a specific student by registration number"""
        faculty = self.get_object()
        reg_no = request.query_params.get('registration_id')
        
        if not reg_no:
            return Response({
                'success': False,
                'message': 'registration_id parameter required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            student = Student.objects.get(registration_id=reg_no)
            attendances = Attendance.objects.filter(
                student=student,
                faculty=faculty
            ).order_by('-date')
            
            serializer = AttendanceDetailSerializer(attendances, many=True)
            
            total = attendances.count()
            present = attendances.filter(status='Present').count()
            percentage = round((present / total) * 100, 2) if total > 0 else 0
            
            return Response({
                'student': StudentSerializer(student).data,
                'attendance_records': serializer.data,
                'statistics': {
                    'total': total,
                    'present': present,
                    'absent': total - present,
                    'percentage': percentage
                }
            })
        
        except Student.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Student not found'
            }, status=status.HTTP_404_NOT_FOUND)


# ============= COURSE API VIEWS =============

class CourseViewSet(viewsets.ModelViewSet):
    """
    Course CRUD operations
    """
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        """Get all students enrolled in this course"""
        course = self.get_object()
        students = Student.objects.filter(
            branch=course.branch,
            year=course.year,
            section=course.section
        )
        serializer = StudentSerializer(students, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def attendance_report(self, request, pk=None):
        """Get attendance report for this course"""
        course = self.get_object()
        attendances = Attendance.objects.filter(course=course).order_by('-date')
        
        # Apply date filters
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if start_date:
            attendances = attendances.filter(date__gte=start_date)
        if end_date:
            attendances = attendances.filter(date__lte=end_date)
        
        serializer = AttendanceDetailSerializer(attendances, many=True)
        
        # Calculate statistics
        total = attendances.count()
        present = attendances.filter(status='Present').count()
        absent = attendances.filter(status='Absent').count()
        
        return Response({
            'course': CourseSerializer(course).data,
            'attendance_records': serializer.data,
            'statistics': {
                'total_records': total,
                'total_present': present,
                'total_absent': absent,
                'attendance_rate': round((present / total) * 100, 2) if total > 0 else 0
            }
        })


# ============= ATTENDANCE API VIEWS =============

class AttendanceViewSet(viewsets.ModelViewSet):
    """
    Attendance CRUD operations and marking
    """
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter attendance based on user role"""
        user = self.request.user
        if user.is_superuser:
            return Attendance.objects.all()
        elif hasattr(user, 'faculty_profile'):
            return Attendance.objects.filter(faculty=user.faculty_profile)
        elif hasattr(user, 'student_profile'):
            return Attendance.objects.filter(student=user.student_profile)
        return Attendance.objects.none()


# ============= FACE RECOGNITION API VIEWS =============

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def register_student_face(request):
    """
    Register a student's face for AI recognition
    Requires: registration_id and face_image
    """
    try:
        serializer = FaceRegistrationSerializer(data=request.data)
        
        if not serializer.is_valid():
            logger.warning(f"Invalid registration data: {serializer.errors}")
            return Response({
                'success': False,
                'message': 'Invalid data',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        registration_id = serializer.validated_data['registration_id']
        face_image = serializer.validated_data['face_image']
        
        try:
            student = Student.objects.get(registration_id=registration_id)
        except Student.DoesNotExist:
            logger.warning(f"Student not found: {registration_id}")
            return Response({
                'success': False,
                'message': 'Student not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Use face recognition system
        try:
            face_system = FaceRecognitionSystem()
            result = face_system.register_student_face(student, face_image)
            
            if result['success']:
                logger.info(f"Face registered successfully for student {registration_id}")
                return Response({
                    'success': True,
                    'message': result['message'],
                    'student': StudentSerializer(student).data
                })
            else:
                logger.warning(f"Face registration failed for {registration_id}: {result['message']}")
                return Response({
                    'success': False,
                    'message': result['message']
                }, status=status.HTTP_400_BAD_REQUEST)
        
        except Exception as e:
            logger.error(f"Face recognition system error: {e}", exc_info=True)
            return Response({
                'success': False,
                'message': 'Face recognition system error. Please try again.',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    except Exception as e:
        logger.error(f"Unexpected error in register_student_face: {e}", exc_info=True)
        return Response({
            'success': False,
            'message': 'An unexpected error occurred',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def recognize_and_mark_attendance(request):
    """
    Recognize student from face and mark attendance
    Requires: image, course_id (optional)
    """
    try:
        serializer = FaceRecognitionSerializer(data=request.data)
        
        if not serializer.is_valid():
            logger.warning(f"Invalid recognition data: {serializer.errors}")
            return Response({
                'success': False,
                'message': 'Invalid data',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        image = serializer.validated_data['image']
        course_id = serializer.validated_data.get('course_id')
        
        # Read image data
        image_data = image.read()
        
        # Use face recognition system
        try:
            face_system = FaceRecognitionSystem()
            result = face_system.recognize_student(image_data)
            
            if not result['matched']:
                logger.info(f"Face not recognized: {result.get('error', 'Unknown reason')}")
                return Response({
                    'success': False,
                    'message': result.get('error', 'Face not recognized'),
                    'details': result
                }, status=status.HTTP_404_NOT_FOUND)
            
            student = result['student']
            logger.info(f"Student recognized: {student.registration_id}")
            
            # Mark attendance if course_id provided
            if course_id:
                try:
                    course = Course.objects.get(course_id=course_id)
                    
                    # Check if already marked today
                    today = date.today()
                    attendance, created = Attendance.objects.get_or_create(
                        student=student,
                        course=course,
                        date=today,
                        defaults={
                            'faculty': course.faculty,
                            'time': datetime.now().time(),
                            'status': 'Present',
                            'marked_by': 'AI'
                        }
                    )
                    
                    if not created:
                        logger.info(f"Attendance already marked for {student.registration_id} on {today}")
                        return Response({
                            'success': False,
                            'message': 'Attendance already marked for today',
                            'student': StudentSerializer(student).data,
                            'attendance': AttendanceSerializer(attendance).data
                        })
                    
                    logger.info(f"Attendance marked for {student.registration_id}")
                    
                    # ===== BLOCKCHAIN INTEGRATION =====
                    # Store attendance on blockchain
                    blockchain_result = None
                    try:
                        blockchain_storage = get_blockchain_storage()
                        blockchain_result = blockchain_storage.store_attendance_async_safe(
                            student_reg_id=student.registration_id,
                            course_id=course.course_id,
                            date_str=str(today),
                            time_str=str(datetime.now().time())
                        )
                        
                        # Save transaction hash if successful
                        if blockchain_result['success']:
                            attendance.blockchain_txn = blockchain_result['transaction_hash']
                            attendance.save()
                            logger.info(
                                f"Attendance stored on blockchain for {student.registration_id}. "
                                f"TxHash: {blockchain_result['transaction_hash']}"
                            )
                        else:
                            logger.warning(
                                f"Blockchain storage failed for {student.registration_id}: "
                                f"{blockchain_result['error']}"
                            )
                    
                    except Exception as e:
                        logger.error(f"Error storing attendance on blockchain: {e}", exc_info=True)
                        # Continue without blockchain - database record is saved
                    
                    # Prepare response
                    response_data = {
                        'success': True,
                        'message': 'Student recognized and attendance marked',
                        'student': StudentSerializer(student).data,
                        'attendance': AttendanceSerializer(attendance).data,
                        'confidence': result['confidence']
                    }
                    
                    # Add blockchain info if available
                    if blockchain_result:
                        response_data['blockchain'] = blockchain_result
                    
                    return Response(response_data)
                
                except Course.DoesNotExist:
                    logger.warning(f"Course not found: {course_id}")
                    return Response({
                        'success': False,
                        'message': 'Course not found'
                    }, status=status.HTTP_404_NOT_FOUND)
            
            # Just return recognition result without marking attendance
            return Response({
                'success': True,
                'message': 'Student recognized',
                'student': StudentSerializer(student).data,
                'confidence': result['confidence']
            })
        
        except Exception as e:
            logger.error(f"Face recognition system error: {e}", exc_info=True)
            return Response({
                'success': False,
                'message': 'Face recognition system error. Please try again.',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    except Exception as e:
        logger.error(f"Unexpected error in recognize_and_mark_attendance: {e}", exc_info=True)
        return Response({
            'success': False,
            'message': 'An unexpected error occurred',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def system_stats(request):
    """
    Get system-wide statistics (Admin only)
    """
    if not request.user.is_superuser:
        return Response({
            'success': False,
            'message': 'Admin access required'
        }, status=status.HTTP_403_FORBIDDEN)
    
    total_students = Student.objects.count()
    total_faculty = Faculty.objects.count()
    total_courses = Course.objects.count()
    total_attendance_records = Attendance.objects.count()
    
    # Today's attendance
    today = date.today()
    today_attendance = Attendance.objects.filter(date=today)
    today_present = today_attendance.filter(status='Present').count()
    today_total = today_attendance.count()
    
    # Students with face registered
    students_with_face = Student.objects.exclude(face_embedding__isnull=True).count()
    
    return Response({
        'total_students': total_students,
        'total_faculty': total_faculty,
        'total_courses': total_courses,
        'total_attendance_records': total_attendance_records,
        'students_with_face_registered': students_with_face,
        'today_statistics': {
            'total_marked': today_total,
            'present': today_present,
            'absent': today_total - today_present,
            'attendance_rate': round((today_present / today_total) * 100, 2) if today_total > 0 else 0
        }
    })

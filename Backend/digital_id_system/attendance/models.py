from django.db import models
from django.contrib.auth.models import User
import uuid


def user_directory_path(instance, filename):
    name, ext = filename.rsplit(".", 1)
    if hasattr(instance, 'user') and instance.user:
        name = instance.user.get_full_name() or instance.user.username
    else:
        name = (instance.firstname or '') + (instance.lastname or '')
    return f'Faculty_Images/{name}.{ext}'


class Faculty(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="faculty_profile")
    uid = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=200, null=True, blank=True)
    profile_pic = models.ImageField(upload_to=user_directory_path, null=True, blank=True)
    profile_info = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.uid})"


def student_directory_path(instance, filename):
    name, ext = filename.rsplit(".", 1)
    if hasattr(instance, 'user') and instance.user:
        name = instance.user.username
    else:
        name = instance.registration_id or 'unknown'
    return f'Student_Images/{instance.branch}/{instance.year}/{name}.{ext}'


def student_face_path(instance, filename):
    return f'Face_Data/{instance.registration_id}/{filename}'


class Student(models.Model):
    BRANCH = (('CSE','CSE'),('IT','IT'),('ECE','ECE'),('CHEM','CHEM'),('MECH','MECH'),('EEE','EEE'))
    YEAR = (('1','1'),('2','2'),('3','3'),('4','4'))

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile", null=True, blank=True)
    registration_id = models.CharField(max_length=200, unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField()
    branch = models.CharField(max_length=100, null=True, choices=BRANCH)
    year = models.CharField(max_length=100, null=True, choices=YEAR)
    section = models.CharField(max_length=10, null=True, blank=True)
    profile_pic = models.ImageField(upload_to=student_directory_path, null=True, blank=True)
    
    # Digital ID fields
    digital_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    face_embedding = models.BinaryField(null=True, blank=True)  # Store face encoding as BLOB
    face_image = models.ImageField(upload_to=student_face_path, null=True, blank=True)
    wallet_address = models.CharField(max_length=200, null=True, blank=True)  # For future blockchain use

    def save(self, *args, **kwargs):
        if not self.digital_id:
            # Generate unique digital ID based on registration number
            self.digital_id = f"DID-{self.registration_id}-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.registration_id})"


class Course(models.Model):
    course_id = models.CharField(max_length=50, unique=True)
    course_name = models.CharField(max_length=200)
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name="courses")
    branch = models.CharField(max_length=100, null=True, blank=True)
    year = models.CharField(max_length=10, null=True, blank=True)
    section = models.CharField(max_length=10, null=True, blank=True)
    
    def __str__(self):
        return f"{self.course_id} - {self.course_name}"


class Attendance(models.Model):
    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    )
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attendances")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="attendances")
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, null=True, blank=True)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Absent')
    
    # Future blockchain integration
    blockchain_txn = models.CharField(max_length=200, null=True, blank=True)
    
    # Additional fields for tracking
    marked_by = models.CharField(max_length=50, default='AI')  # 'AI', 'Manual', etc.
    
    class Meta:
        unique_together = ['student', 'course', 'date']
        ordering = ['-date', '-time']
    
    def __str__(self):
        return f"{self.student.registration_id} - {self.course.course_id} - {self.date}"
@echo off
REM Setup and run Digital ID System with Blockchain Verification
REM This batch script handles paths with spaces correctly

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ==============================================================
echo DIGITAL ID SYSTEM - SETUP BLOCKCHAIN AND RUN
echo ==============================================================
echo.

REM Step 1: Activate venv and install dependencies
echo Step 1: Checking and installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt >nul 2>&1

REM Step 2: Apply migrations
echo Step 2: Applying database migrations...
python manage.py migrate --noinput >nul 2>&1
if errorlevel 1 (
    echo Migration failed. Trying again...
    python manage.py migrate
)

REM Step 3: Create superuser
echo Step 3: Ensuring superuser exists...
python manage.py shell -c "from django.contrib.auth.models import User; User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123')" >nul 2>&1

REM Step 4: Collect static files
echo Step 4: Collecting static files...
python manage.py collectstatic --noinput >nul 2>&1

REM Step 5: Create test data and check blockchain
echo Step 5: Creating test data...
python manage.py shell << EOF
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'digital_id_system.settings')
django.setup()

from datetime import date, time
from attendance.models import Student, Faculty, Course, Attendance
from django.contrib.auth.models import User

print("\n" + "="*60)
print("TEST DATA & BLOCKCHAIN CHECK")
print("="*60)

# Get or create test data
student = Student.objects.filter(registration_id='21CS001').first()
faculty = Faculty.objects.filter(uid='FAC001').first()
course = Course.objects.filter(course_id='CS301').first()

if not student or not faculty or not course:
    print("\nCreating sample data...")
    
    # Create user
    user, created = User.objects.get_or_create(username='testuser', defaults={'email': 'test@example.com'})
    if created:
        user.set_password('password123')
        user.save()
    
    # Create faculty
    faculty, created = Faculty.objects.get_or_create(
        uid='FAC001',
        defaults={
            'user': user,
            'first_name': 'John',
            'last_name': 'Smith',
            'email': 'john@example.com'
        }
    )
    print(f"Faculty: {faculty.uid} - {faculty.first_name} {faculty.last_name}")
    
    # Create student
    student, created = Student.objects.get_or_create(
        registration_id='21CS001',
        defaults={
            'first_name': 'Alice',
            'last_name': 'Johnson',
            'email': 'alice@example.com',
            'branch': 'CSE',
            'year': '3',
            'section': 'A'
        }
    )
    print(f"Student: {student.registration_id} - {student.first_name} {student.last_name}")
    print(f"Digital ID: {student.digital_id}")
    
    # Create course
    course, created = Course.objects.get_or_create(
        course_id='CS301',
        defaults={
            'course_name': 'Database Management Systems',
            'faculty': faculty,
            'branch': 'CSE',
            'year': '3',
            'section': 'A'
        }
    )
    print(f"Course: {course.course_id} - {course.course_name}")

# Create attendance record
attendance, created = Attendance.objects.get_or_create(
    student=student,
    course=course,
    date=date.today(),
    defaults={
        'faculty': faculty,
        'time': time(9, 0),
        'status': 'Present',
        'marked_by': 'AI'
    }
)

print("\n" + "="*60)
print("ATTENDANCE RECORD STATUS")
print("="*60)
print(f"Attendance ID: {attendance.id}")
print(f"Student: {attendance.student.registration_id}")
print(f"Course: {attendance.course.course_id}")
print(f"Date: {attendance.date}")
print(f"Time: {attendance.time}")
print(f"Status: {attendance.status}")
print(f"Marked By: {attendance.marked_by}")
print(f"Blockchain TXN Hash: {attendance.blockchain_txn if attendance.blockchain_txn else 'NOT YET SET (placeholder feature)'}")

print("\n" + "="*60)
print("BLOCKCHAIN CONNECTION CHECK")
print("="*60)

try:
    from blockchain.web3_connection import get_connection_manager
    manager = get_connection_manager()
    status = manager.verify_connection()
    
    print(f"Web3 Connected: {status.get('is_connected', False)}")
    print(f"Contract Initialized: {status.get('contract_initialized', False)}")
    
    if status.get('is_connected'):
        print(f"Network ID: {status.get('network_id', 'N/A')}")
        print(f"Ganache URL: {status.get('ganache_url', 'N/A')}")
        print(f"Latest Block: {status.get('latest_block', 'N/A')}")
        print("\nBLOCKCHAIN CONNECTION: SUCCESS")
    else:
        print("\nBLOCKCHAIN CONNECTION: FAILED - Ganache not running")
        print("\nTo enable blockchain:")
        print("1. Install Ganache: npm install -g ganache-cli")
        print("2. Run: ganache-cli -p 7545")
        print("3. Keep Ganache running while using the app")
        
except Exception as e:
    print(f"ERROR: {e}")
    print("Blockchain integration not available")

print("\n" + "="*60)
print("DATABASE STATUS")
print("="*60)
from attendance.models import Student, Faculty, Course, Attendance
print(f"Total Students: {Student.objects.count()}")
print(f"Total Faculty: {Faculty.objects.count()}")
print(f"Total Courses: {Course.objects.count()}")
print(f"Total Attendance Records: {Attendance.objects.count()}")
print(f"Attendance with Blockchain Hash: {Attendance.objects.exclude(blockchain_txn__isnull=True).exclude(blockchain_txn='').count()}")

EOF

echo.
echo ==============================================================
echo SETUP COMPLETE
echo ==============================================================
echo.
echo Starting Django Server...
echo Access Admin Panel at: http://127.0.0.1:8000/admin/
echo Username: admin
echo Password: admin123
echo.
echo Press Ctrl+C to stop the server
echo ==============================================================
echo.

REM Step 6: Start Django server
python manage.py runserver

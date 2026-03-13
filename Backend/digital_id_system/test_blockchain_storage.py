#!/usr/bin/env python
"""
Simple blockchain verification test for Digital ID System
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'digital_id_system.settings')

# Set up path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

django.setup()

from datetime import date, time
from attendance.models import Student, Faculty, Course, Attendance
from django.contrib.auth.models import User
from blockchain.web3_connection import get_connection_manager

print("\n" + "="*70)
print(" "*15 + "BLOCKCHAIN DATA STORAGE VERIFICATION")
print("="*70)

# Step 1: Get or create test data
print("\n[STEP 1] Setting up test data...")

try:
    student = Student.objects.get(registration_id='21CS001')
    print(f"  Found Student: {student.registration_id}")
except:
    user = User.objects.first() or User.objects.create_superuser('admin', 'admin@test.com', 'admin')
    student = Student.objects.create(
        registration_id='21CS001',
        first_name='Alice',
        last_name='Johnson',
        email='alice@example.com',
        branch='CSE',
        year='3',
        section='A'
    )
    print(f"  Created Student: {student.registration_id}")

try:
    faculty = Faculty.objects.get(uid='FAC001')
    print(f"  Found Faculty: {faculty.uid}")
except:
    user = User.objects.filter(username='admin').first() or User.objects.create_superuser('admin', 'admin@test.com', 'admin')
    faculty = Faculty.objects.create(
        user=user,
        uid='FAC001',
        first_name='John',
        last_name='Smith',
        email='john@example.com'
    )
    print(f"  Created Faculty: {faculty.uid}")

try:
    course = Course.objects.get(course_id='CS301')
    print(f"  Found Course: {course.course_id}")
except:
    course = Course.objects.create(
        course_id='CS301',
        course_name='Database Management Systems',
        faculty=faculty,
        branch='CSE',
        year='3',
        section='A'
    )
    print(f"  Created Course: {course.course_id}")

# Step 2: Create or get attendance record
print("\n[STEP 2] Creating attendance record...")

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

print(f"  Attendance ID: {attendance.id}")
print(f"  Status: {'NEW' if created else 'EXISTING'}")

# Step 3: Display attendance data  
print("\n[STEP 3] Attendance Record Details:")
print("  " + "-"*60)
print(f"  Student ID: {attendance.student.registration_id}")
print(f"  Student Name: {attendance.student.first_name} {attendance.student.last_name}")
print(f"  Digital ID: {attendance.student.digital_id}")
print(f"  Course: {attendance.course.course_id} - {attendance.course.course_name}")
print(f"  Date: {attendance.date}")
print(f"  Time: {attendance.time}")
print(f"  Status: {attendance.status}")
print(f"  Marked By: {attendance.marked_by}")
print(f"  Blockchain TXN: {attendance.blockchain_txn if attendance.blockchain_txn else 'EMPTY (not yet stored)'}")
print("  " + "-"*60)

# Step 4: Check blockchain connection
print("\n[STEP 4] Checking Blockchain Connection...")

try:
    from blockchain.web3_connection import get_connection_manager
    
    manager = get_connection_manager()
    status = manager.verify_connection()
    
    print(f"  Web3 Connection: {'SUCCESS' if status['is_connected'] else 'FAILED'}")
    print(f"  Ganache URL: {status['ganache_url']}")
    print(f"  Contract Initialized: {status['contract_initialized']}")
    
    if status['is_connected']:
        print(f"  Network ID: {status.get('network_id', 'N/A')}")
        print(f"  Ganache Accounts: {status.get('ganache_accounts', 'N/A')}")
        print(f"  Latest Block: {status.get('latest_block', 'N/A')}")
        print("\n  STATUS: BLOCKCHAIN IS RUNNING AND READY !")
    else:
        print("\n  STATUS: Ganache is NOT running")
        
except Exception as e:
    print(f"  ERROR: {e}")
    print("\n  STATUS: Blockchain connection unavailable")

# Step 5: Summary
print("\n" + "="*70)
print(" "*20 + "BLOCKCHAIN DATA STORAGE STATUS")
print("="*70)

# Check all attendance records
all_attendance = Attendance.objects.all().count()
with_blockchain = Attendance.objects.exclude(blockchain_txn__isnull=True).exclude(blockchain_txn='').count()

print(f"\nTotal Attendance Records: {all_attendance}")
print(f"Records with Blockchain Hash: {with_blockchain}")
print(f"Records WITHOUT Blockchain Hash: {all_attendance - with_blockchain}")

if with_blockchain == 0:
    print("\nFINDINGS:")
    print("  - Data IS being stored in database (SQLite3)")
    print("  - Blockchain field is EMPTY (feature not yet fully implemented)")
    print("  - Blockchain connection is READY (if Ganache is running)")
    print("\nNEXT STEPS:")
    print("  1. Ganache must be running: ganache-cli -p 7545")
    print("  2. Start Django: python manage.py runserver")
    print("  3. Mark attendance via face recognition API")
    print("  4. Transaction hashes will be stored in blockchain_txn field")
else:
    print(f"\nBLOCKCHAIN DATA STORAGE: ACTIVE ({with_blockchain} records stored)")

print("\n" + "="*70 + "\n")

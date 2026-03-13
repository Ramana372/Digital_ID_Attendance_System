#!/usr/bin/env python
"""
Comprehensive Test Script for Blockchain Attendance Storage Integration
Tests the complete workflow of marking attendance and storing on blockchain
"""

import os
import sys
import django
from datetime import date, datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'digital_id_system.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from attendance.models import Student, Faculty, Course, Attendance
from attendance.serializers import AttendanceSerializer
from blockchain.blockchain_operations import get_blockchain_storage, BlockchainOperationError
from django.contrib.auth.models import User
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s %(asctime)s %(name)s %(message)s'
)
logger = logging.getLogger(__name__)


class BlockchainIntegrationTester:
    """Test blockchain integration with attendance system"""
    
    def __init__(self):
        self.blockchain_storage = get_blockchain_storage()
        self.test_results = []
    
    def print_header(self, title):
        """Print formatted section header"""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70)
    
    def print_test(self, name, passed, message=""):
        """Print test result"""
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  [{status}] {name}")
        if message:
            print(f"        {message}")
        self.test_results.append((name, passed))
    
    def get_or_create_test_data(self):
        """Get or create test data (student, faculty, course)"""
        self.print_header("STEP 1: Setting up test data")
        
        try:
            # Create or get faculty
            user_faculty, _ = User.objects.get_or_create(
                username='fac_test',
                defaults={'first_name': 'Test', 'last_name': 'Faculty'}
            )
            faculty, _ = Faculty.objects.get_or_create(
                uid='FAC_TEST_001',
                defaults={
                    'user': user_faculty,
                    'first_name': 'Test',
                    'last_name': 'Faculty',
                    'email': 'faculty@test.com'
                }
            )
            print(f"  Faculty: {faculty.uid} - {faculty.first_name} {faculty.last_name}")
            
            # Create or get student
            user_student, _ = User.objects.get_or_create(
                username='std_test_001',
                defaults={'first_name': 'Alice', 'last_name': 'Test'}
            )
            student, _ = Student.objects.get_or_create(
                registration_id='21CS_TEST_001',
                defaults={
                    'user': user_student,
                    'first_name': 'Alice',
                    'last_name': 'Test',
                    'email': 'alice@test.com',
                    'branch': 'CSE',
                    'year': '3',
                    'section': 'A'
                }
            )
            print(f"  Student: {student.registration_id} - {student.first_name} {student.last_name}")
            
            # Create or get course
            course, _ = Course.objects.get_or_create(
                course_id='TEST_CS301',
                defaults={
                    'course_name': 'Blockchain & Web3 - Test',
                    'faculty': faculty,
                    'branch': 'CSE',
                    'year': '3',
                    'section': 'A'
                }
            )
            print(f"  Course: {course.course_id} - {course.course_name}")
            
            return student, faculty, course
        
        except Exception as e:
            logger.error(f"Error creating test data: {e}", exc_info=True)
            self.print_test("Create test data", False, str(e))
            return None, None, None
    
    def test_blockchain_connection(self):
        """Test blockchain connection"""
        self.print_header("STEP 2: Verify Blockchain Connection")
        
        try:
            is_connected = self.blockchain_storage.verify_blockchain_connection()
            self.print_test("Blockchain connection", is_connected)
            
            if is_connected:
                manager = self.blockchain_storage.manager
                status = manager.verify_connection()
                print(f"  Network ID: {status.get('network_id')}")
                print(f"  Accounts: {status.get('ganache_accounts')}")
                print(f"  Latest Block: {status.get('latest_block')}")
        
        except Exception as e:
            logger.error(f"Error checking blockchain: {e}", exc_info=True)
            self.print_test("Blockchain connection", False, str(e))
    
    def test_hash_generation(self, student, course):
        """Test hash generation"""
        self.print_header("STEP 3: Test Hash Generation")
        
        try:
            today = date.today()
            time_now = datetime.now().time()
            
            hash_value = self.blockchain_storage.generate_attendance_hash(
                student.registration_id,
                course.course_id,
                str(today),
                str(time_now)
            )
            
            self.print_test("Hash generation", True)
            print(f"  Generated Hash: {hash_value}")
            print(f"  Length: {len(hash_value)} (SHA256 hex)")
            
            return hash_value
        
        except Exception as e:
            logger.error(f"Error generating hash: {e}", exc_info=True)
            self.print_test("Hash generation", False, str(e))
            return None
    
    def test_create_attendance(self, student, faculty, course):
        """Test creating attendance record"""
        self.print_header("STEP 4: Create Attendance Record")
        
        try:
            # Create attendance for different day to test
            test_date = date.today()
            
            # Delete any existing attendance for this date to test fresh
            Attendance.objects.filter(
                student=student,
                course=course,
                date=test_date
            ).delete()
            
            # Create new attendance
            attendance = Attendance.objects.create(
                student=student,
                course=course,
                faculty=faculty,
                date=test_date,
                time=datetime.now().time(),
                status='Present',
                marked_by='TEST'
            )
            
            self.print_test("Attendance creation", True)
            print(f"  Attendance ID: {attendance.id}")
            print(f"  Date: {attendance.date}")
            print(f"  Status: {attendance.status}")
            print(f"  Blockchain TXN (before): {attendance.blockchain_txn or 'EMPTY'}")
            
            return attendance
        
        except Exception as e:
            logger.error(f"Error creating attendance: {e}", exc_info=True)
            self.print_test("Attendance creation", False, str(e))
            return None
    
    def test_blockchain_storage(self, student, course, attendance):
        """Test storing attendance on blockchain"""
        self.print_header("STEP 5: Store Attendance on Blockchain")
        
        try:
            result = self.blockchain_storage.store_attendance_async_safe(
                student_reg_id=student.registration_id,
                course_id=course.course_id,
                date_str=str(attendance.date),
                time_str=str(attendance.time)
            )
            
            blockchain_success = result.get('success', False)
            self.print_test("Blockchain storage", blockchain_success)
            
            print(f"  Success: {blockchain_success}")
            print(f"  Message: {result.get('message')}")
            
            if blockchain_success:
                print(f"  Transaction Hash: {result.get('transaction_hash')}")
                print(f"  Block Number: {result.get('block_number')}")
                print(f"  Gas Used: {result.get('gas_used')}")
                
                # Update attendance with blockchain hash
                attendance.blockchain_txn = result['transaction_hash']
                attendance.save()
                print(f"  ✓ Blockchain TXN saved to database")
            else:
                print(f"  Error: {result.get('error')}")
            
            return result
        
        except Exception as e:
            logger.error(f"Error storing on blockchain: {e}", exc_info=True)
            self.print_test("Blockchain storage", False, str(e))
            return None
    
    def test_verify_storage(self, attendance):
        """Verify attendance was stored correctly"""
        self.print_header("STEP 6: Verify Attendance Storage")
        
        try:
            # Refresh from database
            attendance.refresh_from_db()
            
            has_txn = attendance.blockchain_txn is not None and len(attendance.blockchain_txn) > 0
            self.print_test("Database has blockchain hash", has_txn)
            
            print(f"  Attendance ID: {attendance.id}")
            print(f"  Student: {attendance.student.registration_id}")
            print(f"  Course: {attendance.course.course_id}")
            print(f"  Date: {attendance.date}")
            print(f"  Status: {attendance.status}")
            print(f"  Blockchain TXN (after): {attendance.blockchain_txn or 'NOT SET'}")
            
            return has_txn
        
        except Exception as e:
            logger.error(f"Error verifying storage: {e}", exc_info=True)
            self.print_test("Verify storage", False, str(e))
            return False
    
    def show_summary(self):
        """Show test summary"""
        self.print_header("TEST SUMMARY")
        
        total = len(self.test_results)
        passed = sum(1 for _, p in self.test_results if p)
        failed = total - passed
        
        print(f"\n  Total Tests: {total}")
        print(f"  Passed: {passed}")
        print(f"  Failed: {failed}")
        print(f"  Success Rate: {(passed/total)*100:.1f}%" if total > 0 else "  N/A")
        
        if failed > 0:
            print(f"\n  Failed Tests:")
            for name, passed in self.test_results:
                if not passed:
                    print(f"    - {name}")
        
        print("\n" + "=" * 70)
        if failed == 0:
            print("  ✓ ALL TESTS PASSED - Blockchain integration is working!")
        else:
            print(f"  ✗ {failed} test(s) failed - See details above")
        print("=" * 70 + "\n")
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("\n")
        print("╔" + "═" * 68 + "╗")
        print("║" + " " * 68 + "║")
        print("║" + "  BLOCKCHAIN ATTENDANCE STORAGE - INTEGRATION TEST".center(68) + "║")
        print("║" + " " * 68 + "║")
        print("╚" + "═" * 68 + "╝")
        
        # Run tests
        student, faculty, course = self.get_or_create_test_data()
        
        if student and faculty and course:
            self.test_blockchain_connection()
            hash_value = self.test_hash_generation(student, course)
            attendance = self.test_create_attendance(student, faculty, course)
            
            if attendance:
                result = self.test_blockchain_storage(student, course, attendance)
                self.test_verify_storage(attendance)
        
        self.show_summary()


def main():
    """Main entry point"""
    try:
        tester = BlockchainIntegrationTester()
        tester.run_all_tests()
    except Exception as e:
        logger.error(f"Fatal error in test: {e}", exc_info=True)
        print(f"\n✗ FATAL ERROR: {e}\n")
        sys.exit(1)


if __name__ == '__main__':
    main()

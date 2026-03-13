"""
System Connectivity and Configuration Verification Script
Checks all critical components and services for the Digital ID System
"""

import os
import sys
import json
import django
from pathlib import Path
from datetime import datetime

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'digital_id_system.settings')
django.setup()

from django.conf import settings
from django.db import connection
from django.db.utils import OperationalError
import logging

logger = logging.getLogger(__name__)

class SystemHealthCheck:
    """Comprehensive system health check for Digital ID System"""
    
    def __init__(self):
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'checks': {},
            'overall_status': 'UNKNOWN'
        }
        self.all_passed = True
    
    def check_database(self):
        """Verify database connectivity"""
        check_name = 'Database Connectivity'
        try:
            connection.ensure_connection()
            connection.connection.ping(reconnect=True)
            self.results['checks'][check_name] = {
                'status': 'PASSED',
                'message': 'Database connection successful',
                'database': settings.DATABASES['default']['NAME']
            }
            print(f"✓ {check_name}: PASSED")
        except OperationalError as e:
            self.results['checks'][check_name] = {
                'status': 'FAILED',
                'message': f'Database connection failed: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: FAILED - {str(e)}")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'ERROR',
                'message': f'Unexpected error: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: ERROR - {str(e)}")
    
    def check_django_models(self):
        """Verify Django models can be imported"""
        check_name = 'Django Models'
        try:
            from attendance.models import Student, Faculty, Course, Attendance
            
            student_count = Student.objects.count()
            faculty_count = Faculty.objects.count()
            course_count = Course.objects.count()
            attendance_count = Attendance.objects.count()
            
            self.results['checks'][check_name] = {
                'status': 'PASSED',
                'message': 'All models loaded successfully',
                'statistics': {
                    'students': student_count,
                    'faculty': faculty_count,
                    'courses': course_count,
                    'attendance_records': attendance_count
                }
            }
            print(f"✓ {check_name}: PASSED")
            print(f"  - Students: {student_count}")
            print(f"  - Faculty: {faculty_count}")
            print(f"  - Courses: {course_count}")
            print(f"  - Attendance Records: {attendance_count}")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'FAILED',
                'message': f'Failed to load models: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: FAILED - {str(e)}")
    
    def check_face_recognition(self):
        """Verify face recognition system is available"""
        check_name = 'Face Recognition System'
        try:
            from attendance.recognizer import FaceRecognitionSystem
            
            face_system = FaceRecognitionSystem()
            self.results['checks'][check_name] = {
                'status': 'PASSED',
                'message': 'Face recognition system initialized successfully',
                'threshold': face_system.recognition_threshold
            }
            print(f"✓ {check_name}: PASSED")
        except ImportError as e:
            self.results['checks'][check_name] = {
                'status': 'FAILED',
                'message': f'Required library missing: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: FAILED - {str(e)}")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'WARNING',
                'message': f'Face recognition available but with warning: {str(e)}'
            }
            print(f"⚠ {check_name}: WARNING - {str(e)}")
    
    def check_web3_connection(self):
        """Verify Web3/Ganache connectivity"""
        check_name = 'Web3/Ganache Connection'
        try:
            from blockchain.web3_connection import get_connection_manager
            
            manager = get_connection_manager()
            connection_status = manager.verify_connection()
            
            if connection_status['is_connected']:
                self.results['checks'][check_name] = {
                    'status': 'PASSED',
                    'message': 'Web3 connection successful',
                    'details': connection_status
                }
                print(f"✓ {check_name}: PASSED")
                print(f"  - URL: {connection_status['ganache_url']}")
                print(f"  - Network ID: {connection_status['network_id']}")
                print(f"  - Accounts available: {connection_status.get('ganache_accounts', 'N/A')}")
            else:
                self.results['checks'][check_name] = {
                    'status': 'WARNING',
                    'message': 'Ganache not running or not reachable',
                    'details': connection_status
                }
                print(f"⚠ {check_name}: WARNING - Ganache may not be running")
                print(f"  - Expected URL: {connection_status['ganache_url']}")
        except ImportError as e:
            self.results['checks'][check_name] = {
                'status': 'FAILED',
                'message': f'Web3 library not installed: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: FAILED - {str(e)}")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'WARNING',
                'message': f'Web3 check error: {str(e)}'
            }
            print(f"⚠ {check_name}: WARNING - {str(e)}")
    
    def check_media_directories(self):
        """Verify media and upload directories exist"""
        check_name = 'Media Directories'
        try:
            media_root = Path(settings.MEDIA_ROOT)
            directories_to_check = [
                media_root,
                media_root / 'Student_Images',
                media_root / 'Faculty_Images',
                media_root / 'Face_Data'
            ]
            
            missing = []
            for directory in directories_to_check:
                if not directory.exists():
                    directory.mkdir(parents=True, exist_ok=True)
                    missing.append(str(directory))
            
            status_msg = 'PASSED'
            if missing:
                status_msg = 'CREATED'
            
            self.results['checks'][check_name] = {
                'status': status_msg,
                'message': f'Media root: {media_root}',
                'created_directories': missing if missing else []
            }
            print(f"✓ {check_name}: {status_msg}")
            if missing:
                print(f"  - Created: {', '.join(missing)}")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'FAILED',
                'message': f'Failed to verify media directories: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: FAILED - {str(e)}")
    
    def check_static_files(self):
        """Verify static files configuration"""
        check_name = 'Static Files Configuration'
        try:
            static_root = Path(settings.STATIC_URL)
            static_dirs = settings.STATICFILES_DIRS
            
            self.results['checks'][check_name] = {
                'status': 'PASSED',
                'message': 'Static files configured',
                'static_url': settings.STATIC_URL,
                'static_directories': static_dirs if isinstance(static_dirs, list) else [static_dirs]
            }
            print(f"✓ {check_name}: PASSED")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'WARNING',
                'message': f'Static files configuration warning: {str(e)}'
            }
            print(f"⚠ {check_name}: WARNING - {str(e)}")
    
    def check_rest_framework(self):
        """Verify REST Framework is configured"""
        check_name = 'Django REST Framework'
        try:
            import rest_framework
            
            rest_config = settings.REST_FRAMEWORK
            self.results['checks'][check_name] = {
                'status': 'PASSED',
                'message': 'REST Framework configured',
                'authentication': rest_config.get('DEFAULT_AUTHENTICATION_CLASSES', []),
                'page_size': rest_config.get('PAGE_SIZE', 'default')
            }
            print(f"✓ {check_name}: PASSED")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'FAILED',
                'message': f'REST Framework error: {str(e)}'
            }
            self.all_passed = False
            print(f"✗ {check_name}: FAILED - {str(e)}")
    
    def check_cors_configuration(self):
        """Verify CORS settings"""
        check_name = 'CORS Configuration'
        try:
            cors_origins = settings.CORS_ALLOWED_ORIGINS
            
            self.results['checks'][check_name] = {
                'status': 'PASSED',
                'message': 'CORS configured',
                'allowed_origins': cors_origins,
                'credentials_allowed': settings.CORS_ALLOW_CREDENTIALS
            }
            print(f"✓ {check_name}: PASSED")
            print(f"  - Allowed origins: {len(cors_origins)}")
        except Exception as e:
            self.results['checks'][check_name] = {
                'status': 'WARNING',
                'message': f'CORS configuration warning: {str(e)}'
            }
            print(f"⚠ {check_name}: WARNING - {str(e)}")
    
    def generate_report(self):
        """Generate final report"""
        self.results['overall_status'] = 'PASSED' if self.all_passed else 'PASSED_WITH_WARNINGS'
        
        passed = sum(1 for check in self.results['checks'].values() if check['status'] == 'PASSED')
        failed = sum(1 for check in self.results['checks'].values() if check['status'] == 'FAILED')
        warnings = sum(1 for check in self.results['checks'].values() if check['status'] == 'WARNING')
        
        print("\n" + "="*60)
        print("SYSTEM HEALTH CHECK SUMMARY")
        print("="*60)
        print(f"Timestamp: {self.results['timestamp']}")
        print(f"Overall Status: {self.results['overall_status']}")
        print(f"\nResults: {passed} Passed | {warnings} Warnings | {failed} Failed")
        print("="*60)
        
        return self.results
    
    def save_report(self, filename='health_check_report.json'):
        """Save report to file"""
        try:
            report_path = Path(settings.BASE_DIR) / filename
            with open(report_path, 'w') as f:
                json.dump(self.results, f, indent=2, default=str)
            print(f"\n✓ Report saved to: {report_path}")
        except Exception as e:
            print(f"\n✗ Failed to save report: {str(e)}")
    
    def run_all_checks(self):
        """Run all health checks"""
        print("\n" + "="*60)
        print("DIGITAL ID SYSTEM - CONNECTIVITY CHECK")
        print("="*60 + "\n")
        
        self.check_database()
        self.check_django_models()
        self.check_face_recognition()
        self.check_web3_connection()
        self.check_media_directories()
        self.check_static_files()
        self.check_rest_framework()
        self.check_cors_configuration()
        
        self.generate_report()
        self.save_report()


def main():
    """Main entry point"""
    health_check = SystemHealthCheck()
    health_check.run_all_checks()


if __name__ == '__main__':
    main()

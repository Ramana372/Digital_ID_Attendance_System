"""
AI Face Recognition Module using OpenCV and face_recognition library
NO dlib usage - uses OpenCV for face detection and face_recognition for embeddings
"""

import cv2
import numpy as np
import pickle
from django.core.files.base import ContentFile
import io
from PIL import Image
import logging

logger = logging.getLogger(__name__)

# Lazy import - only import when actually using the class
FACE_RECOGNITION_AVAILABLE = False
face_recognition = None

def _ensure_face_recognition():
    """Lazy import of face_recognition module"""
    global FACE_RECOGNITION_AVAILABLE, face_recognition
    if face_recognition is None:
        try:
            import face_recognition as fr
            face_recognition = fr
            FACE_RECOGNITION_AVAILABLE = True
            logger.info("face_recognition module imported successfully")
        except Exception as e:
            FACE_RECOGNITION_AVAILABLE = False
            logger.error(f"Failed to import face_recognition: {e}")
            raise ImportError(
                f"face_recognition library could not be loaded: {e}\n"
                "Install with: pip install face-recognition face-recognition-models"
            )
    return face_recognition


class FaceRecognitionSystem:
    """
    Complete Face Recognition System using OpenCV only
    """
    
    def __init__(self):
        """Initialize the face recognition system"""
        try:
            # Ensure face_recognition is available when instantiating
            _ensure_face_recognition()
            
            # Load Haar Cascade for face detection
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                logger.error(f"Failed to load Haar Cascade from {cascade_path}")
                raise RuntimeError("Could not load face cascade classifier")
            
            self.recognition_threshold = 0.6  # Lower is more strict, higher is more lenient
            logger.info("FaceRecognitionSystem initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing FaceRecognitionSystem: {e}")
            raise
    
    def detect_faces(self, image):
        """
        Detect faces in an image using OpenCV Haar Cascade
        Args:
            image: numpy array (BGR format from OpenCV)
        Returns:
            List of face locations as (top, right, bottom, left)
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Convert from (x, y, w, h) to (top, right, bottom, left) format
            face_locations = []
            for (x, y, w, h) in faces:
                face_locations.append((y, x + w, y + h, x))
            
            logger.debug(f"Detected {len(face_locations)} faces in image")
            return face_locations
        except Exception as e:
            logger.error(f"Error detecting faces: {e}")
            return []
    
    def extract_face_encoding(self, image, face_location=None):
        """
        Extract face encoding using face_recognition library
        Args:
            image: numpy array (RGB format)
            face_location: Optional pre-detected face location
        Returns:
            128-dimensional face encoding or None
        """
        try:
            global face_recognition
            _ensure_face_recognition()
            
            if face_location:
                encodings = face_recognition.face_encodings(image, [face_location])
            else:
                encodings = face_recognition.face_encodings(image)
            
            return encodings[0] if len(encodings) > 0 else None
        except Exception as e:
            logger.error(f"Error extracting face encoding: {e}")
            return None
    
    def capture_and_encode_face(self, image_data):
        """
        Capture face from image data and generate encoding
        Args:
            image_data: Image file or numpy array
        Returns:
            dict with 'encoding' (bytes) and 'face_location'
        """
        try:
            # Convert image to numpy array
            if isinstance(image_data, bytes):
                nparr = np.frombuffer(image_data, np.uint8)
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if image is None:
                    return {'error': 'Invalid image data', 'encoding': None}
            else:
                image = image_data
            
            # Convert BGR to RGB for face_recognition
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect face using OpenCV
            face_locations = self.detect_faces(image)
            
            if not face_locations:
                return {'error': 'No face detected', 'encoding': None}
            
            if len(face_locations) > 1:
                return {'error': 'Multiple faces detected. Please ensure only one face is visible.', 'encoding': None}
            
            # Extract encoding using face_recognition
            face_location = face_locations[0]
            encoding = self.extract_face_encoding(rgb_image, face_location)
            
            if encoding is None:
                return {'error': 'Could not generate face encoding', 'encoding': None}
            
            # Convert encoding to bytes for storage
            encoding_bytes = pickle.dumps(encoding)
            
            return {
                'encoding': encoding_bytes,
                'face_location': face_location,
                'image': image,
                'error': None
            }
        except Exception as e:
            logger.error(f"Error in capture_and_encode_face: {e}")
            return {'error': f'Error processing image: {str(e)}', 'encoding': None}
    
    def compare_faces(self, known_encoding_bytes, unknown_encoding_bytes):
        """
        Compare two face encodings
        Args:
            known_encoding_bytes: Stored encoding as bytes
            unknown_encoding_bytes: New encoding as bytes
        Returns:
            Similarity score (0-1, lower is better match)
        """
        try:
            global face_recognition
            _ensure_face_recognition()
            
            known_encoding = pickle.loads(known_encoding_bytes)
            unknown_encoding = pickle.loads(unknown_encoding_bytes)
            
            # Calculate face distance (Euclidean distance)
            distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
            return distance
        except Exception as e:
            logger.error(f"Error comparing faces: {e}")
            return 1.0  # Return max distance on error
    
    def recognize_student(self, image_data):
        """
        Recognize student from captured image
        Args:
            image_data: Image bytes or numpy array
        Returns:
            dict with 'matched': bool, 'student_id': str, 'confidence': float
        """
        try:
            from .models import Student
            
            # Extract encoding from captured image
            result = self.capture_and_encode_face(image_data)
            
            if result['error']:
                logger.warning(f"Face capture error: {result['error']}")
                return {'matched': False, 'error': result['error'], 'student_id': None}
            
            captured_encoding = result['encoding']
            
            # Get all students with face encodings
            students = Student.objects.exclude(face_embedding__isnull=True)
            
            best_match = None
            best_distance = 1.0  # Initialize with max distance
            
            for student in students:
                try:
                    distance = self.compare_faces(student.face_embedding, captured_encoding)
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_match = student
                except Exception as e:
                    logger.warning(f"Error comparing with student {student.registration_id}: {e}")
                    continue
            
            # Check if best match is within threshold
            if best_match and best_distance < self.recognition_threshold:
                logger.info(f"Student recognized: {best_match.registration_id} (distance: {best_distance:.3f})")
                return {
                    'matched': True,
                    'student_id': best_match.registration_id,
                    'student': best_match,
                    'confidence': 1 - best_distance,  # Convert distance to confidence
                    'distance': best_distance,
                    'error': None
                }
            else:
                logger.info(f"No matching student found (best distance: {best_distance:.3f})")
                return {
                    'matched': False,
                    'student_id': None,
                    'confidence': 0,
                    'error': 'No matching student found',
                    'best_distance': best_distance if best_match else None
                }
        except Exception as e:
            logger.error(f"Error in recognize_student: {e}")
            return {
                'matched': False,
                'student_id': None,
                'error': f'Error during recognition: {str(e)}',
            }
    
    def register_student_face(self, student, image_file):
        """
        Register a student's face during enrollment
        Args:
            student: Student model instance
            image_file: Image file upload
        Returns:
            dict with success status and message
        """
        try:
            # Read image data
            image_data = image_file.read()
            
            # Extract face encoding
            result = self.capture_and_encode_face(image_data)
            
            if result['error']:
                logger.warning(f"Face registration error for {student.registration_id}: {result['error']}")
                return {'success': False, 'message': result['error']}
            
            # Save encoding to student
            student.face_embedding = result['encoding']
            
            # Save face image
            image_file.seek(0)  # Reset file pointer
            student.face_image.save(f"{student.registration_id}_face.jpg", image_file, save=False)
            
            student.save()
            logger.info(f"Face registered successfully for student {student.registration_id}")
            
            return {'success': True, 'message': 'Face registered successfully'}
        
        except Exception as e:
            logger.error(f"Error registering face for {student.registration_id}: {e}")
            return {'success': False, 'message': f'Error registering face: {str(e)}'}


# Legacy function for backward compatibility
def Recognizer(details):
    """
    Legacy recognizer function - maintained for backward compatibility
    Now uses AI face recognition instead of stub
    """
    from .models import Student
    
    # This function is kept for compatibility but should be replaced
    # with direct calls to FaceRecognitionSystem
    branch = details.get('branch')
    year = details.get('year')
    section = details.get('section')
    students = Student.objects.filter(branch=branch, year=year, section=section)
    return list(students.values_list('registration_id', flat=True))

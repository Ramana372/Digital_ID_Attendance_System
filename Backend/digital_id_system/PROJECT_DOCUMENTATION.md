# Digital ID & AI-Powered Attendance System

## 🎯 Project Overview

A comprehensive **Digital ID and Attendance Management System** using **AI Face Recognition** (OpenCV), **Django Backend**, **SQLite3 Database**, and **TailwindCSS Frontend**. The system supports **Student**, **Faculty**, and **Admin** dashboards with blockchain-ready architecture.

---

## 🔥 Key Features

### ✅ Digital ID System
- Unique Digital ID for each student based on:
  - Registration Number
  - Name
  - Face Embedding (OpenCV + face_recognition)
  - Blockchain wallet address (placeholder for future integration)

### ✅ AI Face Recognition (OpenCV Only)
- **NO dlib dependency** - uses OpenCV Haar Cascade for detection
- Uses `face_recognition` library for face embeddings
- Real-time face capture and recognition
- Threshold-based matching with confidence scores
- Automatic attendance marking

### ✅ Complete Dashboard System
1. **Student Dashboard**
   - View overall attendance percentage
   - Course-wise attendance breakdown
   - Attendance history
   - Digital ID display

2. **Faculty Dashboard**
   - Mark attendance using face recognition
   - Manual attendance marking option
   - View student attendance by registration number
   - Course management

3. **Admin Dashboard**
   - Add/manage students with face capture
   - Add/manage faculty
   - Add/manage courses
   - System-wide reports
   - Create Digital IDs

### ✅ Blockchain-Ready Architecture
- Placeholder functions in `future_blockchain` app
- Database fields ready for blockchain transaction hashes
- Wallet address storage for students
- Easy integration point for future blockchain module

---

## 📋 Technology Stack

### Backend
- **Python 3.12.5**
- **Django 5.1.2**
- **Django REST Framework 3.14.0**
- **SQLite3** (database)

### AI/ML
- **OpenCV 4.10.0.84** (face detection)
- **face_recognition 1.3.0** (face embeddings)
- **NumPy 1.26.4**

### Frontend
- **HTML5**
- **TailwindCSS** (via CDN)
- **JavaScript** (vanilla)
- **Chart.js** (for visualizations)
- **Font Awesome** (icons)

---

## 🗄️ Database Structure

### Tables

#### 1. **students**
```sql
- student_id (PK)
- registration_id (UNIQUE)
- first_name
- last_name
- email
- branch
- year
- section
- profile_pic (IMAGE)
- face_embedding (BLOB)
- face_image (IMAGE)
- digital_id (UNIQUE)
- wallet_address (NULL - for future blockchain)
```

#### 2. **faculty**
```sql
- faculty_id (PK)
- uid (UNIQUE)
- first_name
- last_name
- email
- phone
- profile_pic (IMAGE)
- profile_info (TEXT)
```

#### 3. **courses**
```sql
- course_id (UNIQUE)
- course_name
- faculty_id (FK)
- branch
- year
- section
```

#### 4. **attendance**
```sql
- attendance_id (PK)
- student_id (FK)
- course_id (FK)
- faculty_id (FK)
- date
- time
- status (Present/Absent/Late)
- blockchain_txn (NULL - for future)
- marked_by (AI/Manual)
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.12.5
- VS Code (recommended)
- Webcam (for face recognition)

### Step 1: Clone Repository
```bash
cd "Capstone/Backend/digital_id_system"
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Superuser (Admin)
```bash
python manage.py createsuperuser
```

### Step 6: Run Development Server
```bash
python manage.py runserver
```

Access the system at: `http://127.0.0.1:8000/`

---

## 📁 Project Structure

```
digital_id_system/
├── attendance/                    # Main app
│   ├── models.py                 # Student, Faculty, Course, Attendance models
│   ├── views.py                  # Traditional Django views
│   ├── api_views.py              # REST API views
│   ├── serializers.py            # DRF serializers
│   ├── recognizer.py             # AI Face Recognition System
│   ├── urls.py                   # URL routing
│   └── admin.py                  # Django admin config
│
├── future_blockchain/             # Blockchain placeholder module
│   └── blockchain_interface.py   # Placeholder functions
│
├── templates/                     # HTML templates
│   ├── base.html                 # Base template
│   ├── student_dashboard_new.html
│   ├── faculty_dashboard_new.html
│   ├── admin_home_new.html
│   └── ...
│
├── media/                         # Uploaded files
│   ├── Student_Images/
│   ├── Face_Data/
│   └── Faculty_Images/
│
├── static/                        # Static files
├── db.sqlite3                     # Database
├── manage.py
└── requirements.txt
```

---

## 🔐 User Roles & Access

### 1. **Admin**
- **Username**: Created via `createsuperuser`
- **Access**:
  - Full system control
  - Add/manage students, faculty, courses
  - View all attendance records
  - Register student faces
  - Create Digital IDs

### 2. **Faculty**
- **Username**: UID (set by admin)
- **Password**: UID (default)
- **Access**:
  - Mark attendance (AI or manual)
  - View student attendance
  - Manage profile
  - View assigned courses

### 3. **Student**
- **Username**: Registration Number
- **Password**: Registration Number (default)
- **Access**:
  - View personal attendance
  - View course-wise stats
  - View Digital ID
  - View overall percentage

---

## 🎯 Usage Workflows

### Workflow 1: Register New Student with Face
1. Admin logs in
2. Navigate to "Register New Student"
3. Fill student details
4. Click "Start Camera"
5. Click "Capture Face"
6. Submit form
7. System creates:
   - Student record
   - Face embedding (stored in DB)
   - Digital ID

### Workflow 2: Mark Attendance with Face Recognition
1. Faculty logs in
2. Navigate to "Mark Attendance"
3. Select class (Branch, Year, Section, Period)
4. Click "Use Face Recognition"
5. Student stands in front of camera
6. System:
   - Detects face
   - Matches with stored embeddings
   - Marks attendance automatically
   - Shows results

### Workflow 3: View Student Attendance
1. Student logs in
2. Dashboard shows:
   - Overall attendance percentage
   - Total classes/present/absent
   - Course-wise breakdown
   - Recent attendance history
   - Charts and visualizations

---

## 🔧 API Endpoints

### REST API Base URL: `/api/`

#### Student APIs
```
GET    /api/students/                    # List all students
POST   /api/students/                    # Create student
GET    /api/students/{id}/               # Get student details
GET    /api/students/{id}/dashboard/    # Student dashboard data
GET    /api/students/{id}/attendance-history/
GET    /api/students/{id}/course-wise/
```

#### Faculty APIs
```
GET    /api/faculty/                     # List faculty
POST   /api/faculty/{id}/mark-attendance-manual/
GET    /api/faculty/{id}/view-student-attendance/?registration_id=XXX
```

#### Course APIs
```
GET    /api/courses/                     # List courses
POST   /api/courses/                     # Create course
GET    /api/courses/{id}/students/      # Students in course
GET    /api/courses/{id}/attendance-report/
```

#### Attendance APIs
```
GET    /api/attendance/                  # List attendance records
POST   /api/attendance/                  # Create attendance
```

#### Face Recognition APIs
```
POST   /api/face/register/               # Register student face
       Body: { registration_id, face_image }

POST   /api/face/recognize/              # Recognize and mark attendance
       Body: { image, course_id }
```

#### System APIs
```
GET    /api/system/stats/                # System-wide statistics (admin only)
```

---

## 🧠 AI Face Recognition Details

### How It Works

1. **Face Detection**
   - Uses OpenCV Haar Cascade Classifier
   - Detects face location in image
   - Returns face coordinates

2. **Face Encoding**
   - Uses `face_recognition` library
   - Generates 128-dimensional face embedding
   - Stored as BLOB in database

3. **Face Matching**
   - Captures live face from webcam
   - Generates encoding for captured face
   - Compares with all stored encodings
   - Uses Euclidean distance for matching
   - Threshold: 0.6 (configurable)

4. **Attendance Marking**
   - If match found (distance < 0.6):
     - Retrieve student info
     - Create attendance record
     - Mark status as "Present"
     - Record timestamp
   - If no match:
     - Return error message

### Configuration
```python
# In recognizer.py
class FaceRecognitionSystem:
    recognition_threshold = 0.6  # Lower = stricter, Higher = lenient
```

---

## 🔗 Future Blockchain Integration

### Placeholder Functions (ready for implementation)

Located in: `future_blockchain/blockchain_interface.py`

```python
# Write attendance to blockchain
write_to_chain(attendance_record)

# Read attendance from blockchain
read_from_chain(student_id)

# Verify attendance record
verify_record(attendance_id, txn_hash)

# Create student wallet
create_student_wallet(student_id)
```

### Database Fields Ready
- `attendance.blockchain_txn` - Store transaction hash
- `student.wallet_address` - Store blockchain wallet

### Integration Steps (Future)
1. Implement blockchain smart contract
2. Connect to blockchain network (Ethereum/Polygon)
3. Fill placeholder functions with actual logic
4. Update attendance marking to write to blockchain
5. Verify records on blockchain

---

## 🎨 Frontend Features

### TailwindCSS Components
- Responsive design (mobile-friendly)
- Gradient backgrounds
- Card hover effects
- Modern UI/UX
- Icon integration (Font Awesome)

### Interactive Features
- Real-time webcam preview
- Face capture with canvas
- Chart.js visualizations
- Dynamic tables
- Responsive navigation

---

## 🛡️ Security Features

- CSRF protection (Django)
- Session-based authentication
- Password hashing (Django default)
- SQL injection prevention (Django ORM)
- CORS configuration for API
- File upload validation

---

## 📊 Sample Data

### Create Sample Admin
```bash
python manage.py createsuperuser
Username: admin
Password: admin123
```

### Add Sample Student (via Admin UI)
- Registration ID: 21CS001
- Name: John Doe
- Branch: CSE
- Year: 3
- Section: A

### Add Sample Faculty (via Admin UI)
- UID: FAC001
- Name: Dr. Jane Smith
- Email: jane@example.com

---

## 🐛 Troubleshooting

### Issue: Face Recognition Not Working
**Solution**: Ensure webcam is connected and permissions granted

### Issue: dlib Installation Error
**Solution**: This project doesn't use dlib. Use `requirements.txt` provided

### Issue: Camera Not Starting
**Solution**: Check browser permissions, use HTTPS or localhost

### Issue: Face Not Recognized
**Solution**: 
- Ensure good lighting
- Face the camera directly
- Adjust `recognition_threshold` in `recognizer.py`

---

## 📝 Development Notes

### DO NOT Implement Now
- ❌ Blockchain logic
- ❌ Smart contracts
- ❌ Web3 integration

### Implemented & Ready
- ✅ Complete database structure
- ✅ AI face recognition (OpenCV)
- ✅ REST APIs
- ✅ All dashboards
- ✅ Blockchain placeholders

---

## 👨‍💻 For Developers

### Adding New Features

1. **Add New Model**
   ```python
   # In attendance/models.py
   class NewModel(models.Model):
       field = models.CharField(max_length=100)
   ```

2. **Create Serializer**
   ```python
   # In attendance/serializers.py
   class NewModelSerializer(serializers.ModelSerializer):
       class Meta:
           model = NewModel
           fields = '__all__'
   ```

3. **Add API View**
   ```python
   # In attendance/api_views.py
   class NewModelViewSet(viewsets.ModelViewSet):
       queryset = NewModel.objects.all()
       serializer_class = NewModelSerializer
   ```

4. **Register URL**
   ```python
   # In attendance/urls.py
   router.register(r'newmodel', NewModelViewSet)
   ```

---

## 🧪 Testing

### Test Face Recognition
```bash
python manage.py shell
```
```python
from attendance.recognizer import FaceRecognitionSystem
frs = FaceRecognitionSystem()
# Test detection, encoding, etc.
```

### Test API
```bash
# Using curl or Postman
GET http://127.0.0.1:8000/api/students/
POST http://127.0.0.1:8000/api/face/register/
```

---

## 📄 License

This project is developed for educational purposes.

---

## 🤝 Contributing

This is a capstone project. For blockchain integration or enhancements, follow the architecture provided.

---

## 📞 Support

For issues or questions:
- Check this README
- Review Django documentation
- Check OpenCV documentation
- Review face_recognition library docs

---

## ✨ Output Expected

By end of development, system will:
- ✅ Register new students & capture faces
- ✅ Create Digital IDs
- ✅ Recognize students via webcam
- ✅ Mark attendance automatically
- ✅ Store attendance in SQLite3
- ✅ Show student attendance with percentages
- ✅ Allow faculty to view and manage attendance
- ✅ Allow admin to manage whole system
- ✅ Have integration points for future blockchain use

---

**Project Status**: ✅ Complete & Ready for Use

**Blockchain Integration**: 🔜 Placeholder functions ready for implementation

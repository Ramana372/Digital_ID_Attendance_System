# Quick Setup Guide for Digital ID System

## 🚀 Quick Start (5 Minutes)

### Step 1: Activate Virtual Environment
```bash
cd "c:\Users\hp\OneDrive\Desktop\certificates\CV\Research papers\Capstone\Backend\digital_id_system"

# Create virtual environment (if not exists)
python -m venv venv

# Activate
venv\Scripts\activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

**Note**: If you get errors with `face_recognition`, you might need:
```bash
pip install cmake
pip install face_recognition --no-deps
pip install face_recognition_models
```

### Step 3: Database Setup
```bash
# Create new migrations
python manage.py makemigrations attendance
python manage.py makemigrations future_blockchain

# Apply migrations
python manage.py migrate
```

### Step 4: Create Admin User
```bash
python manage.py createsuperuser
# Username: admin
# Email: admin@example.com
# Password: admin123 (or your choice)
```

### Step 5: Collect Static Files (Optional)
```bash
python manage.py collectstatic --noinput
```

### Step 6: Run Server
```bash
python manage.py runserver
```

Access at: **http://127.0.0.1:8000/**

---

## 🔧 Initial Configuration

### 1. Create Sample Data via Django Admin

**Access Admin Panel**: http://127.0.0.1:8000/admin/

Login with superuser credentials created above.

#### Add Faculty:
1. Go to **Faculty** → **Add Faculty**
2. First create a User for the faculty
3. Fill details:
   - UID: FAC001
   - First Name: John
   - Last Name: Smith
   - Email: john.smith@example.com

#### Add Student:
1. Go to **Students** → **Add Student**
2. Fill details:
   - Registration ID: 21CS001
   - First Name: Alice
   - Last Name: Johnson
   - Email: alice@example.com
   - Branch: CSE
   - Year: 3
   - Section: A

#### Add Course:
1. Go to **Courses** → **Add Course**
2. Fill details:
   - Course ID: CS301
   - Course Name: Database Management Systems
   - Faculty: Select created faculty
   - Branch: CSE
   - Year: 3
   - Section: A

### 2. Register Student Face

Two options:

**Option A: Via Admin Dashboard**
1. Login as admin at http://127.0.0.1:8000/
2. Use the "Register New Student" form
3. Capture face using webcam
4. Digital ID is auto-generated

**Option B: Via API**
```bash
curl -X POST http://127.0.0.1:8000/api/face/register/ \
  -F "registration_id=21CS001" \
  -F "face_image=@/path/to/face.jpg"
```

---

## 📱 Access Different Dashboards

### Admin Dashboard
- URL: http://127.0.0.1:8000/
- Login: admin / admin123
- Features: Full system control

### Faculty Dashboard
- URL: http://127.0.0.1:8000/faculty-dashboard/
- Login: FAC001 / FAC001
- Features: Mark attendance, view reports

### Student Dashboard
- URL: http://127.0.0.1:8000/student-dashboard/
- Login: 21CS001 / 21CS001
- Features: View attendance, percentages

---

## 🧪 Testing Face Recognition

### Test 1: Register Face
1. Login as admin
2. Go to admin dashboard
3. Start camera
4. Capture your face
5. Register student with face

### Test 2: Mark Attendance
1. Login as faculty
2. Go to faculty dashboard
3. Select class details
4. Click "Use Face Recognition"
5. Let student stand in front of camera
6. System will recognize and mark attendance

### Test 3: View Attendance
1. Login as student
2. Go to student dashboard
3. View attendance percentage and history

---

## 🔐 Default Credentials

### Admin
- Username: `admin`
- Password: `admin123` (set during createsuperuser)

### Faculty (After Creation)
- Username: `[UID]` (e.g., FAC001)
- Password: `[UID]` (same as username)

### Student (After Creation)
- Username: `[Registration Number]` (e.g., 21CS001)
- Password: `[Registration Number]` (same as username)

**⚠️ Change default passwords in production!**

---

## 📊 Sample API Tests

### Get All Students
```bash
curl -X GET http://127.0.0.1:8000/api/students/ \
  -H "Authorization: Session [your-session-cookie]"
```

### Get Student Dashboard
```bash
curl -X GET http://127.0.0.1:8000/api/students/1/dashboard/ \
  -H "Authorization: Session [your-session-cookie]"
```

### Mark Attendance (Face Recognition)
```bash
curl -X POST http://127.0.0.1:8000/api/face/recognize/ \
  -F "image=@captured_face.jpg" \
  -F "course_id=CS301"
```

---

## 🛠️ Troubleshooting

### Issue: ModuleNotFoundError: No module named 'rest_framework'
```bash
pip install djangorestframework
```

### Issue: ModuleNotFoundError: No module named 'corsheaders'
```bash
pip install django-cors-headers
```

### Issue: Face recognition not installing
```bash
# Windows users might need Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Alternative: Use pre-built wheels
pip install face_recognition --prefer-binary
```

### Issue: Camera not working
- Allow browser camera permissions
- Use HTTPS or localhost
- Check if camera is being used by another app

### Issue: Database errors
```bash
# Delete db.sqlite3 and start fresh
del db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

---

## 📁 Important Files to Know

### Configuration
- `settings.py` - Django settings
- `urls.py` - URL routing
- `requirements.txt` - Python dependencies

### Models
- `attendance/models.py` - Database models

### AI Module
- `attendance/recognizer.py` - Face recognition logic

### API
- `attendance/api_views.py` - REST API endpoints
- `attendance/serializers.py` - API serializers

### Frontend
- `templates/` - HTML templates
- `static/` - CSS, JS, images

### Blockchain (Future)
- `future_blockchain/blockchain_interface.py` - Placeholder

---

## ✅ Verification Checklist

After setup, verify:

- [ ] Server runs without errors
- [ ] Admin panel accessible
- [ ] Can create student with face
- [ ] Digital ID is auto-generated
- [ ] Face encoding stored in database
- [ ] Faculty can mark attendance
- [ ] Face recognition works
- [ ] Student can view attendance
- [ ] API endpoints respond
- [ ] Dashboards load correctly

---

## 🎯 Next Steps

1. ✅ Complete basic setup
2. ✅ Create sample data
3. ✅ Test face recognition
4. ✅ Test all dashboards
5. 🔜 Add more students/faculty
6. 🔜 Test with real classroom scenario
7. 🔜 Implement blockchain (future)

---

## 📞 Need Help?

Check:
1. `PROJECT_DOCUMENTATION.md` - Complete documentation
2. Django logs in terminal
3. Browser console for frontend errors
4. Database integrity: `python manage.py check`

---

**Happy Coding! 🚀**

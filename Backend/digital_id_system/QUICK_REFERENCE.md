# 📋 Quick Reference Card - Digital ID System

## 🚀 Quick Commands

### Start Server
```bash
cd "c:\Users\hp\OneDrive\Desktop\certificates\CV\Research papers\Capstone\Backend\digital_id_system"
venv\Scripts\activate
python manage.py runserver
```

### Create Admin
```bash
python manage.py createsuperuser
# Username: admin
# Password: admin123
```

### Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 🌐 Important URLs

| Purpose | URL |
|---------|-----|
| **Main Login** | http://127.0.0.1:8000/ |
| **Admin Panel** | http://127.0.0.1:8000/admin/ |
| **Admin Dashboard** | http://127.0.0.1:8000/admin-home/ |
| **Faculty Dashboard** | http://127.0.0.1:8000/faculty-dashboard/ |
| **Student Dashboard** | http://127.0.0.1:8000/student-dashboard/ |
| **API Root** | http://127.0.0.1:8000/api/ |
| **Face Register API** | http://127.0.0.1:8000/api/face/register/ |
| **Face Recognize API** | http://127.0.0.1:8000/api/face/recognize/ |

---

## 🔐 Default Login Credentials

### Admin
- **Username**: `admin`
- **Password**: `admin123`

### Faculty (after creation)
- **Username**: `[UID]` (e.g., FAC001)
- **Password**: `[UID]` (same)

### Student (after creation)
- **Username**: `[RegNo]` (e.g., 21CS001)
- **Password**: `[RegNo]` (same)

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `attendance/models.py` | Database models |
| `attendance/recognizer.py` | Face recognition AI |
| `attendance/api_views.py` | REST API endpoints |
| `attendance/views.py` | Django views |
| `future_blockchain/blockchain_interface.py` | Blockchain placeholders |
| `templates/student_dashboard_new.html` | Student UI |
| `templates/faculty_dashboard_new.html` | Faculty UI |
| `templates/admin_home_new.html` | Admin UI |

---

## 🎯 Common Tasks

### Register Student with Face
1. Login as admin → http://127.0.0.1:8000/
2. Fill student form
3. Click "Start Camera"
4. Click "Capture Face"
5. Submit

### Mark Attendance (Face Recognition)
1. Login as faculty
2. Select class details
3. Click "Use Face Recognition"
4. Student faces camera
5. System recognizes & marks

### View Attendance
1. Login as student
2. Dashboard shows percentage & history

---

## 🔧 Troubleshooting

### Camera not working?
- Check browser permissions
- Use HTTPS or localhost
- Close other apps using camera

### Face not recognized?
- Ensure good lighting
- Face camera directly
- Check threshold in `recognizer.py`

### Database errors?
```bash
del db.sqlite3
python manage.py migrate
```

### Module not found?
```bash
pip install -r requirements.txt
```

---

## 📊 Database Models

### Student Fields
- `registration_id` (UNIQUE)
- `first_name`, `last_name`
- `digital_id` (auto-generated)
- `face_embedding` (BLOB)
- `wallet_address` (NULL)

### Attendance Fields
- `student`, `course`, `faculty`
- `date`, `time`, `status`
- `blockchain_txn` (NULL)
- `marked_by` (AI/Manual)

---

## 🤖 Face Recognition Settings

```python
# In attendance/recognizer.py
recognition_threshold = 0.6
# Lower = stricter (0.4)
# Higher = lenient (0.7)
```

---

## 📱 API Quick Examples

### Get Student Dashboard
```bash
GET /api/students/1/dashboard/
```

### Register Face
```bash
POST /api/face/register/
Form-Data:
  registration_id: 21CS001
  face_image: [file]
```

### Recognize & Mark
```bash
POST /api/face/recognize/
Form-Data:
  image: [file]
  course_id: CS301
```

---

## ✅ Verification Checklist

- [ ] Server runs: `python manage.py runserver`
- [ ] Admin login works
- [ ] Can create student
- [ ] Can capture face
- [ ] Digital ID generated
- [ ] Face recognition works
- [ ] Attendance marked
- [ ] Dashboards accessible

---

## 🔗 Documentation Files

1. **IMPLEMENTATION_SUMMARY.md** - What was built
2. **PROJECT_DOCUMENTATION.md** - Complete guide
3. **SETUP_GUIDE.md** - Installation steps
4. **API_DOCUMENTATION.md** - API reference
5. **This file** - Quick reference

---

## 🚨 Emergency Commands

### Reset Database
```bash
del db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Clear Cache
```bash
python manage.py clearsessions
```

### Check System
```bash
python manage.py check
```

---

## 📞 Need Help?

1. Check error in terminal
2. Check browser console (F12)
3. Review documentation files
4. Verify database: `python manage.py dbshell`

---

**Version**: 1.0  
**Last Updated**: November 2024  
**Status**: ✅ Production Ready

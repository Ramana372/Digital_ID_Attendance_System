# 🔌 API Documentation - Digital ID System

Complete REST API reference for the Digital ID and Attendance System.

---

## 📍 Base URL

```
http://127.0.0.1:8000/api/
```

---

## 🔐 Authentication

All API endpoints require authentication using Django Session Authentication.

### Login
Use Django's built-in authentication:
```
POST /login/
```

**Request Body:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

### Logout
```
GET /logout/
```

---

## 👨‍🎓 Student APIs

### List All Students
```
GET /api/students/
```

**Response:**
```json
[
  {
    "id": 1,
    "user": {
      "id": 2,
      "username": "21CS001",
      "first_name": "Alice",
      "last_name": "Johnson",
      "email": "alice@example.com"
    },
    "registration_id": "21CS001",
    "first_name": "Alice",
    "last_name": "Johnson",
    "email": "alice@example.com",
    "branch": "CSE",
    "year": "3",
    "section": "A",
    "profile_pic": "/media/Student_Images/CSE/3/21CS001.jpg",
    "digital_id": "DID-21CS001-A1B2C3D4",
    "wallet_address": null,
    "attendance_percentage": 85.5
  }
]
```

### Create Student
```
POST /api/students/
```

**Request Body:**
```json
{
  "registration_id": "21CS002",
  "first_name": "Bob",
  "last_name": "Smith",
  "email": "bob@example.com",
  "branch": "CSE",
  "year": "3",
  "section": "A"
}
```

### Get Student Details
```
GET /api/students/{id}/
```

### Get Student Dashboard
```
GET /api/students/{id}/dashboard/
```

**Response:**
```json
{
  "student": {
    "id": 1,
    "registration_id": "21CS001",
    "first_name": "Alice",
    "last_name": "Johnson",
    "digital_id": "DID-21CS001-A1B2C3D4",
    ...
  },
  "overall_statistics": {
    "total_classes": 50,
    "present": 42,
    "absent": 8,
    "percentage": 84.0
  },
  "recent_attendance": [...],
  "course_statistics": [
    {
      "course": {
        "course_id": "CS301",
        "course_name": "Database Management"
      },
      "total_classes": 20,
      "attended": 18,
      "percentage": 90.0
    }
  ]
}
```

### Get Attendance History
```
GET /api/students/{id}/attendance-history/?course_id=CS301&start_date=2024-01-01&end_date=2024-12-31
```

**Query Parameters:**
- `course_id` (optional): Filter by course
- `start_date` (optional): Start date (YYYY-MM-DD)
- `end_date` (optional): End date (YYYY-MM-DD)

**Response:**
```json
{
  "student": {...},
  "attendance_records": [
    {
      "id": 1,
      "student": {...},
      "course": {...},
      "date": "2024-11-15",
      "time": "10:30:00",
      "status": "Present",
      "marked_by": "AI"
    }
  ],
  "statistics": {
    "total_classes": 20,
    "present": 18,
    "absent": 2,
    "percentage": 90.0
  }
}
```

### Get Course-wise Attendance
```
GET /api/students/{id}/course-wise/
```

**Response:**
```json
{
  "student": {...},
  "course_statistics": [
    {
      "course": {
        "course_id": "CS301",
        "course_name": "Database Management"
      },
      "total_classes": 20,
      "attended_classes": 18,
      "attendance_percentage": 90.0,
      "status_breakdown": {
        "present": 18,
        "absent": 2,
        "late": 0
      }
    }
  ]
}
```

---

## 👨‍🏫 Faculty APIs

### List All Faculty
```
GET /api/faculty/
```

### Create Faculty
```
POST /api/faculty/
```

**Request Body:**
```json
{
  "uid": "FAC002",
  "first_name": "Jane",
  "last_name": "Doe",
  "email": "jane@example.com",
  "phone": "1234567890",
  "profile_info": "Professor of Computer Science"
}
```

### Get Faculty Courses
```
GET /api/faculty/{id}/courses/
```

### Mark Attendance Manually
```
POST /api/faculty/{id}/mark-attendance-manual/
```

**Request Body:**
```json
{
  "student_id": "21CS001",
  "course_id": "CS301",
  "status": "Present"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Attendance marked successfully",
  "attendance": {
    "id": 123,
    "student": 1,
    "course": 5,
    "date": "2024-11-15",
    "time": "14:30:00",
    "status": "Present",
    "marked_by": "Manual"
  }
}
```

### View Student Attendance (by Registration Number)
```
GET /api/faculty/{id}/view-student-attendance/?registration_id=21CS001
```

**Response:**
```json
{
  "student": {...},
  "attendance_records": [...],
  "statistics": {
    "total": 50,
    "present": 42,
    "absent": 8,
    "percentage": 84.0
  }
}
```

---

## 📚 Course APIs

### List All Courses
```
GET /api/courses/
```

**Response:**
```json
[
  {
    "id": 1,
    "course_id": "CS301",
    "course_name": "Database Management Systems",
    "faculty": 1,
    "faculty_name": "John Smith",
    "branch": "CSE",
    "year": "3",
    "section": "A"
  }
]
```

### Create Course
```
POST /api/courses/
```

**Request Body:**
```json
{
  "course_id": "CS302",
  "course_name": "Operating Systems",
  "faculty": 1,
  "branch": "CSE",
  "year": "3",
  "section": "A"
}
```

### Get Students in Course
```
GET /api/courses/{id}/students/
```

### Get Course Attendance Report
```
GET /api/courses/{id}/attendance-report/?start_date=2024-01-01&end_date=2024-12-31
```

**Response:**
```json
{
  "course": {
    "course_id": "CS301",
    "course_name": "Database Management"
  },
  "attendance_records": [...],
  "statistics": {
    "total_records": 1000,
    "total_present": 850,
    "total_absent": 150,
    "attendance_rate": 85.0
  }
}
```

---

## 📋 Attendance APIs

### List All Attendance Records
```
GET /api/attendance/
```

**Query Parameters:**
- `student`: Filter by student ID
- `course`: Filter by course ID
- `date`: Filter by specific date
- `status`: Filter by status (Present/Absent/Late)

### Create Attendance Record
```
POST /api/attendance/
```

**Request Body:**
```json
{
  "student": 1,
  "course": 5,
  "date": "2024-11-15",
  "time": "10:30:00",
  "status": "Present",
  "marked_by": "Manual"
}
```

### Get Attendance Details
```
GET /api/attendance/{id}/
```

### Update Attendance
```
PUT /api/attendance/{id}/
PATCH /api/attendance/{id}/
```

### Delete Attendance
```
DELETE /api/attendance/{id}/
```

---

## 🤖 Face Recognition APIs

### Register Student Face
```
POST /api/face/register/
```

**Request:** `multipart/form-data`

**Form Data:**
- `registration_id`: Student registration number
- `face_image`: Image file (JPG/PNG)

**Example (cURL):**
```bash
curl -X POST http://127.0.0.1:8000/api/face/register/ \
  -F "registration_id=21CS001" \
  -F "face_image=@/path/to/face.jpg"
```

**Response:**
```json
{
  "success": true,
  "message": "Face registered successfully",
  "student": {
    "id": 1,
    "registration_id": "21CS001",
    "digital_id": "DID-21CS001-A1B2C3D4",
    ...
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "No face detected"
}
```

### Recognize Face and Mark Attendance
```
POST /api/face/recognize/
```

**Request:** `multipart/form-data`

**Form Data:**
- `image`: Face image file
- `course_id`: Course ID (optional)

**Response (with course_id):**
```json
{
  "success": true,
  "message": "Student recognized and attendance marked",
  "student": {
    "id": 1,
    "registration_id": "21CS001",
    "first_name": "Alice",
    "last_name": "Johnson"
  },
  "attendance": {
    "id": 150,
    "date": "2024-11-15",
    "time": "14:30:00",
    "status": "Present",
    "marked_by": "AI"
  },
  "confidence": 0.85
}
```

**Response (without course_id - recognition only):**
```json
{
  "success": true,
  "message": "Student recognized",
  "student": {...},
  "confidence": 0.85
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "Face not recognized",
  "details": {
    "matched": false,
    "error": "No matching student found"
  }
}
```

---

## 📊 System Statistics API

### Get System-Wide Statistics
```
GET /api/system/stats/
```

**Permission:** Admin only

**Response:**
```json
{
  "total_students": 150,
  "total_faculty": 25,
  "total_courses": 30,
  "total_attendance_records": 5000,
  "students_with_face_registered": 140,
  "today_statistics": {
    "total_marked": 120,
    "present": 105,
    "absent": 15,
    "attendance_rate": 87.5
  }
}
```

---

## 🚨 Error Responses

### 400 Bad Request
```json
{
  "success": false,
  "message": "Invalid data",
  "errors": {
    "registration_id": ["This field is required."]
  }
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "success": false,
  "message": "Admin access required"
}
```

### 404 Not Found
```json
{
  "success": false,
  "message": "Student not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## 📝 Status Codes

- `200 OK` - Request successful
- `201 Created` - Resource created
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Not authenticated
- `403 Forbidden` - Permission denied
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## 🧪 Testing with Postman

### 1. Setup Environment
Create environment variables:
- `base_url`: `http://127.0.0.1:8000`
- `session_cookie`: (obtained after login)

### 2. Login First
```
POST {{base_url}}/login/
Body: {"username": "admin", "password": "admin123"}
```

Save session cookie from response.

### 3. Test Endpoints
Use session authentication for all requests.

---

## 💡 Best Practices

1. **Always authenticate** before making API calls
2. **Use HTTPS** in production
3. **Handle errors gracefully** in your client
4. **Validate data** before sending requests
5. **Use pagination** for large datasets
6. **Cache responses** when appropriate
7. **Rate limit** API calls in production

---

## 🔗 Useful Resources

- Django REST Framework: https://www.django-rest-framework.org/
- API Testing: https://www.postman.com/
- Face Recognition Library: https://face-recognition.readthedocs.io/

---

**API Version**: 1.0  
**Last Updated**: November 2024

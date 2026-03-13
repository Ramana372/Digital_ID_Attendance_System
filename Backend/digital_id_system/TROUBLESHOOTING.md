# 🔧 Complete Troubleshooting & Setup Guide

## Prerequisites & Environment Setup

### 1. Python & Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**If you encounter issues with face_recognition:**
```bash
pip install cmake
pip install dlib
pip install face-recognition --no-deps
pip install face-recognition-models
# or use pre-built wheels for your OS
```

---

## 🔗 Web3/Ganache Setup & Troubleshooting

### Issue 1: "Failed to connect to Ganache"

**Cause**: Ganache is not running on `http://127.0.0.1:7545`

**Solutions**:

#### Option A: Install Ganache CLI
```bash
npm install -g ganache-cli

# Start Ganache on port 7545
ganache-cli -p 7545
```

#### Option B: Use Ganache GUI
1. Download Ganache from https://www.trufflesuite.com/ganache
2. Install and run it
3. Network should run on `http://127.0.0.1:7545` by default

#### Option C: Docker (Recommended)
```bash
docker run -d -p 7545:8545 trufflesuite/ganache-cli
```

### Issue 2: "Contract address is invalid"

**Cause**: Contract hasn't been deployed to Ganache

**Solution**:
```bash
# Edit web3_connection.py and set a valid address
# Or deploy your smart contract to Ganache first

# For development, you can use any checksummed address:
CONTRACT_ADDRESS = "0x0000000000000000000000000000000000000000"
```

### Issue 3: "ABI file not found"

**Cause**: abi.json path is not resolved correctly

**Solution**: Already fixed in the updated `web3_connection.py` - it uses absolute paths

---

## 🗄️ Database Setup

### Issue 1: "Database locked" error

**Solution**:
```bash
# Delete existing database
rm db.sqlite3

# Create new database and run migrations
python manage.py makemigrations attendance
python manage.py makemigrations future_blockchain
python manage.py migrate
```

### Issue 2: "No such table" errors

**Solution**:
```bash
# Run all migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Issue 3: Media files not saving

**Solution**:
```bash
# Create media directories
mkdir -p media/Student_Images
mkdir -p media/Faculty_Images
mkdir -p media/Face_Data

# Collect static files
python manage.py collectstatic --noinput
```

---

## 👤 Face Recognition Issues

### Issue 1: "face_recognition library could not be loaded"

**Cause**: Dependencies not installed correctly

**Solutions**:

```bash
# Option 1: Full reinstall
pip uninstall face-recognition face-recognition-models dlib -y
pip install cmake
pip install dlib
pip install face-recognition
pip install face-recognition-models

# Option 2: Use conda (easier for dlib)
conda install -c conda-forge dlib
pip install face-recognition face-recognition-models
```

### Issue 2: "No face detected" during registration

**Causes**:
- Poor lighting
- Face is at an angle
- Multiple faces visible
- Image quality too low

**Solution**:
- Better lighting
- Face straight to camera
- Only one person in frame
- High-quality camera

### Issue 3: "Could not generate face encoding"

**Cause**: OpenCV Haar Cascade not loaded

**Solution**:
```bash
# Already handled, but if issue persists:
pip install --upgrade opencv-python
```

---

## 🌐 API & CORS Issues

### Issue 1: "CORS policy blocked request"

**Cause**: Frontend URL not in CORS_ALLOWED_ORIGINS

**Solution**: Add your frontend URL to `settings.py`:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",  # Vite default
    "YOUR_FRONTEND_URL",
]
```

### Issue 2: "404 Not Found" on API endpoints

**Cause**: URLs not registered properly

**Solution**:
```bash
# Check registered URLs
python manage.py show_urls

# Restart Django server
python manage.py runserver
```

### Issue 3: "405 Method Not Allowed"

**Cause**: Endpoint doesn't support HTTP method (GET vs POST)

**Solution**: Check API documentation in the code comments

---

## 🚀 Running the Application

### Step 1: Start Ganache (if using blockchain)
```bash
ganache-cli -p 7545
```

### Step 2: Apply Database Migrations
```bash
python manage.py migrate
```

### Step 3: Create Superuser
```bash
python manage.py createsuperuser
```

### Step 4: Run Health Check
```bash
python health_check.py
```

This will verify:
- ✓ Database connectivity
- ✓ Django models
- ✓ Face recognition system
- ✓ Web3/Ganache connection
- ✓ Media directories
- ✓ Static files
- ✓ REST Framework
- ✓ CORS configuration

### Step 5: Start Django Server
```bash
python manage.py runserver
```

Access at: **http://127.0.0.1:8000**

---

## 🔍 Logging & Debugging

### View Logs

```bash
# Real-time logs
tail -f logs/django.log

# Windows
Get-Content -Wait logs/django.log
```

### Enable Debug Mode

In `settings.py`:
```python
DEBUG = True  # Already enabled for development
LOGGING['loggers']['attendance']['level'] = 'DEBUG'
LOGGING['loggers']['blockchain']['level'] = 'DEBUG'
```

### Check specific component logs

```bash
# Only attendance app logs
grep "attendance" logs/django.log

# Only blockchain logs
grep "blockchain" logs/django.log

# Error logs only
grep "ERROR" logs/django.log
```

---

## 🧪 Testing Connectivity

### Using curl (Command Line)

```bash
# Check if API is responding
curl -X GET http://127.0.0.1:8000/api/stats/

# Check CORS headers
curl -I -X OPTIONS http://127.0.0.1:8000/api/students/
```

### Using Python

```python
import requests

# Test API
response = requests.get("http://127.0.0.1:8000/api/stats/")
print(response.json())

# Test CORS
headers = {
    'Origin': 'http://localhost:3000',
    'Access-Control-Request-Method': 'GET'
}
response = requests.options("http://127.0.0.1:8000/api/", headers=headers)
print(response.headers)
```

---

## 📦 Dependency Issues

### Issue: "ImportError: No module named..."

**Solution**:
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall

# Verify installation
pip list

# Check specific package
pip show package_name
```

### Issue: "Version conflict"

**Solution**:
```bash
# Update pip
python -m pip install --upgrade pip

# Try upgrading all packages
pip install --upgrade -r requirements.txt
```

---

## 🔐 Permission Issues

### Issue: "Permission denied" on media directory

**Fix (Windows)**:
```bash
# Run as administrator or:
mkdir media
mkdir media/Student_Images
mkdir media/Faculty_Images
```

**Fix (Linux/Mac)**:
```bash
chmod -R 755 media/
```

---

## 💾 Backup & Database Management

### Backup Database

```bash
# Create backup
cp db.sqlite3 db.sqlite3.backup

# Export data
python manage.py dumpdata > data_backup.json
```

### Restore Database

```bash
# From backup
cp db.sqlite3.backup db.sqlite3

# Or import data
python manage.py loaddata data_backup.json
```

### Reset Database (DEV ONLY)

```bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

---

## 🆘 Additional Help

### Check Documentation Files

- **PROJECT_DOCUMENTATION.md** - Full project overview
- **IMPLEMENTATION_SUMMARY.md** - What's been implemented
- **QUICK_REFERENCE.md** - Quick API reference

### Enable Verbose Output

```bash
# Run migrations with verbose output
python manage.py migrate --verbosity 3

# Run server with verbose logging
python manage.py runserver --verbosity 3 --traceback
```

### Contact & Support

If issues persist:
1. Check the health_check.py output
2. Review logs in `logs/django.log`
3. Ensure all dependencies are installed correctly
4. Verify Ganache is running (if using blockchain)

---

## ✅ Quick Verification Checklist

- [ ] Python 3.12.5+ installed
- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip list` shows web3, opencv-python, etc.)
- [ ] Database created (`db.sqlite3` exists)
- [ ] Media directories exist (`media/Student_Images`, etc.)
- [ ] Superuser created (`python manage.py createsuperuser`)
- [ ] health_check.py passes all checks
- [ ] Django server starts without errors
- [ ] Admin panel accessible at http://127.0.0.1:8000/admin/
- [ ] API endpoints respond (test with curl or browser)

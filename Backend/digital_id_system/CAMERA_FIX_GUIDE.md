# Camera Access Fix Guide

## Problem
Modern browsers block camera access on non-HTTPS sites for security reasons.

## Quick Solutions

### Option 1: Use localhost instead of 127.0.0.1 (RECOMMENDED - EASIEST)
1. Open your browser
2. Instead of `http://127.0.0.1:8000`, use `http://localhost:8000`
3. Allow camera permissions when prompted
4. Done! ✓

### Option 2: Enable Insecure Origins in Chrome (Development Only)
1. Open Chrome
2. Go to: `chrome://flags/#unsafely-treat-insecure-origin-as-secure`
3. Add: `http://127.0.0.1:8000`
4. Restart Chrome
5. Access the site and allow camera permissions

### Option 3: Enable Insecure Origins in Edge (Development Only)
1. Open Edge
2. Go to: `edge://flags/#unsafely-treat-insecure-origin-as-secure`
3. Add: `http://127.0.0.1:8000`
4. Restart Edge
5. Access the site and allow camera permissions

### Option 4: Use Firefox (More Permissive)
1. Open Firefox
2. Go to `http://127.0.0.1:8000`
3. Click the lock icon in address bar
4. Enable camera permissions
5. Done! ✓

### Option 5: Use HTTPS with Self-Signed Certificate (Advanced)
For production-like testing:
```cmd
pip install django-extensions werkzeug pyOpenSSL
python manage.py runserver_plus --cert-file cert.pem
```

## Already Implemented Fallback
The face recognition page now has **Upload Image** option:
- If camera doesn't work, click "📁 Upload Image"
- Select a photo from your device
- Submit attendance with the uploaded image

## Browser Permissions Check
1. Click the lock/info icon in the browser address bar
2. Check camera permissions
3. Set to "Allow" if blocked
4. Refresh the page

## Notes
- **localhost:8000** = Usually works without issues
- **127.0.0.1:8000** = May require extra configuration
- **Production**: Always use HTTPS with valid SSL certificate

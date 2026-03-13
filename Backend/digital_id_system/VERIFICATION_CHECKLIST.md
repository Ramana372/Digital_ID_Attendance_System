# Blockchain Integration - Verification Checklist

## Pre-Flight Checklist ✓

### Environment Setup
- [ ] Python 3.12+ installed
- [ ] Virtual environment activated
  ```bash
  call venv\Scripts\activate.bat
  ```
- [ ] All dependencies installed
  ```bash
  pip install -r requirements.txt
  ```
- [ ] Verify specific packages:
  ```bash
  pip show web3 tenacity django djangorestframework
  ```

### Ganache Setup
- [ ] Ganache CLI installed (or Docker)
  ```bash
  npm install -g ganache-cli
  ```
- [ ] Ganache running on port 7545
  ```bash
  ganache-cli -p 7545
  ```
- [ ] See output: "Listening on 127.0.0.1:7545"
- [ ] At least 10 accounts available
- [ ] Contract deployed (visible in Ganache logs)

### Django Setup
- [ ] Database migrations applied
  ```bash
  python manage.py migrate
  ```
- [ ] Static files collected (optional)
  ```bash
  python manage.py collectstatic --noinput
  ```
- [ ] Django settings configured
  - [ ] DEBUG = True (development)
  - [ ] DATABASES configured
  - [ ] INSTALLED_APPS includes 'attendance'

### Blockchain Module Setup
- [ ] File exists: `blockchain/blockchain_operations.py`
- [ ] File exists: `blockchain/web3_connection.py`
- [ ] File exists: `blockchain/abi.json`
- [ ] File exists: `attendance/models.py` (with blockchain_txn field)
- [ ] Import in `attendance/api_views.py`:
  ```python
  from blockchain.blockchain_operations import get_blockchain_storage
  ```

---

## Runtime Verification Checklist ✓

### Start Ganache
- [ ] Open terminal 1
- [ ] Run `ganache-cli -p 7545`
- [ ] Verify output shows listening on 127.0.0.1:7545
- [ ] **Keep running** throughout testing

### Start Django Server
- [ ] Open terminal 2 (venv activated)
- [ ] Run `python manage.py runserver`
- [ ] Verify output shows "Starting development server at http://127.0.0.1:8000/"
- [ ] No errors in startup

### Run Comprehensive Test
- [ ] Open terminal 3 (venv activated)
- [ ] Change to project directory
- [ ] Run test:
  ```bash
  python test_blockchain_integration.py
  ```
- [ ] Verify test output:
  - [ ] ✓ PASS: Setting up test data
  - [ ] ✓ PASS: Verify Blockchain Connection
  - [ ] ✓ PASS: Test Hash Generation
  - [ ] ✓ PASS: Create Attendance Record
  - [ ] ✓ PASS: Store Attendance on Blockchain
  - [ ] ✓ PASS: Verify Attendance Storage
- [ ] Final result: "ALL TESTS PASSED - Blockchain integration is working!"

---

## Django Shell Verification Checklist ✓

### Test Web3 Connection
```bash
python manage.py shell
```

- [ ] Connection test:
  ```python
  from blockchain.web3_connection import get_connection_manager
  manager = get_connection_manager()
  print(manager.verify_connection())
  ```
- [ ] Result should show:
  - [ ] `'is_connected': True`
  - [ ] `'contract_initialized': True`
  - [ ] `'network_id': '5777'`
  - [ ] `'ganache_accounts': 10`

### Test Blockchain Storage
```python
from blockchain.blockchain_operations import get_blockchain_storage
storage = get_blockchain_storage()

# Test hash generation
hash_val = storage.generate_attendance_hash(
    'TEST_001', 'CS301', '2026-02-22', '09:00:00'
)
print(f"Hash: {hash_val}")  # Should be 64 hex chars
```

- [ ] Hash generated successfully (64 hex characters)
- [ ] Hash is unique for different inputs

### Test Attendance Records
```python
from attendance.models import Attendance

# Check records with blockchain hash
records = Attendance.objects.filter(blockchain_txn__isnull=False)
print(f"Records with blockchain: {records.count()}")

# Check a specific record
for r in records[:3]:
    print(f"Student: {r.student.registration_id}")
    print(f"TxHash: {r.blockchain_txn}")
    print(f"Status: {r.status}")
    print("---")
```

- [ ] Records retrieved successfully
- [ ] blockchain_txn field contains transaction hash (66 chars)
- [ ] blockchain_txn starts with "0x"

---

## API Testing Checklist ✓

### Test Manual Attendance Marking
```bash
# Create test data first if needed
python manage.py shell
>>> from attendance.models import Student, Faculty, Course, User
>>> student = Student.objects.first()
>>> print(f"Student: {student.registration_id}")
```

- [ ] Note the student ID and course ID

### Make Request
```bash
curl -X POST http://127.0.0.1:8000/api/faculty/1/mark_attendance_manual/ \
  -H "Content-Type: application/json" \
  -d "{\"student_id\": \"21CS001\", \"course_id\": \"CS301\", \"status\": \"Present\"}"
```

- [ ] Response status: 200 OK
- [ ] Response contains:
  - [ ] `"success": true`
  - [ ] `"attendance"` object
  - [ ] `"blockchain"` object
- [ ] Blockchain object contains:
  - [ ] `"success": true`
  - [ ] `"transaction_hash": "0x..."`
  - [ ] `"block_number": <number>`
  - [ ] `"gas_used": <number>`

---

## Admin Panel Verification Checklist ✓

### Access Admin Panel
- [ ] Go to http://127.0.0.1:8000/admin/
- [ ] Login with superuser credentials
- [ ] See Django admin dashboard

### View Attendance Records
- [ ] Click on "Attendance" in left menu
- [ ] See list of attendance records
- [ ] Click on a record marked with "Present" status
- [ ] Check `blockchain_txn` field
  - [ ] Field populated: Shows "0x..." (transaction hash)
  - [ ] Format: 66 character hex string
  - [ ] Not empty/NULL

### Verify Transaction in Ganache
- [ ] Open Ganache Web UI: http://127.0.0.1:8545
- [ ] Click on "Transactions" tab
- [ ] Should see recent transactions
- [ ] Find transaction from test:
  - [ ] "To": Contract address (0xDa0c9a811...)
  - [ ] "Gas Used": ~186,000+
  - [ ] Status: Success (green checkmark)

---

## Logging Verification Checklist ✓

### Check Django Logs
```bash
# View recent logs
tail -f logs/django.log

# Look for blockchain entries
grep -i "blockchain" logs/django.log
grep -i "stored successfully" logs/django.log
```

- [ ] Logs show:
  - [ ] "Storing attendance on blockchain for [STUDENT_ID]"
  - [ ] "Transaction sent: 0x..."
  - [ ] "Attendance stored successfully"
  - [ ] "Block: [NUMBER]"
  - [ ] "Gas Used: [AMOUNT]"

### Check Console Output
- [ ] Ganache terminal shows new transactions
- [ ] Django server shows POST requests and responses
- [ ] Test terminal shows all tests passing

---

## Error Recovery Checklist ✓

### If Ganache Disconnects
- [ ] Verify Ganache is running: `ganache-cli -p 7545`
- [ ] Check port 7545 not blocked: `netstat -an | findstr 7545`
- [ ] Restart Ganache if needed
- [ ] Re-run test: `python test_blockchain_integration.py`

### If Database Issues
- [ ] Backup database: `copy db.sqlite3 db.sqlite3.backup`
- [ ] Reset database: `python manage.py migrate --fake-initial`
- [ ] Re-migrate: `python manage.py migrate`

### If Import Errors
- [ ] Verify virtual environment activated
- [ ] Install missing package: `pip install <package_name>`
- [ ] Clear Python cache: `find . -type d -name __pycache__ -exec rm -r {} +`

### If Contract Issues
- [ ] Verify ABI file: `python -c "import json; json.load(open('blockchain/abi.json'))"`
- [ ] Check contract address in Ganache logs
- [ ] Verify contract deployed in Ganache UI

---

## Final Verification

Run this final command to verify everything is working:

```bash
# Terminal 1: Keep Ganache running
ganache-cli -p 7545

# Terminal 2: Start Django (optional, for manual testing)
call venv\Scripts\activate.bat
python manage.py runserver

# Terminal 3: Run final test
call venv\Scripts\activate.bat
python test_blockchain_integration.py
```

### Expected Final Output:
```
╔════════════════════════════════════════════════════════════════════╗
║           BLOCKCHAIN ATTENDANCE STORAGE - INTEGRATION TEST         ║
╚════════════════════════════════════════════════════════════════════╝

[✓ PASS] All 6 tests passing
[✓ PASS] Success Rate: 100.0%

✓ ALL TESTS PASSED - Blockchain integration is working!
```

## Completion Status

When all items are checked:
- ✅ **Blockchain integration is fully operational**
- ✅ **Ready for development use**
- ✅ **Ready for demonstration**
- ✅ **Ready for further enhancement**

---

## Documents to Review

- [ ] BLOCKCHAIN_INTEGRATION.md - Technical documentation
- [ ] BLOCKCHAIN_QUICK_REFERENCE.md - Quick reference guide
- [ ] BLOCKCHAIN_SETUP_GUIDE.md - Detailed setup instructions
- [ ] IMPLEMENTATION_SUMMARY_BLOCKCHAIN.md - Implementation overview

---

## Quick Troubleshooting

| Symptom | Solution |
|---------|----------|
| "No module named 'tenacity'" | `pip install tenacity==8.2.3` |
| "Connection refused 127.0.0.1:7545" | Start Ganache: `ganache-cli -p 7545` |
| "KeyError: 'blockchain_txn'" | Run migrations: `python manage.py migrate` |
| "ModuleNotFoundError" | Activate venv: `call venv\Scripts\activate.bat` |
| "Database locked" | Restart server and clear temp files |
| "Invalid contract address" | Restart Ganache and redeploy contract |

---

**Last Verified**: 2026-02-22
**Status**: ✅ READY FOR USE
**Support**: See BLOCKCHAIN_INTEGRATION.md and BLOCKCHAIN_SETUP_GUIDE.md

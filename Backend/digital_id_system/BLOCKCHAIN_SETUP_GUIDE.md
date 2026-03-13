# Blockchain Integration - Setup & Verification Guide

## Prerequisites

- Python 3.12+ (already installed)
- Django 5.1.2 (already installed)
- Web3.py 6.13.0 (already installed)
- Ganache CLI (for local blockchain)
- Virtual environment with dependencies (already set up)

## Step-by-Step Setup

### 1. Install Ganache CLI (if not already installed)

```bash
npm install -g ganache-cli
```

### 2. Start Virtual Environment

```bash
cd "c:\Users\hp\OneDrive\Desktop\certificates\CV\Research papers\Capstone\Backend\digital_id_system"
call venv\Scripts\activate.bat
```

### 3. Verify All Dependencies Installed

```bash
pip list | findstr "web3 tenacity django"
```

Expected output:
```
Django 5.1.2
djangorestframework 3.14.0
tenacity 8.2.3
web3 6.13.0
```

### 4. Start Ganache (New Terminal)

```bash
ganache-cli -p 7545
```

Output should show:
```
Ganache CLI v6.x.x (ganache-core: 2.x.x)

Listening on 127.0.0.1:7545
...
Available Accounts
==================
(0) 0x31fE1cb39468b5e1237C88f8E1bC26C9B058875b
(1) 0xB7206fE7B4F0eCEa1fA2cD8Eb14E5bEa5b21bBcE
...

Contract Deployment
===================
(0) at 0xDa0c9a811f7851Deb38A66889D5510789DbBCd05
...
```

**Keep this terminal open while running the system.**

### 5. Run Database Migrations (if not done)

```bash
python manage.py migrate
```

### 6. Run Comprehensive Test

```bash
python test_blockchain_integration.py
```

Expected output:
```
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║           BLOCKCHAIN ATTENDANCE STORAGE - INTEGRATION TEST         ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝

STEP 1: Setting up test data
  [✓ PASS] Faculty created
  [✓ PASS] Student created
  [✓ PASS] Course created

STEP 2: Verify Blockchain Connection
  [✓ PASS] Blockchain connection

STEP 3: Test Hash Generation
  [✓ PASS] Hash generation

STEP 4: Create Attendance Record
  [✓ PASS] Attendance creation

STEP 5: Store Attendance on Blockchain
  [✓ PASS] Blockchain storage

STEP 6: Verify Attendance Storage
  [✓ PASS] Database has blockchain hash

TEST SUMMARY
  Total Tests: 5 or 6
  Passed: 5 or 6
  Success Rate: 100.0%

✓ ALL TESTS PASSED - Blockchain integration is working!
```

### 7. Start Django Development Server (New Terminal)

In the venv-activated terminal:
```bash
python manage.py runserver
```

Server running at: `http://127.0.0.1:8000`

## Verification Steps

### 1. Check Web3 Connection

```bash
python manage.py shell
>>> from blockchain.web3_connection import get_connection_manager
>>> manager = get_connection_manager()
>>> print(manager.verify_connection())
```

Expected output:
```python
{
    'is_connected': True,
    'ganache_url': 'http://127.0.0.1:7545',
    'network_id': '5777',
    'contract_initialized': True,
    'abi_loaded': True,
    'ganache_accounts': 10,
    'latest_block': 5
}
```

### 2. Check Attendance Records with Blockchain Hash

```bash
python manage.py shell
>>> from attendance.models import Attendance
>>> 
>>> # Get all attendance records with blockchain hash
>>> records = Attendance.objects.filter(blockchain_txn__isnull=False)
>>> for r in records:
...     print(f"Student: {r.student.registration_id}, TxHash: {r.blockchain_txn}")
```

### 3. View Ganache Transactions

Visit: `http://127.0.0.1:8545` (Ganache Web UI)
- See all transactions
- View contract interactions
- Check gas usage

### 4. Test Blockchain Storage Through API

#### Create Test Data First

```bash
python manage.py shell
>>> from attendance.models import Student, Faculty, Course, User
>>>
>>> # Get or create test user
>>> user, _ = User.objects.get_or_create(username='test_fac', defaults={'first_name': 'Test', 'last_name': 'Faculty'})
>>> faculty, _ = Faculty.objects.get_or_create(uid='FAC_API_TEST', defaults={'user': user, 'first_name': 'Test', 'last_name': 'Faculty', 'email': 'test@test.com'})
>>> 
>>> # Get student
>>> student = Student.objects.first()
>>> print(f"Faculty ID: {faculty.id}, Student ID: {student.registration_id}")
```

#### Call Manual Attendance Marking API

```bash
curl -X POST http://127.0.0.1:8000/api/faculty/1/mark_attendance_manual/ ^
  -H "Content-Type: application/json" ^
  -d "{\"student_id\": \"21CS001\", \"course_id\": \"CS301\", \"status\": \"Present\"}"
```

#### Check Response

Expected successful response:
```json
{
  "success": true,
  "message": "Attendance marked successfully",
  "attendance": {
    "id": 123,
    "student": "21CS001",
    "status": "Present",
    "blockchain_txn": "0x9e7ce009..."
  },
  "blockchain": {
    "success": true,
    "transaction_hash": "0x9e7ce009e4ef068c48a0f22e16f9370d9548bb10b8cb0bb32152f0c8b3b3cace",
    "block_number": 5,
    "gas_used": 186215,
    "message": "Attendance successfully stored on blockchain"
  }
}
```

### 5. View in Django Admin

1. Go to: `http://127.0.0.1:8000/admin/`
2. Login with superuser credentials
3. Navigate to Attendance records
4. Click on a record marked today
5. **Blockchain TXN** field should contain transaction hash (66 hex chars)

Example: `0x9e7ce009e4ef068c48a0f22e16f9370d9548bb10b8cb0bb32152f0c8b3b3cace`

## Troubleshooting

### Issue: "Ganache connection unavailable"

```bash
# Check Ganache is running
# Terminal output should show: "Listening on 127.0.0.1:7545"

# Verify connection manually
python -c "from web3 import Web3; w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545')); print(w3.is_connected())"
# Should print: True
```

### Issue: "Import error: No module named 'tenacity'"

```bash
pip install tenacity==8.2.3
pip show tenacity
```

### Issue: "ModuleNotFoundError: No module named 'pkg_resources'"

```bash
pip install --upgrade setuptools
# Or downgrade
pip uninstall setuptools -y && pip install setuptools==75.1.0
```

### Issue: "Transaction timeout"

```bash
# Ganache might be slow - wait a bit longer
# Or restart Ganache:
# Kill ganache process and restart:
ganache-cli -p 7545
```

### Issue: "Invalid contract address"

```bash
# Verify contract is deployed
python manage.py shell
>>> from blockchain.web3_connection import get_connection_manager
>>> manager = get_connection_manager()
>>> print(manager.contract)
# Should print: <Contract object>
```

### Issue: "Blockchain TXN field is NULL/Empty"

```bash
# Check if attendance marked with status other than 'Present'
# Blockchain only stores for Present status

# Verify in Django shell
>>> from attendance.models import Attendance
>>> a = Attendance.objects.latest('id')
>>> print(f"Status: {a.status}")
>>> print(f"Blockchain TXN: {a.blockchain_txn}")

# Check logs
# grep "Storing attendance" logs/*.log
```

## Monitoring and Logs

### Django Logs
```bash
# View recent logs
tail -f logs/django.log

# Look for blockchain entries
grep -i blockchain logs/django.log
```

### Ganache Logs
```bash
# Watch Ganache output in its terminal
# Shows all transactions with details
```

## Performance Expectations

- Database save: < 100ms
- Hash generation: < 50ms
- Blockchain transaction: 1-5 seconds
- Total API response time: 1-5 seconds (for Present status)

If blockchain is skipped (status != 'Present'):
- Total API response time: < 200ms

## Data Mapping

### Field Mapping to Blockchain

| Database Field | Blockchain Parameter |
|---|---|
| `student.registration_id` | `_regNumber` |
| SHA256(student_id + course_id + date + time + timestamp) | `_hashValue` |

### Transaction Storage

| Field | Format | Example |
|---|---|---|
| `attendance.blockchain_txn` | Ethereum transaction hash | `0x9e7ce009e4ef068c...` |
| Transaction visible in block | Block number | Block 5 |
| Gas consumed | Wei units | 186,215 gas |

## Verification Checklist

- [ ] Virtual environment activated
- [ ] Ganache running on port 7545
- [ ] Django server running on port 8000
- [ ] `test_blockchain_integration.py` passes all tests
- [ ] Can create attendance records
- [ ] Attendance records have `blockchain_txn` values (for Present status)
- [ ] Transactions visible in Ganache UI
- [ ] Admin panel shows blockchain hashes
- [ ] No errors in logs

## Quick Commands Reference

```bash
# Activate venv
call venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt

# Run tests
python test_blockchain_integration.py

# Run Django shell
python manage.py shell

# Start server
python manage.py runserver

# View admin
python manage.py createsuperuser (if needed)

# Start Ganache (separate terminal)
ganache-cli -p 7545

# Deactivate venv
deactivate
```

## Support Resources

- **Blockchain Integration Documentation**: [BLOCKCHAIN_INTEGRATION.md](BLOCKCHAIN_INTEGRATION.md)
- **Quick Reference**: [BLOCKCHAIN_QUICK_REFERENCE.md](BLOCKCHAIN_QUICK_REFERENCE.md)
- **Test Script**: [test_blockchain_integration.py](test_blockchain_integration.py)
- **Source Code**: [blockchain/blockchain_operations.py](blockchain/blockchain_operations.py)

---

**Last Updated**: 2026-02-22
**Status**: ✅ Ready for production testing
**Tested On**: Python 3.12.5, Django 5.1.2, Web3.py 6.13.0

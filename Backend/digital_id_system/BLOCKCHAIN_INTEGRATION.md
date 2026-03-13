# Blockchain Integration for Attendance Storage

## Overview

This document describes the blockchain integration for storing attendance records on a smart contract deployed on Ganache (local ethereum network).

## Architecture

### Components

1. **Web3 Connection Module** (`blockchain/web3_connection.py`)
   - Manages connection to Ganache
   - Loads and initializes smart contract
   - Provides Web3 and contract instances

2. **Blockchain Operations** (`blockchain/blockchain_operations.py`) - NEW
   - Generates unique attendance hashes
   - Stores attendance records to blockchain
   - Handles transaction receipts and error handling
   - Provides safe async wrapper for non-blocking calls

3. **API Views** (`attendance/api_views.py`) - UPDATED
   - Integrated blockchain calls when creating attendance records
   - Two integration points:
     - Manual attendance marking (`mark_attendance_manual`)
     - Face recognition attendance marking (`recognize_and_mark_attendance`)

### Data Flow

```
Attendance Record Creation
        ↓
    Check if fresh record
        ↓
    Save to SQLite Database
        ↓
    Generate Attendance Hash
        ↓
    Call Smart Contract storeRecord()
        ↓
    Wait for Transaction Receipt
        ↓
    Store Transaction Hash in attendance.blockchain_txn
        ↓
    Return Response with Blockchain Info
```

## How It Works

### 1. Attendance Creation Flow

When an attendance record is marked:

```python
# In api_views.py
attendance, created = Attendance.objects.get_or_create(
    student=student,
    course=course,
    date=today,
    defaults={...}
)

# Then blockchain integration:
blockchain_storage = get_blockchain_storage()
blockchain_result = blockchain_storage.store_attendance_async_safe(
    student_id=student.registration_id,
    course_id=course.course_id,
    date_str=str(today),
    time_str=str(datetime.now().time())
)

# Save transaction hash if successful
if blockchain_result['success']:
    attendance.blockchain_txn = blockchain_result['transaction_hash']
    attendance.save()
```

### 2. Hash Generation

The hash uniquely identifies an attendance record:

```python
attendance_data = {
    'student_id': 'REG001',
    'course_id': 'CS301',
    'date': '2026-02-22',
    'time': '09:15:30',
    'timestamp': '2026-02-22T09:15:30.123456'
}
hash_value = SHA256(JSON(attendance_data))
```

### 3. Smart Contract Call

The blockchain stores:
- `_regNumber`: Student registration ID (string)
- `_hashValue`: Attendance hash (string)

```solidity
function storeRecord(string memory _regNumber, string memory _hashValue)
```

### 4. Transaction Storage

On successful blockchain storage:
- Transaction hash is stored in `Attendance.blockchain_txn` field
- Block number and gas used are available in the response
- Failed blockchain calls don't crash the API (graceful degradation)

## API Response Format

### Successful Attendance with Blockchain

```json
{
  "success": true,
  "message": "Student recognized and attendance marked",
  "student": {...},
  "attendance": {...},
  "confidence": 0.95,
  "blockchain": {
    "success": true,
    "transaction_hash": "0x123abc...",
    "block_number": 42,
    "gas_used": 85000,
    "message": "Attendance successfully stored on blockchain"
  }
}
```

### Attendance Marked But Blockchain Failed

```json
{
  "success": true,
  "message": "Student recognized and attendance marked",
  "student": {...},
  "attendance": {...},
  "confidence": 0.95,
  "blockchain": {
    "success": false,
    "transaction_hash": null,
    "message": "Attendance saved to database but blockchain storage failed",
    "error": "Blockchain connection unavailable. Ensure Ganache is running..."
  }
}
```

## Requirements

- Ganache running on `http://127.0.0.1:7545`
- Smart contract deployed
- ABI file present at `blockchain/abi.json`
- Dependencies installed: `pip install -r requirements.txt`

## Error Handling

The blockchain integration uses:

1. **Graceful Degradation**: If blockchain fails, attendance is still saved to database
2. **Retry Logic**: Automatic retry with exponential backoff (up to 3 attempts)
3. **Timeout Handling**: Waits up to 15 seconds for transaction receipt
4. **Exception Handling**: All blockchain errors are caught and returned in response

### Blockchain Errors Handled

- Connection unavailable (Ganache not running)
- Invalid contract address
- Transaction building failures
- Transaction sending failures
- Receipt timeout
- Gas estimation errors

## Configuration

### Environment Variables (optional in `.env`)

```bash
GANACHE_URL=http://127.0.0.1:7545
GANACHE_NETWORK_ID=5777
CONTRACT_ADDRESS=0xDa0c9a811f7851Deb38A66889D5510789DbBCd05
```

### Default Values

- Ganache URL: `http://127.0.0.1:7545`
- Gas Limit: `3,000,000`
- Transaction Timeout: `15 seconds`
- Max Connection Retries: `3`

## Testing

### 1. Print Blockchain Status

```bash
python manage.py shell
from blockchain.web3_connection import get_connection_manager
manager = get_connection_manager()
print(manager.verify_connection())
```

### 2. Run Attendance Test Script

```bash
python test_blockchain_storage.py
```

### 3. Manual Test via API

```bash
# Mark attendance manually
curl -X POST http://127.0.0.1:8000/api/faculty/1/mark_attendance_manual/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{
    "student_id": "21CS001",
    "course_id": "CS301",
    "status": "Present"
  }'

# Output will include blockchain transaction hash
```

### 4. Verify in Admin Panel

1. Go to Django Admin: `http://127.0.0.1:8000/admin/`
2. Navigate to Attendance records
3. Check the `blockchain_txn` field - should contain transaction hash

### 5. Verify on Ganache

```bash
# Get all transactions
ganache-cli logs

# Or use Ganache web interface
# http://127.0.0.1:8545
```

## Database Schema

### Attendance Model Fields

```python
class Attendance(models.Model):
    student = ForeignKey(Student)
    course = ForeignKey(Course)
    faculty = ForeignKey(Faculty)
    date = DateField()
    time = TimeField()
    status = CharField()  # Present, Absent, Late
    
    # NEW: Blockchain integration field
    blockchain_txn = CharField(max_length=200, null=True, blank=True)
    # Format: "0x1234567890abcdef..." (66 character hex string)
    
    marked_by = CharField()  # 'AI' or 'Manual'
```

## Troubleshooting

### Issue: Blockchain connection failing

**Solution:**
```bash
# Start Ganache
ganache-cli -p 7545

# Verify connection
python manage.py shell
from blockchain.blockchain_operations import get_blockchain_storage
storage = get_blockchain_storage()
print(storage.verify_blockchain_connection())
```

### Issue: Transaction timeout

**Possible causes:**
- Ganache not responding
- Network congestion (simulate with slower block times in Ganache)
- Insufficient gas

**Solution:**
- Increase transaction timeout in `BlockchainOperationError`
- Check Ganache logs for errors
- Verify gas price with: `python -c "from blockchain.web3_connection import get_w3; print(get_w3().eth.gas_price)"`

### Issue: Invalid contract address or ABI

**Solution:**
```bash
# Verify contract address in blockchain/abi.json
# Verify ABI format with: python -c "import json; json.load(open('blockchain/abi.json'))"
# Re-deploy contract if needed
```

### Issue: blockchain_txn field remains NULL

**Possible causes:**
1. Ganache not running when attendance marked
2. Contract function signature mismatch
3. ABI outdated

**Check:**
```bash
# Verify stored transaction hash
python manage.py shell
from attendance.models import Attendance
Attendance.objects.filter(status='Present').values('blockchain_txn')
```

## Performance Considerations

1. **Non-blocking**: Blockchain operations use async-safe wrappers to prevent API blocking
2. **Retry Logic**: Automatic retries with exponential backoff reduce failure rates
3. **Timeout**: 15-second timeout prevents indefinite waiting
4. **Graceful Degradation**: API returns success even if blockchain fails

## Future Enhancements

1. **Background Task Queue**: Use Celery for async blockchain storage
2. **Blockchain Explorer**: Add UI to view attendance hashes on blockchain
3. **Batch Processing**: Store multiple attendance records in single transaction
4. **Multi-chain Support**: Support for Ethereum testnet (Sepolia) and mainnet
5. **Smart Contract Upgrades**: Add more fields to contract (course code, faculty ID)
6. **Verification API**: Endpoint to verify attendance records on blockchain

## Related Files

- `blockchain/web3_connection.py` - Web3 connection management
- `blockchain/blockchain_operations.py` - Attendance blockchain storage
- `blockchain/abi.json` - Smart contract ABI
- `attendance/models.py` - Attendance model with blockchain_txn field
- `attendance/api_views.py` - API endpoints with blockchain integration
- `attendance/serializers.py` - Attendance serializer
- `test_blockchain_storage.py` - Test script

## Support

For issues or questions about blockchain integration, check:
1. Blockchain logs in `logs/blockchain.log`
2. Django logs in `logs/django.log`
3. Ganache console output
4. Transaction details on Ganache UI: `http://127.0.0.1:8545`

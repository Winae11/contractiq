# ContractIQ Test Suite

This directory contains all testing utilities, API tests, and demo scripts for the ContractIQ application.

## 📁 Directory Structure

```
tests/
├── api/                          # API endpoint tests
│   ├── test_api_endpoints.py     # Basic API functionality tests
│   ├── test_assessment.py        # Contract risk assessment tests
│   ├── test_duplicate_handling.py # Duplicate file handling tests
│   └── test_redlines.py          # Redline suggestions tests
├── utilities/                    # Database and system utilities
│   └── reset_database.py         # Interactive database reset tool
├── demos/                        # Demo and example scripts
│   └── demo_reset.py             # Database reset demonstration
├── run_all_tests.py              # Test suite runner
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites
1. Start the backend server:
   ```bash
   python app.py
   ```

2. Make sure you're in the ContractIQ root directory:
   ```bash
   cd /Users/lomasjha/Desktop/ContractIQ
   ```

### Run All Tests
```bash
python tests/run_all_tests.py
```

## 🧪 Individual Tests

### API Tests

#### 1. Basic API Endpoints Test
```bash
python tests/api/test_api_endpoints.py
```
**What it tests:**
- Health check endpoint
- Model status endpoint  
- Contracts listing endpoint
- File upload functionality

#### 2. Risk Assessment Test
```bash
python tests/api/test_assessment.py
```
**What it tests:**
- Contract risk assessment process
- Assessment result retrieval
- Detailed clause analysis

#### 3. Duplicate Handling Test
```bash
python tests/api/test_duplicate_handling.py
```
**What it tests:**
- Duplicate file detection
- Contract deletion by filename
- Replace existing file functionality

#### 4. Redline Suggestions Test
```bash
python tests/api/test_redlines.py
```
**What it tests:**
- Redline suggestion generation
- Category-specific suggestions
- High-risk clause identification

## 🛠️ Utilities

### Database Reset Tool
```bash
python tests/utilities/reset_database.py
```
**Features:**
- Interactive confirmation prompts
- Shows current database status
- Safely deletes all contracts, assessments, and audit trail
- Resets auto-increment counters

**Safety Features:**
- Requires typing "YES" to confirm
- Shows exactly what will be deleted
- Validates backend connection first

## 📋 Demo Scripts

### Database Reset Demo
```bash
python tests/demos/demo_reset.py
```
**What it shows:**
- Current database status
- Available reset methods
- Test suite overview
- Pro tips and best practices

## 🔧 Advanced Usage

### Test Specific Functionality

#### Upload and Test a Contract
```bash
# 1. Upload test contract
python tests/api/test_api_endpoints.py

# 2. Assess the uploaded contract  
python tests/api/test_assessment.py

# 3. Check redline suggestions
python tests/api/test_redlines.py
```

#### Clean Database for Fresh Testing
```bash
python tests/utilities/reset_database.py
```

#### Test Duplicate Handling
```bash
# Upload same file twice to test duplicate detection
python tests/api/test_duplicate_handling.py
```

## 🚨 Common Issues and Solutions

### Backend Not Running
**Error:** `Connection error` or `Cannot connect to backend`
**Solution:** 
```bash
# Start backend in separate terminal
cd /Users/lomasjha/Desktop/ContractIQ
source venv/bin/activate
python app.py
```

### Database Connection Issues
**Error:** `Database connection failed`
**Solution:**
1. Check MySQL is running
2. Verify database credentials in app.py
3. Run database setup: `python database_setup.py`

### Port Already in Use
**Error:** `Port 5001 is already in use`
**Solution:**
```bash
# Kill existing process
lsof -ti:5001 | xargs kill -9
```

## 📊 Test Results Interpretation

### Successful API Test Output
```
✅ Health check: 200 - ContractIQ Backend Running
✅ Model status: 200 - {'model_loaded': True, 'device': 'mps'}
✅ Contracts endpoint: 5 contracts found
```

### Successful Assessment Test Output
```
✅ Assessment completed successfully!
📊 Summary:
  - Total clauses: 12
  - Average risk: 0.456
  - High risk: 2
  - Medium risk: 4
  - Low risk: 6
```

## 🎯 Best Practices

1. **Always check backend status first**
   ```bash
   curl http://localhost:5001/
   ```

2. **Reset database between major test runs**
   ```bash
   python tests/utilities/reset_database.py
   ```

3. **Run tests in order**
   - API endpoints → Assessment → Redlines → Duplicate handling

4. **Monitor test output**
   - Look for ✅ success indicators
   - Check ❌ error messages for debugging

## 🔄 Continuous Testing Workflow

```bash
# 1. Start fresh
python tests/utilities/reset_database.py

# 2. Run full test suite
python tests/run_all_tests.py

# 3. Manual verification via frontend
streamlit run streamlit_app.py

# 4. Check specific functionality
python tests/api/test_assessment.py
```

## 📞 Support

If tests fail consistently:
1. Check backend logs for errors
2. Verify database connection
3. Ensure all dependencies are installed
4. Check file permissions in uploads/ directory

## 🚀 Adding New Tests

To add a new test script:
1. Create the script in appropriate directory (`api/`, `utilities/`, or `demos/`)
2. Follow the naming convention: `test_*.py`
3. Add error handling and clear output messages
4. Update `run_all_tests.py` if it should be included in the test suite
5. Document the test in this README
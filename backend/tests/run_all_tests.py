#!/usr/bin/env python3
"""
ContractIQ Test Suite Runner
Runs all available tests and utilities
"""

import subprocess
import sys
import os
import requests

BACKEND_URL = "http://localhost:5001"

def check_backend():
    """Check if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/")
        return response.status_code == 200
    except:
        return False

def run_test(script_path, description):
    """Run a test script and capture output"""
    print(f"\n{'='*60}")
    print(f"🧪 {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Test completed successfully")
            print(result.stdout)
        else:
            print("❌ Test failed")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            
    except subprocess.TimeoutExpired:
        print("⏰ Test timed out after 30 seconds")
    except Exception as e:
        print(f"❌ Error running test: {e}")

def main():
    """Run all tests"""
    print("🧪 ContractIQ Test Suite")
    print("=" * 40)
    
    # Check backend status
    if not check_backend():
        print("❌ Backend server is not running!")
        print("Please start the backend first: python app.py")
        return
    
    print("✅ Backend server is running")
    
    # Define test scripts
    tests = [
        ("tests/api/test_api_endpoints.py", "API Endpoints Test"),
        ("tests/api/test_assessment.py", "Risk Assessment Test"),
        ("tests/api/test_redlines.py", "Redline Suggestions Test"),
        ("tests/api/test_duplicate_handling.py", "Duplicate Handling Test"),
    ]
    
    # Run each test
    for script_path, description in tests:
        if os.path.exists(script_path):
            run_test(script_path, description)
        else:
            print(f"⚠️ Test script not found: {script_path}")
    
    print(f"\n{'='*60}")
    print("🎉 Test suite completed!")
    print("=" * 60)
    
    # Show utilities
    print("\n🛠️ Available Utilities:")
    print("  python tests/utilities/reset_database.py    - Reset database")
    print("  python tests/demos/demo_reset.py            - Demo reset functionality")
    
    print("\n💡 Individual Tests:")
    for script_path, description in tests:
        print(f"  python {script_path:<35} - {description}")

if __name__ == "__main__":
    main()
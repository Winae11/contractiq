#!/usr/bin/env python3
"""
Test script for duplicate file handling functionality
"""

import requests
import json

BACKEND_URL = "http://localhost:5001"

def test_duplicate_handling():
    """Test the duplicate file handling functionality"""
    
    print("🧪 Testing Duplicate File Handling")
    print("=" * 50)
    
    # Test 1: Check current contracts
    print("\n1. 📋 Current contracts in database:")
    try:
        response = requests.get(f"{BACKEND_URL}/api/contracts")
        if response.status_code == 200:
            contracts = response.json()['contracts']
            if contracts:
                for contract in contracts[:5]:  # Show first 5
                    print(f"   - {contract['filename']} (ID: {contract['id']}, Status: {contract['status']})")
            else:
                print("   No contracts found in database")
        else:
            print(f"   ❌ Error: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
    
    # Test 2: Delete a contract by name (if any exist)
    if contracts:
        test_filename = contracts[0]['filename']
        print(f"\n2. 🗑️ Testing delete by filename: '{test_filename}'")
        
        delete_data = {"filename": test_filename}
        try:
            response = requests.delete(
                f"{BACKEND_URL}/api/contract/delete_by_name",
                json=delete_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Success: {result['message']}")
                print(f"   📊 Deleted contract ID: {result['deleted_contract_id']}")
                print(f"   📊 Assessments removed: {result['assessments_deleted']}")
                print(f"   📊 Audit entries removed: {result['audit_entries_deleted']}")
            else:
                print(f"   ❌ Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"   ❌ Connection error: {e}")
    
    # Test 3: Try to delete a non-existent file
    print(f"\n3. 🧪 Testing delete non-existent file:")
    delete_data = {"filename": "non_existent_file.pdf"}
    try:
        response = requests.delete(
            f"{BACKEND_URL}/api/contract/delete_by_name",
            json=delete_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 404:
            print(f"   ✅ Correctly returned 404: {response.json()['error']}")
        else:
            print(f"   ❌ Unexpected response: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
    
    # Test 4: Test duplicate upload handling
    print(f"\n4. 🧪 Testing duplicate upload detection:")
    
    # Create a test file
    sample_content = "Test contract for duplicate handling"
    files = {'file': ('duplicate_test.txt', sample_content, 'text/plain')}
    
    try:
        # First upload
        print("   📤 First upload attempt...")
        response1 = requests.post(f"{BACKEND_URL}/api/upload", files=files)
        
        if response1.status_code == 200:
            print("   ✅ First upload successful")
            contract_id = response1.json()['contract_id']
            
            # Second upload (should detect duplicate)
            print("   📤 Second upload attempt (should detect duplicate)...")
            files = {'file': ('duplicate_test.txt', sample_content, 'text/plain')}
            response2 = requests.post(f"{BACKEND_URL}/api/upload", files=files)
            
            if response2.status_code == 409:
                print("   ✅ Duplicate detection working correctly!")
                duplicate_info = response2.json()
                print(f"   📄 Existing contract: {duplicate_info['existing_contract']['filename']}")
                
                # Test replace functionality
                print("   📤 Testing replace functionality...")
                files = {'file': ('duplicate_test.txt', sample_content, 'text/plain')}
                data = {'replace_existing': 'true'}
                response3 = requests.post(f"{BACKEND_URL}/api/upload", files=files, data=data)
                
                if response3.status_code == 200:
                    print("   ✅ Replace functionality working!")
                else:
                    print(f"   ❌ Replace failed: {response3.status_code}")
            else:
                print(f"   ❌ Duplicate detection failed: {response2.status_code}")
        else:
            print(f"   ❌ First upload failed: {response1.status_code}")
            
    except Exception as e:
        print(f"   ❌ Upload test error: {e}")
    
    print(f"\n✅ Duplicate handling test completed!")
    print("\n📝 Usage Instructions:")
    print("1. Upload a file through the Streamlit interface")
    print("2. Try to upload the same file again")
    print("3. You should see options to Replace, View Existing, or Cancel")
    print("4. Choose 'Replace Existing' to overwrite the old contract")

if __name__ == "__main__":
    test_duplicate_handling()
import requests
import json

# Test the API endpoints
BASE_URL = "http://localhost:5001"

def test_api():
    print("🧪 Testing ContractIQ API...")
    
    # Test health check
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Health check: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Test model status
    try:
        response = requests.get(f"{BASE_URL}/api/model/status")
        print(f"✅ Model status: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Model status failed: {e}")
    
    # Test contracts endpoint
    try:
        response = requests.get(f"{BASE_URL}/api/contracts")
        if response.status_code == 200:
            contracts = response.json()['contracts']
            print(f"✅ Contracts endpoint: {len(contracts)} contracts found")
            
            # Show first few contracts
            for i, contract in enumerate(contracts[:3]):
                print(f"   📄 {i+1}. {contract['filename']} - {contract['status']}")
        else:
            print(f"❌ Contracts endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Contracts endpoint failed: {e}")
    
    print("🎉 API testing completed!")

def test_upload_endpoint():
    """Test the upload endpoint with a sample file"""
    print("\n🧪 Testing upload endpoint...")
    
    # Create a sample text file for testing
    sample_content = """
    SAMPLE CONTRACT FOR TESTING
    
    This is a test contract document.
    
    Terms and Conditions:
    1. This contract is for testing purposes only
    2. No real legal obligations are created
    3. This can be safely deleted
    
    Governing Law: This agreement shall be governed by California law.
    
    Confidentiality: The parties agree to maintain confidentiality of proprietary information.
    """
    
    files = {'file': ('test_contract.txt', sample_content, 'text/plain')}
    
    try:
        response = requests.post(f"{BASE_URL}/api/upload", files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Upload successful: Contract ID {result['contract_id']}")
            print(f"   📄 Filename: {result['filename']}")
            print(f"   📊 Text length: {result['full_text_length']} characters")
            return result['contract_id']
        elif response.status_code == 409:
            print("⚠️ Duplicate file detected - this is expected behavior")
            return None
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"❌ Upload test failed: {e}")
        return None

if __name__ == "__main__":
    test_api()
    contract_id = test_upload_endpoint()
    
    if contract_id:
        print(f"\n💡 Test contract uploaded with ID: {contract_id}")
        print(f"💡 You can now test assessment with: POST /api/assess/{contract_id}")
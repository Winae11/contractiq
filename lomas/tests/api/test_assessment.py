import requests
import json

BASE_URL = "http://localhost:5001"

def test_contract_assessment():
    print("🔍 Testing Contract Assessment...")
    
    try:
        # Get uploaded contracts
        response = requests.get(f"{BASE_URL}/api/contracts")
        if response.status_code != 200:
            print(f"❌ Failed to get contracts: {response.status_code}")
            return
            
        contracts_data = response.json()
        contracts = contracts_data.get('contracts', [])
        
        # Find uploaded (unassessed) contracts
        uploaded_contracts = [c for c in contracts if c['status'] == 'uploaded']
        
        print(f"📋 Found {len(uploaded_contracts)} uploaded contracts needing assessment")
        
        if not uploaded_contracts:
            print("✅ All contracts are already assessed")
            return
        
        # Assess the first uploaded contract
        contract = uploaded_contracts[0]
        contract_id = contract['id']
        
        print(f"\n🔍 Assessing Contract ID: {contract_id}")
        print(f"📄 Filename: {contract['filename']}")
        
        # Run assessment
        assess_response = requests.post(f"{BASE_URL}/api/assess/{contract_id}")
        
        if assess_response.status_code == 200:
            result = assess_response.json()
            print("✅ Assessment completed successfully!")
            print(f"📊 Summary:")
            summary = result.get('summary', {})
            print(f"  - Total clauses: {summary.get('total_clauses', 0)}")
            print(f"  - Average risk: {summary.get('avg_risk_score', 0):.3f}")
            print(f"  - High risk: {summary.get('high_risk_count', 0)}")
            print(f"  - Medium risk: {summary.get('medium_risk_count', 0)}")
            print(f"  - Low risk: {summary.get('low_risk_count', 0)}")
        else:
            print(f"❌ Assessment failed: {assess_response.status_code}")
            print(f"Error: {assess_response.text}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")

def test_assessment_details():
    """Test getting detailed assessment results"""
    print("\n🔍 Testing Assessment Details...")
    
    try:
        # Get assessed contracts
        response = requests.get(f"{BASE_URL}/api/contracts")
        if response.status_code != 200:
            print(f"❌ Failed to get contracts: {response.status_code}")
            return
            
        contracts_data = response.json()
        contracts = contracts_data.get('contracts', [])
        
        # Find assessed contracts
        assessed_contracts = [c for c in contracts if c['status'] == 'assessed']
        
        if not assessed_contracts:
            print("❌ No assessed contracts found")
            return
        
        # Get details for first assessed contract
        contract = assessed_contracts[0]
        contract_id = contract['id']
        
        print(f"📄 Getting details for: {contract['filename']}")
        
        response = requests.get(f"{BASE_URL}/api/contract/{contract_id}/assessments")
        
        if response.status_code == 200:
            result = response.json()
            assessments = result.get('assessments', [])
            
            print(f"✅ Found {len(assessments)} clause assessments")
            
            # Show first few assessments
            for i, assessment in enumerate(assessments[:3]):
                print(f"\n📝 Clause {i+1}:")
                print(f"   Text: {assessment.get('clause_text', '')[:100]}...")
                print(f"   Category: {assessment.get('category', 'Unknown')}")
                print(f"   Risk Score: {assessment.get('risk_score', 0):.3f}")
                print(f"   Risk Level: {assessment.get('risk_level', 'Unknown')}")
                
        else:
            print(f"❌ Failed to get assessment details: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_contract_assessment()
    test_assessment_details()
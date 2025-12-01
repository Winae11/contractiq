import requests

BASE_URL = "http://localhost:5001"

def test_enhanced_redlines():
    print("🧪 Testing Enhanced Redline Suggestions...")
    
    # Test with problematic clause samples
    test_clauses = [
        {
            "text": "Contractor shall have unlimited liability for any damages arising from this agreement.",
            "category": "liability"
        },
        {
            "text": "This agreement may be terminated immediately without notice for any reason.",
            "category": "termination"
        },
        {
            "text": "Company A shall indemnify Company B for all claims and damages.",
            "category": "indemnification"
        },
        {
            "text": "Sample Contract Agreement between [Company A] and [Company B] dated [DATE].",
            "category": "general"
        },
        {
            "text": "Confidential information includes all proprietary data and trade secrets.",
            "category": "confidentiality"
        },
        {
            "text": "Payment shall be made within 90 days of invoice date.",
            "category": "payment"
        }
    ]
    
    for i, test_case in enumerate(test_clauses):
        print(f"\n--- Test Case {i+1} ---")
        print(f"📝 Text: {test_case['text']}")
        print(f"🏷️  Expected Category: {test_case['category']}")
        
        # Test the redline suggestion endpoint
        try:
            response = requests.post(f"{BASE_URL}/api/test/redline", json={
                "text": test_case['text'],
                "category": test_case['category']
            })
            
            if response.status_code == 200:
                result = response.json()
                print(f"✏️  Redline Suggestion: {result.get('suggestion', 'N/A')}")
                print(f"📊 Risk Score: {result.get('risk_score', 'N/A')}")
            else:
                print(f"❌ Error: {response.text}")
        except Exception as e:
            print(f"❌ Request failed: {e}")

def test_real_contract_redlines():
    """Test redlines on actual uploaded contracts"""
    print("\n🧪 Testing Redlines on Real Contracts...")
    
    try:
        # Get assessed contracts
        response = requests.get(f"{BASE_URL}/api/contracts")
        if response.status_code != 200:
            print("❌ Failed to get contracts")
            return
            
        contracts = response.json()['contracts']
        assessed_contracts = [c for c in contracts if c['status'] == 'assessed']
        
        if not assessed_contracts:
            print("❌ No assessed contracts found")
            return
        
        # Get first assessed contract details
        contract = assessed_contracts[0]
        contract_id = contract['id']
        
        print(f"📄 Testing redlines for: {contract['filename']}")
        
        response = requests.get(f"{BASE_URL}/api/contract/{contract_id}/assessments")
        
        if response.status_code == 200:
            result = response.json()
            assessments = result.get('assessments', [])
            
            # Show redlines for high-risk clauses
            high_risk_clauses = [a for a in assessments if a.get('risk_level') == 'High']
            
            print(f"🔍 Found {len(high_risk_clauses)} high-risk clauses")
            
            for i, clause in enumerate(high_risk_clauses[:3]):  # Show first 3
                print(f"\n🚨 High-Risk Clause {i+1}:")
                print(f"   Text: {clause.get('clause_text', '')[:100]}...")
                print(f"   Category: {clause.get('category', 'Unknown')}")
                print(f"   Risk Score: {clause.get('risk_score', 0):.3f}")
                
                # Get redline suggestion
                redline = clause.get('redline_suggestion', 'No specific suggestion')
                print(f"   ✏️ Suggestion: {redline}")
                
        else:
            print(f"❌ Failed to get contract details: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_enhanced_redlines()
    test_real_contract_redlines()
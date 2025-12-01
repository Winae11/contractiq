#!/usr/bin/env python3
"""
Enhanced Risk Assessment for ContractIQ - Immediate Accuracy Improvement
"""

# Test the enhanced assessment
def test_enhanced_accuracy():
    """Test the enhanced accuracy improvements"""
    
    test_clauses = [
        {
            'text': "The Contractor shall be liable for unlimited damages including consequential and punitive damages arising from any breach of this agreement.",
            'expected_category': 'liability',
            'expected_risk_range': (0.85, 0.95)
        },
        {
            'text': "This agreement may be terminated immediately by Company without notice for any reason whatsoever.",
            'expected_category': 'termination', 
            'expected_risk_range': (0.80, 0.92)
        },
        {
            'text': "Payment shall be made within thirty (30) days of invoice receipt with reasonable late fees applying.",
            'expected_category': 'payment',
            'expected_risk_range': (0.40, 0.55)
        },
        {
            'text': "This agreement shall commence on the effective date and continue for a period of one year.",
            'expected_category': 'general',
            'expected_risk_range': (0.15, 0.30)
        },
        {
            'text': "Both parties agree to maintain mutual confidentiality of proprietary information disclosed during this agreement.",
            'expected_category': 'confidentiality',
            'expected_risk_range': (0.35, 0.50)
        }
    ]
    
    print("🧪 Testing Enhanced Risk Assessment")
    print("=" * 60)
    
    # Test with current API
    import requests
    import json
    
    for i, test_case in enumerate(test_clauses, 1):
        print(f"\n📋 Test Case {i}:")
        print(f"Text: {test_case['text']}")
        print(f"Expected Category: {test_case['expected_category']}")
        print(f"Expected Risk Range: {test_case['expected_risk_range'][0]:.2f} - {test_case['expected_risk_range'][1]:.2f}")
        
        try:
            # Test with API
            response = requests.post(
                "http://localhost:5001/api/test",
                json={"text": test_case['text']},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"📊 Current Results:")
                print(f"   Risk Score: {result['risk_score']} ({result['risk_level']})")
                print(f"   Category: {result['category']}")
                print(f"   AI Model Used: {result.get('ai_model_used', 'Unknown')}")
                print(f"   Suggestion: {result['redline_suggestion']}")
                
                # Check if within expected range
                min_expected, max_expected = test_case['expected_risk_range']
                actual_score = result['risk_score']
                
                if min_expected <= actual_score <= max_expected:
                    print(f"   ✅ Risk score within expected range")
                else:
                    print(f"   ⚠️  Risk score outside expected range")
                
                if result['category'] == test_case['expected_category']:
                    print(f"   ✅ Category correctly identified")
                else:
                    print(f"   ⚠️  Category mismatch")
            else:
                print(f"   ❌ API Error: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Test Error: {e}")

if __name__ == "__main__":
    test_enhanced_accuracy()
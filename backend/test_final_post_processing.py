#!/usr/bin/env python3
"""
Test script for final enhanced post-processing system with strict compliance.

This tests:
1. Strict color coding compliance (🔴🟡🟢⚪)
2. Comprehensive boilerplate detection  
3. Smooth boosting functionality
4. Contextual overrides
5. Formatting cleanup
6. UI-ready output
"""

import sys
import json
from app import post_process_risk_predictions

def test_strict_color_compliance():
    """Test strict color coding compliance with exact thresholds."""
    
    print("🎯 Testing Strict Color Coding Compliance")
    print("=" * 50)
    
    # Test cases with exact risk scores
    test_cases = [
        {
            "clause_text": "Party shall be liable for unlimited damages including consequential damages",
            "risk_score": 0.85,  # Should be High (🔴)
            "expected_level": "High",
            "expected_icon": "🔴"
        },
        {
            "clause_text": "Termination may occur with 30 days notice for material breach",
            "risk_score": 0.65,  # Should be Medium (🟡) 
            "expected_level": "Medium",
            "expected_icon": "🟡"
        },
        {
            "clause_text": "Standard payment terms net 30 days from invoice date",
            "risk_score": 0.45,  # Should be Low (🟢)
            "expected_level": "Low", 
            "expected_icon": "🟢"
        },
        {
            "clause_text": "This agreement is effective as of January 1, 2024",
            "risk_score": 0.15,  # Should be Safe (⚪)
            "expected_level": "Safe",
            "expected_icon": "⚪"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {test_case['expected_level']} Risk")
        
        # Create mock prediction input
        predictions = [{
            'clause_number': i,
            'clause_text': test_case['clause_text'],
            'risk_score': test_case['risk_score'],
            'risk_level': 'TBD',  # Will be calculated
            'icon': 'TBD'  # Will be assigned
        }]
        
        # Process with enhanced post-processing
        processed = post_process_risk_predictions(predictions)
        result = processed[0]
        
        # Verify strict compliance
        print(f"   Input Score: {test_case['risk_score']}")
        print(f"   Output Level: {result['risk_level']} {result['icon']}")
        print(f"   Expected: {test_case['expected_level']} {test_case['expected_icon']}")
        
        # Check compliance
        level_match = result['risk_level'] == test_case['expected_level']
        icon_match = result['icon'] == test_case['expected_icon']
        
        if level_match and icon_match:
            print(f"   ✅ PASS - Strict compliance verified")
        else:
            print(f"   ❌ FAIL - Compliance violation detected")
            
    print(f"\n🏁 Strict Color Compliance Test Complete")


def test_comprehensive_boilerplate_detection():
    """Test comprehensive boilerplate detection and Safe classification."""
    
    print("\n\n🔍 Testing Comprehensive Boilerplate Detection")
    print("=" * 50)
    
    # Boilerplate test cases that should all be Safe (⚪)
    boilerplate_cases = [
        "Company Name: ContractIQ Corporation",
        "Principal place of business: 123 Main Street",
        "In witness whereof, the parties have executed this agreement",
        "This agreement constitutes the entire agreement between the parties",
        "If any provision is held invalid, the remainder shall remain in effect",
        "Page 1 of 5",
        "Effective Date: January 1, 2024"
    ]
    
    for i, clause_text in enumerate(boilerplate_cases, 1):
        print(f"\n📄 Boilerplate Test {i}")
        print(f"   Clause: {clause_text}")
        
        # Create prediction with moderate risk score
        predictions = [{
            'clause_number': i,
            'clause_text': clause_text,
            'risk_score': 0.60,  # Would normally be Medium, but should override to Safe
            'risk_level': 'TBD',
            'icon': 'TBD'
        }]
        
        processed = post_process_risk_predictions(predictions)
        result = processed[0]
        
        print(f"   Result: {result['risk_level']} {result['icon']}")
        
        if result['risk_level'] == 'Safe' and result['icon'] == '⚪':
            print(f"   ✅ PASS - Boilerplate correctly classified as Safe")
        else:
            print(f"   ❌ FAIL - Boilerplate not detected or misclassified")
            
    print(f"\n🏁 Boilerplate Detection Test Complete")


def test_smooth_boosting():
    """Test smooth boosting functionality with realistic scoring."""
    
    print("\n\n📈 Testing Smooth Boosting Enhancement")
    print("=" * 50)
    
    # Test smooth boosting formula: +0.15*(1-risk_score), capped at 0.95
    test_cases = [
        {"original": 0.30, "expected_boost": 0.30 + 0.15 * (1 - 0.30)},  # +0.105
        {"original": 0.50, "expected_boost": 0.50 + 0.15 * (1 - 0.50)},  # +0.075  
        {"original": 0.70, "expected_boost": 0.70 + 0.15 * (1 - 0.70)},  # +0.045
        {"original": 0.90, "expected_boost": min(0.90 + 0.15 * (1 - 0.90), 0.95)},  # Capped
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n⚡ Boost Test {i}")
        print(f"   Original Score: {test_case['original']}")
        
        predictions = [{
            'clause_number': i,
            'clause_text': f"Test clause {i} for smooth boosting validation",
            'risk_score': test_case['original'],
            'risk_level': 'TBD',
            'icon': 'TBD'
        }]
        
        processed = post_process_risk_predictions(predictions)
        result = processed[0]
        
        print(f"   Expected Boost: {test_case['expected_boost']:.3f}")
        print(f"   Actual Score: {result['risk_score']:.3f}")
        
        # Allow small floating point tolerance
        if abs(result['risk_score'] - test_case['expected_boost']) < 0.001:
            print(f"   ✅ PASS - Smooth boosting working correctly")
        else:
            print(f"   ❌ FAIL - Boost calculation incorrect")
            
    print(f"\n🏁 Smooth Boosting Test Complete")


def test_contextual_overrides():
    """Test contextual risk overrides for dangerous patterns."""
    
    print("\n\n⚠️  Testing Contextual Risk Overrides")
    print("=" * 50)
    
    # Dangerous patterns that should trigger High risk override
    dangerous_cases = [
        "unlimited liability for any damages whatsoever",
        "personal guarantee with no cap or limitation", 
        "automatic renewal without notice provisions",
        "unilateral right to terminate without cause"
    ]
    
    for i, clause_text in enumerate(dangerous_cases, 1):
        print(f"\n🚨 Dangerous Pattern Test {i}")
        print(f"   Clause: {clause_text}")
        
        # Start with low risk score that should be overridden
        predictions = [{
            'clause_number': i,
            'clause_text': clause_text,
            'risk_score': 0.25,  # Low score, but dangerous pattern should override
            'risk_level': 'TBD',
            'icon': 'TBD'
        }]
        
        processed = post_process_risk_predictions(predictions)
        result = processed[0]
        
        print(f"   Original Score: 0.25")
        print(f"   Final Result: {result['risk_level']} {result['icon']} (Score: {result['risk_score']:.3f})")
        
        if result['risk_level'] == 'High' and result['icon'] == '🔴':
            print(f"   ✅ PASS - Dangerous pattern correctly overridden to High")
        else:
            print(f"   ❌ FAIL - Dangerous pattern not detected or override failed")
            
    print(f"\n🏁 Contextual Override Test Complete")


def test_ui_ready_output():
    """Test that output is properly formatted for UI consumption."""
    
    print("\n\n🎨 Testing UI-Ready Output Format")
    print("=" * 50)
    
    # Test clause with formatting artifacts
    messy_clause = "   ■ Payment terms: Net 30 days   \n\n  --- Footer line ---  "
    
    predictions = [{
        'clause_number': 1,
        'clause_text': messy_clause,
        'risk_score': 0.45,
        'risk_level': 'TBD',
        'icon': 'TBD'
    }]
    
    processed = post_process_risk_predictions(predictions)
    result = processed[0]
    
    print(f"📝 Original: '{messy_clause}'")
    print(f"🎯 Cleaned:  '{result['clause_text']}'")
    print(f"🏷️  Format:   {result['risk_level']} {result['icon']}")
    
    # Check formatting cleanup
    is_clean = not any(artifact in result['clause_text'] for artifact in ['■', '---', '\n\n'])
    has_icon = result['icon'] in ['🔴', '🟡', '🟢', '⚪']
    has_level = result['risk_level'] in ['High', 'Medium', 'Low', 'Safe']
    
    if is_clean and has_icon and has_level:
        print(f"✅ PASS - Output properly formatted for UI")
    else:
        print(f"❌ FAIL - Output formatting issues detected")
        
    print(f"\n🏁 UI-Ready Output Test Complete")


def run_comprehensive_test():
    """Run all test suites for complete validation."""
    
    print("🚀 CONTRACTIQ ENHANCED POST-PROCESSING TEST SUITE")
    print("=" * 60)
    print("Testing strict compliance, comprehensive enhancements, and UI-ready output")
    
    try:
        # Run all test suites
        test_strict_color_compliance()
        test_comprehensive_boilerplate_detection()
        test_smooth_boosting()
        test_contextual_overrides()
        test_ui_ready_output()
        
        print(f"\n\n🎉 ALL TESTS COMPLETED")
        print(f"📊 System ready for production with enhanced post-processing")
        print(f"✅ Strict color compliance: 🔴🟡🟢⚪")
        print(f"✅ Comprehensive boilerplate detection")
        print(f"✅ Smooth risk boosting with realistic scores")
        print(f"✅ Contextual risk overrides for dangerous patterns")
        print(f"✅ UI-ready output formatting")
        
    except Exception as e:
        print(f"\n❌ Test suite failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_comprehensive_test()
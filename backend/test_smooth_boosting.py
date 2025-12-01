#!/usr/bin/env python3
"""
Test the improved post-processing function with smooth boosting and UI icons
"""

import sys
import os
sys.path.append('/Users/lomasjha/Desktop/ContractIQ')

from app import post_process_risk_predictions

def test_improved_post_processing():
    print("🧪 Testing Improved Post-Processing with Smooth Boosting")
    print("=" * 65)
    
    # Test clauses covering all scenarios
    test_clauses = [
        # Test 1: Unlimited liability (should get smooth boost)
        {
            "clause_number": 1,
            "clause_text": "Contractor shall have unlimited liability for any and all damages arising from this agreement.",
            "risk_score": 0.4,  # Low score that should be boosted
            "risk_level": "Low", 
            "risk_category": "liability",
            "suggestion": "Consider limiting liability exposure"
        },
        
        # Test 2: Sole discretion termination (should get smooth boost)
        {
            "clause_number": 2,
            "clause_text": "Company may terminate this agreement at any time in its sole discretion without cause.",
            "risk_score": 0.6,  # Medium score that should be boosted less
            "risk_level": "Medium",
            "risk_category": "termination", 
            "suggestion": "Add termination notice requirements"
        },
        
        # Test 3: Company address (boilerplate - should be Safe)
        {
            "clause_number": 3,
            "clause_text": "ABC Corporation, principal place of business at 123 Main Street, Anytown, State 12345.",
            "risk_score": 0.5,
            "risk_level": "Medium",
            "risk_category": "general",
            "suggestion": "Standard company information"
        },
        
        # Test 4: Short safe clause (should be Safe with 0.0 score)
        {
            "clause_number": 4, 
            "clause_text": "Effective Date: Jan 1, 2024",
            "risk_score": 0.3,
            "risk_level": "Low",
            "risk_category": "general",
            "suggestion": "Standard date clause"
        },
        
        # Test 5: Entire agreement (boilerplate)
        {
            "clause_number": 5,
            "clause_text": "This Agreement constitutes the entire agreement between the parties and supersedes all prior agreements.",
            "risk_score": 0.4,
            "risk_level": "Low", 
            "risk_category": "general",
            "suggestion": "Standard entire agreement clause"
        },
        
        # Test 6: Normal clause (no boost needed)
        {
            "clause_number": 6,
            "clause_text": "Payment shall be made within thirty (30) days of invoice receipt.",
            "risk_score": 0.45,
            "risk_level": "Low",
            "risk_category": "payment",
            "suggestion": "Standard payment terms"
        },
        
        # Test 7: High score that should be capped
        {
            "clause_number": 7,
            "clause_text": "Party agrees to unlimited indemnification for all claims and damages.",
            "risk_score": 1.2,  # Over 1.0 - should be normalized
            "risk_level": "High",
            "risk_category": "indemnification", 
            "suggestion": "Limit indemnification scope"
        },
        
        # Test 8: Very low score
        {
            "clause_number": 8,
            "clause_text": "Standard governing law provision for State of Delaware.",
            "risk_score": -0.1,  # Negative - should be normalized
            "risk_level": "Safe",
            "risk_category": "general",
            "suggestion": "Standard governing law"
        }
    ]
    
    # Apply post-processing
    processed = post_process_risk_predictions(test_clauses)
    
    print("\n📊 Post-Processing Results (Sorted by Risk):")
    print("-" * 65)
    
    for i, clause in enumerate(processed):
        raw_score = clause['raw_risk_score']
        final_score = clause['risk_score'] 
        risk_level = clause['risk_level']
        icon = clause['icon']
        boost_applied = clause['boost_applied']
        reason = clause['adjustment_reason']
        
        print(f"\n{i+1:2d}. {icon} {risk_level:8} (Final: {final_score:.3f}, Raw: {raw_score:.3f})")
        print(f"    📝 Text: {clause['clause_text'][:55]}...")
        
        # Show boost details if applied
        if boost_applied:
            boost_amount = final_score - raw_score
            print(f"    🚀 BOOSTED: +{boost_amount:.3f} ({reason})")
        else:
            print(f"    📋 {reason}")
        
        # Show normalization if extreme values were fixed
        original_score = None
        for orig in test_clauses:
            if orig['clause_number'] == clause['clause_number']:
                original_score = orig['risk_score']
                break
        
        if original_score and (original_score < 0 or original_score > 1):
            print(f"    🔧 NORMALIZED: {original_score} → {raw_score}")
    
    print("\n" + "=" * 65)
    print("✅ Improved Post-Processing Test Complete!")
    
    # Validation checks
    print(f"\n🔍 Validation Results:")
    
    # Check 1: All scores in valid range
    all_scores_valid = all(0.0 <= clause['risk_score'] <= 1.0 for clause in processed)
    print(f"   ✅ All scores in [0,1]: {all_scores_valid}")
    
    # Check 2: Boilerplate detected as Safe
    boilerplate_safe = all(
        clause['risk_level'] == 'Safe' 
        for clause in processed 
        if 'boilerplate' in clause['adjustment_reason'].lower() or 
           'short clause' in clause['adjustment_reason'].lower()
    )
    print(f"   ✅ Boilerplate marked Safe: {boilerplate_safe}")
    
    # Check 3: Icons match risk levels
    icons_correct = all(
        (clause['risk_level'] == 'Safe' and clause['icon'] == '⚪') or
        (clause['risk_level'] == 'Low' and clause['icon'] == '🟢') or  
        (clause['risk_level'] == 'Medium' and clause['icon'] == '🟡') or
        (clause['risk_level'] == 'High' and clause['icon'] == '🔴')
        for clause in processed
    )
    print(f"   ✅ Icons match risk levels: {icons_correct}")
    
    # Check 4: Dangerous clauses boosted
    dangerous_boosted = any(
        clause['boost_applied'] and 'unlimited liability' in clause['adjustment_reason']
        for clause in processed
    )
    print(f"   ✅ Dangerous clauses boosted: {dangerous_boosted}")
    
    # Summary statistics
    risk_counts = {'Safe': 0, 'Low': 0, 'Medium': 0, 'High': 0}
    boost_count = 0
    
    for clause in processed:
        risk_level = clause['risk_level']
        if risk_level in risk_counts:
            risk_counts[risk_level] += 1
        if clause['boost_applied']:
            boost_count += 1
    
    print(f"\n📈 Final Statistics:")
    print(f"   Total Clauses: {len(processed)}")
    print(f"   🔴 High Risk: {risk_counts['High']}")
    print(f"   🟡 Medium Risk: {risk_counts['Medium']}")
    print(f"   🟢 Low Risk: {risk_counts['Low']}") 
    print(f"   ⚪ Safe: {risk_counts['Safe']}")
    print(f"   🚀 Boosted: {boost_count}")

if __name__ == "__main__":
    test_improved_post_processing()
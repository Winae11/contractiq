#!/usr/bin/env python3
"""
Test script to verify enhanced filtering and risk calibration rules
"""

import sys
import os
sys.path.append('/Users/lomasjha/Desktop/ContractIQ')

from app import FileProcessor, EnhancedRiskEngine
import re

def test_enhanced_filtering():
    print("🧪 Testing Enhanced Filtering and Risk Calibration Rules")
    print("=" * 60)
    
    # Initialize components
    file_processor = FileProcessor()
    risk_engine = EnhancedRiskEngine()
    
    # Test clauses covering different scenarios
    test_clauses = [
        # Should be filtered out (formatting artifacts)
        "1.",
        "---",
        "Page 1 of 5",
        "Article IV",
        
        # Should be Safe (boilerplate)
        "This Agreement constitutes the entire agreement between the parties.",
        "Company Name: ABC Corp, Address: 123 Main St",
        "In witness whereof, the parties have executed this Agreement.",
        "If any provision is invalid, severability shall apply.",
        
        # Should be Safe (short with no obligations)
        "Effective Date: January 1, 2024",
        "Party A: John Smith",
        
        # Should be Safe (general category with only party info)
        "The parties to this agreement are ABC Corp and XYZ Inc.",
        
        # Should be forced to High Risk
        "Party may terminate this agreement at any time in its sole discretion without cause.",
        "Contractor shall have unlimited liability for any and all damages.",
        
        # Should be at least Medium Risk
        "This agreement shall continue indefinitely until terminated.",
        "Scope changes may be made orally and shall be binding.",
        
        # Normal risk clauses (should respect thresholds)
        "Payment shall be made within 30 days of invoice date.",
        "Contractor agrees to provide services in accordance with specifications.",
        "Either party may terminate with 30 days written notice.",
    ]
    
    print("\n🔍 Testing Boilerplate Detection:")
    print("-" * 40)
    
    for i, clause in enumerate(test_clauses[:8]):
        is_boilerplate = file_processor.is_boilerplate_clause(clause)
        print(f"{i+1:2d}. {'✅ SAFE' if is_boilerplate else '⚠️  NOT SAFE'}: {clause[:60]}...")
    
    print("\n🎯 Testing Risk Calibration Rules:")
    print("-" * 40)
    
    for i, clause in enumerate(test_clauses[8:]):
        # Simulate risk assessment
        raw_score = 0.5  # Default medium score
        category = risk_engine.categorize_clause(clause)
        
        # Apply contextual rules
        risk_adjustment = risk_engine.apply_contextual_rules(clause, raw_score, category)
        final_score = risk_adjustment['adjusted_score']
        risk_level = risk_engine.categorize_risk_level(final_score, False)
        
        print(f"{i+1:2d}. {risk_level:12} (Score: {final_score:.3f}): {clause[:50]}...")
        if risk_adjustment['rule_applied']:
            print(f"    📋 Rule: {risk_adjustment['rule_applied']}")
            print(f"    💡 Reason: {risk_adjustment['adjustment_reason']}")
    
    print("\n✅ Enhanced filtering test completed!")

if __name__ == "__main__":
    test_enhanced_filtering()
#!/usr/bin/env python3
"""
Comprehensive test of the enhanced ContractIQ post-processing pipeline
Tests the complete flow from clause analysis through post-processing
"""

import sys
import os
sys.path.append('/Users/lomasjha/Desktop/ContractIQ')

from app import EnhancedRiskEngine, FileProcessor, post_process_risk_predictions

def test_complete_pipeline():
    print("🧪 Testing Complete Enhanced ContractIQ Pipeline")
    print("=" * 60)
    
    # Initialize components
    file_processor = FileProcessor()
    risk_engine = EnhancedRiskEngine()
    
    # Sample contract text with various clause types
    contract_text = """
    AGREEMENT
    
    1. Company Information
    ABC Corporation, a Delaware corporation with its principal place of business at 123 Main Street, Anytown, State 12345.
    
    2. Unlimited Liability Clause
    Contractor shall have unlimited liability for any and all damages, losses, costs, and expenses arising from or relating to this Agreement.
    
    3. Sole Discretion Termination
    Company may terminate this Agreement at any time in its sole discretion without cause and without prior notice.
    
    4. Payment Terms
    Payment shall be made within thirty (30) days of receipt of invoice.
    
    5. Entire Agreement
    This Agreement constitutes the entire agreement between the parties and supersedes all prior negotiations, representations, or agreements.
    
    6. Severability
    If any provision of this Agreement is held to be invalid or unenforceable, the remainder of this Agreement shall remain in full force and effect.
    
    7. Effective Date
    January 1, 2024
    
    8. Signature Page
    IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first written above.
    """
    
    print("\n🔍 Step 1: Clause Extraction")
    print("-" * 40)
    
    # Step 1: Extract clauses using enhanced file processor
    clauses = file_processor.split_into_clauses(contract_text)
    print(f"Extracted {len(clauses)} clauses from contract")
    
    for i, clause_data in enumerate(clauses[:5]):  # Show first 5
        clause_text = clause_data['clause_text']
        is_boilerplate = clause_data['is_boilerplate']
        print(f"{i+1}. {'🛡️ BOILERPLATE' if is_boilerplate else '📄 STANDARD'}: {clause_text[:60]}...")
    
    print("\n🎯 Step 2: Risk Assessment")
    print("-" * 40)
    
    # Step 2: Perform risk assessment 
    raw_assessments = risk_engine.assess_contract(clauses)
    print(f"Risk assessment completed for {len(raw_assessments)} clauses")
    
    for assessment in raw_assessments[:5]:  # Show first 5
        print(f"   {assessment['risk_level']:12} (Score: {assessment['risk_score']:.3f}): {assessment['clause_text'][:50]}...")
    
    print("\n🔧 Step 3: Post-Processing")
    print("-" * 40)
    
    # Step 3: Apply post-processing
    final_assessments = post_process_risk_predictions(raw_assessments)
    print(f"Post-processing completed for {len(final_assessments)} clauses")
    
    print("\n📊 Final Results (Sorted by Risk):")
    print("-" * 40)
    
    for i, assessment in enumerate(final_assessments):
        raw_score = assessment.get('raw_risk_score', assessment['risk_score'])
        final_score = assessment['risk_score']
        risk_level = assessment['risk_level']
        boost_applied = assessment.get('boost_applied', False)
        reason = assessment.get('post_process_reason', 'Standard assessment')
        
        print(f"\n{i+1:2d}. {risk_level:12} (Final: {final_score:.3f}, Raw: {raw_score:.3f})")
        print(f"    📝 Text: {assessment['clause_text'][:60]}...")
        print(f"    {'🚀 BOOSTED' if boost_applied else '📋 STANDARD'}: {reason}")
        
        if boost_applied:
            boost_amount = final_score - raw_score
            print(f"    ⬆️  Boost: +{boost_amount:.3f}")
    
    print("\n" + "=" * 60)
    print("✅ Complete Enhanced Pipeline Test Successful!")
    
    # Summary statistics
    risk_counts = {'Safe': 0, 'Low': 0, 'Medium': 0, 'High': 0}
    boost_count = 0
    
    for assessment in final_assessments:
        risk_level = assessment['risk_level']
        if risk_level in risk_counts:
            risk_counts[risk_level] += 1
        if assessment.get('boost_applied', False):
            boost_count += 1
    
    print(f"\n📈 Summary Statistics:")
    print(f"   Total Clauses: {len(final_assessments)}")
    print(f"   High Risk: {risk_counts['High']}")
    print(f"   Medium Risk: {risk_counts['Medium']}")  
    print(f"   Low Risk: {risk_counts['Low']}")
    print(f"   Safe: {risk_counts['Safe']}")
    print(f"   Boosted Clauses: {boost_count}")

if __name__ == "__main__":
    test_complete_pipeline()
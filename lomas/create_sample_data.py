"""
Create Sample Training Data for ContractIQ
Generates realistic contract clauses with risk scores
"""

import pandas as pd
import os

def create_sample_training_data():
    """Create comprehensive sample training data"""
    
    print("📝 Creating sample training data...")
    
    # Sample contract clauses with risk scores (0.0 = low risk, 1.0 = high risk)
    sample_data = {
        'clause_text': [
            # High Risk Clauses (0.7-1.0)
            "The Contractor shall be liable for unlimited damages, including consequential, incidental, and punitive damages arising from any breach of this agreement.",
            "This agreement may be terminated immediately by either party without notice for any reason or no reason at all.",
            "The Contractor shall indemnify and hold harmless the Company from all claims, damages, and expenses of any kind whatsoever.",
            "Any breach of this agreement shall result in immediate termination and payment of liquidated damages equal to 50% of the total contract value.",
            "The Company reserves the right to change the scope of work at any time without additional compensation to the Contractor.",
            "All intellectual property created under this agreement, including derivative works, shall be the exclusive property of the Company.",
            "The Contractor waives all rights to claim additional compensation for any unforeseen circumstances or changes in project requirements.",
            "This agreement shall automatically renew for successive one-year terms unless terminated, with automatic fee increases of 15% annually.",
            
            # Medium Risk Clauses (0.4-0.7)
            "The Contractor's liability shall be limited to the amount paid under this agreement in the twelve months preceding the claim.",
            "Either party may terminate this agreement with thirty (30) days written notice to the other party.",
            "The Contractor agrees to maintain confidentiality of all proprietary information for a period of three (3) years after termination.",
            "Payment shall be made within forty-five (45) days of receipt of properly submitted invoices with required documentation.",
            "Any disputes arising under this agreement shall be resolved through binding arbitration in accordance with commercial arbitration rules.",
            "The Contractor shall carry professional liability insurance with minimum coverage of $1,000,000 per occurrence.",
            "This agreement shall be governed by and construed in accordance with the laws of the State of Delaware.",
            "The Company may assign this agreement to any affiliate or successor entity with written notice to the Contractor.",
            
            # Medium-Low Risk Clauses (0.2-0.4)
            "Payment terms are net thirty (30) days from invoice date, with 2% early payment discount if paid within ten (10) days.",
            "This agreement may be terminated by either party with ninety (90) days written notice.",
            "The parties agree to maintain the confidentiality of proprietary information disclosed during the term of this agreement.",
            "Any modifications to this agreement must be in writing and signed by both parties.",
            "The Contractor shall provide monthly progress reports detailing work completed and upcoming milestones.",
            "This agreement shall commence on the effective date and continue for an initial term of one (1) year.",
            "The parties acknowledge that time is of the essence in the performance of their respective obligations.",
            "Each party represents that it has the authority to enter into this agreement and perform its obligations hereunder.",
            
            # Low Risk Clauses (0.0-0.2)
            "This agreement constitutes the entire agreement between the parties and supersedes all prior negotiations and agreements.",
            "The parties agree to cooperate in good faith to resolve any disputes that may arise under this agreement.",
            "All notices required under this agreement shall be in writing and delivered to the addresses specified herein.",
            "This agreement may be executed in counterparts, each of which shall be deemed an original.",
            "The invalidity of any provision of this agreement shall not affect the validity of the remaining provisions.",
            "This agreement shall be binding upon and inure to the benefit of the parties and their respective successors and assigns.",
            "The parties acknowledge that they have read and understood the terms and conditions of this agreement.",
            "This agreement shall be deemed to have been drafted jointly by the parties, and no presumption shall arise favoring either party.",
            "The headings in this agreement are for convenience only and shall not affect the interpretation of any provision.",
            "Any waiver of a breach of this agreement must be in writing and shall not constitute a waiver of any other breach."
        ],
        
        'risk_score': [
            # High Risk Scores (0.7-1.0)
            0.95, 0.85, 0.80, 0.90, 0.88, 0.75, 0.92, 0.78,
            # Medium Risk Scores (0.4-0.7)
            0.45, 0.50, 0.40, 0.55, 0.60, 0.48, 0.42, 0.52,
            # Medium-Low Risk Scores (0.2-0.4)
            0.25, 0.30, 0.35, 0.28, 0.32, 0.25, 0.38, 0.30,
            # Low Risk Scores (0.0-0.2)
            0.10, 0.15, 0.12, 0.08, 0.18, 0.14, 0.16, 0.10, 0.12, 0.15
        ],
        
        'category': [
            # Categories for high risk
            'liability', 'termination', 'indemnification', 'payment', 'scope_change', 
            'intellectual_property', 'compensation', 'auto_renewal',
            # Categories for medium risk
            'liability', 'termination', 'confidentiality', 'payment', 'dispute_resolution',
            'insurance', 'governing_law', 'assignment',
            # Categories for medium-low risk
            'payment', 'termination', 'confidentiality', 'modification', 
            'reporting', 'term', 'performance', 'authority',
            # Categories for low risk
            'general', 'dispute_resolution', 'notices', 'execution', 
            'severability', 'succession', 'acknowledgment', 'interpretation', 'formatting', 'waiver'
        ]
    }
    
    # Create DataFrame
    df = pd.DataFrame(sample_data)
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Save to Excel file
    excel_file = 'data/legal_contracts_training.xlsx'
    df.to_excel(excel_file, index=False)
    
    print(f"✅ Sample data created: {excel_file}")
    print(f"📊 Total clauses: {len(df)}")
    print(f"📈 Risk distribution:")
    
    # Show risk distribution
    high_risk = len(df[df['risk_score'] >= 0.7])
    medium_risk = len(df[(df['risk_score'] >= 0.4) & (df['risk_score'] < 0.7)])
    low_risk = len(df[df['risk_score'] < 0.4])
    
    print(f"  🔴 High Risk (0.7-1.0): {high_risk} clauses")
    print(f"  🟡 Medium Risk (0.4-0.7): {medium_risk} clauses")
    print(f"  🟢 Low Risk (0.0-0.4): {low_risk} clauses")
    
    # Show category distribution
    print(f"\n📋 Categories:")
    category_counts = df['category'].value_counts()
    for category, count in category_counts.items():
        print(f"  - {category}: {count}")
    
    # Create a more detailed training file with additional examples
    extended_data = create_extended_training_data()
    extended_df = pd.DataFrame(extended_data)
    
    extended_file = 'data/extended_legal_contracts.xlsx'
    extended_df.to_excel(extended_file, index=False)
    
    print(f"\n✅ Extended training data created: {extended_file}")
    print(f"📊 Extended dataset: {len(extended_df)} clauses")
    
    return excel_file, extended_file

def create_extended_training_data():
    """Create additional training examples for better model performance"""
    
    extended_clauses = {
        'clause_text': [
            # Additional liability clauses
            "Contractor's total liability shall not exceed the fees paid in the preceding 12 months.",
            "Neither party shall be liable for indirect, special, or consequential damages.",
            "Company's sole remedy for breach shall be termination of this agreement.",
            "Contractor shall maintain errors and omissions insurance of at least $2 million.",
            
            # Additional termination clauses
            "This agreement may be terminated for cause with 15 days written notice and opportunity to cure.",
            "Termination shall not affect rights and obligations that accrued prior to termination.",
            "Upon termination, all materials shall be returned within 10 business days.",
            
            # Additional payment clauses
            "Late payments shall incur interest at 1.5% per month.",
            "All expenses must be pre-approved in writing by Company.",
            "Contractor may suspend work for non-payment exceeding 60 days.",
            
            # Additional confidentiality clauses
            "Confidential information excludes publicly available information.",
            "Receiving party shall use same care as for its own confidential information.",
            "Confidentiality obligations survive termination for 5 years.",
            
            # Additional intellectual property clauses
            "Each party retains ownership of its pre-existing intellectual property.",
            "Work product developed jointly shall be co-owned by both parties.",
            "Contractor grants Company a non-exclusive license to use deliverables.",
            
            # Force majeure clauses
            "Performance shall be excused due to acts of God, war, or government action.",
            "Party affected by force majeure shall promptly notify the other party.",
            "Force majeure shall not excuse payment obligations.",
        ],
        
        'risk_score': [
            # Liability scores
            0.40, 0.20, 0.35, 0.25,
            # Termination scores  
            0.50, 0.30, 0.35,
            # Payment scores
            0.45, 0.40, 0.60,
            # Confidentiality scores
            0.15, 0.20, 0.25,
            # IP scores
            0.30, 0.45, 0.35,
            # Force majeure scores
            0.20, 0.15, 0.25
        ],
        
        'category': [
            'liability', 'liability', 'liability', 'insurance',
            'termination', 'termination', 'termination',
            'payment', 'payment', 'payment',
            'confidentiality', 'confidentiality', 'confidentiality',
            'intellectual_property', 'intellectual_property', 'intellectual_property',
            'force_majeure', 'force_majeure', 'force_majeure'
        ]
    }
    
    return extended_clauses

if __name__ == "__main__":
    print("🚀 ContractIQ Sample Data Creator")
    print("=" * 40)
    
    basic_file, extended_file = create_sample_training_data()
    
    print(f"\n📁 Files created:")
    print(f"  1. {basic_file} - Basic training data (40 clauses)")
    print(f"  2. {extended_file} - Extended training data (59 clauses)")
    print(f"\n💡 Use either file for training:")
    print(f"  python train_model.py --custom_data_path {basic_file}")
    print(f"  python train_model.py --custom_data_path {extended_file}")
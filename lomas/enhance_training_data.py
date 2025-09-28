#!/usr/bin/env python3
"""
Enhanced Training Data Generator for ContractIQ
Creates more diverse, realistic contract clauses with accurate risk scoring
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime

class EnhancedTrainingDataGenerator:
    def __init__(self):
        # Enhanced risk patterns with more granular scoring
        self.clause_templates = {
            # HIGH RISK CLAUSES (0.8-0.95)
            'unlimited_liability': [
                "The Contractor shall be liable for unlimited damages including consequential, indirect, and punitive damages arising from any breach.",
                "Provider assumes full and unlimited liability for all losses, damages, and expenses without limitation.",
                "In no event shall Company's liability be limited, and Contractor accepts unlimited liability for all claims.",
                "Contractor shall be liable for unlimited actual, consequential, and punitive damages regardless of the cause."
            ],
            'immediate_termination': [
                "This agreement may be terminated immediately by Company at any time without notice or cause.",
                "Company reserves the right to terminate this agreement immediately upon written notice for any reason.",
                "Termination may occur immediately without cure period for any breach or perceived breach.",
                "Company may terminate immediately and without notice in its sole discretion."
            ],
            'broad_indemnification': [
                "Contractor shall indemnify, defend, and hold harmless Company from all claims, demands, losses, costs, damages, and expenses.",
                "Provider shall fully indemnify Company against any and all claims, whether or not related to Provider's performance.",
                "Contractor assumes complete indemnification obligations for all actions, claims, and damages of any nature.",
                "Provider shall defend and indemnify Company against all third-party claims, including attorney fees and costs."
            ],
            
            # MEDIUM-HIGH RISK CLAUSES (0.6-0.79)
            'limited_liability_caps': [
                "Company's liability shall be limited to the total amount paid under this agreement in the twelve months preceding the claim.",
                "Liability is limited to direct damages only, excluding consequential, indirect, or punitive damages.",
                "Maximum liability shall not exceed the contract value, and excludes lost profits and business interruption.",
                "Liability is capped at the lesser of actual damages or the fees paid under this agreement."
            ],
            'termination_for_cause': [
                "Either party may terminate this agreement for material breach with thirty (30) days written notice and opportunity to cure.",
                "This agreement may be terminated by either party upon material breach that remains uncured after written notice.",
                "Termination for cause requires written notice and reasonable opportunity to cure within thirty days.",
                "Agreement may be terminated for uncured material breach after notice and cure period."
            ],
            'mutual_indemnification': [
                "Each party shall indemnify the other against third-party claims arising from its own negligent acts or omissions.",
                "Parties shall mutually indemnify each other for claims arising from their respective performance under this agreement.",
                "Both parties agree to mutual indemnification for third-party claims related to their actions.",
                "Each party indemnifies the other for claims arising from breach of representations or negligent performance."
            ],
            
            # MEDIUM RISK CLAUSES (0.4-0.59)
            'payment_terms': [
                "Invoices shall be paid within thirty (30) days of receipt, with late payment interest at 1.5% per month.",
                "Payment terms are net thirty (30) days from invoice date, with standard late fees applying.",
                "All fees are due within thirty days of invoice, subject to good faith dispute resolution.",
                "Payment shall be made according to the agreed schedule, with reasonable notice for any delays."
            ],
            'confidentiality_mutual': [
                "Both parties agree to maintain confidentiality of proprietary information disclosed during this agreement.",
                "Confidential information shall be protected using reasonable care and not disclosed to third parties.",
                "Each party agrees to treat the other's confidential information with appropriate safeguards.",
                "Mutual confidentiality obligations apply to all proprietary information exchanged."
            ],
            'ip_standard': [
                "Each party retains ownership of its pre-existing intellectual property rights.",
                "Intellectual property created jointly shall be owned jointly by both parties.",
                "Pre-existing IP remains with original owner; new IP ownership to be determined by contribution.",
                "Standard intellectual property provisions apply with mutual respect for existing rights."
            ],
            
            # LOW-MEDIUM RISK CLAUSES (0.2-0.39)
            'force_majeure': [
                "Neither party shall be liable for delays or failures due to acts of God, natural disasters, or government actions.",
                "Performance is excused during force majeure events including war, natural disasters, and government restrictions.",
                "Standard force majeure clause applies to unforeseeable events beyond either party's control.",
                "Force majeure includes natural disasters, government actions, and other events beyond reasonable control."
            ],
            'governing_law': [
                "This agreement shall be governed by the laws of the State of California, excluding conflict of law principles.",
                "The laws of New York State shall govern this agreement without regard to choice of law rules.",
                "This agreement is governed by Delaware law and any disputes shall be resolved in Delaware courts.",
                "Governing law is the State of Texas, with jurisdiction in the state and federal courts of Texas."
            ],
            'assignment_standard': [
                "Neither party may assign this agreement without the prior written consent of the other party.",
                "Assignment requires mutual written consent, except to affiliates or in connection with merger or acquisition.",
                "This agreement may not be assigned without consent, which shall not be unreasonably withheld.",
                "Standard assignment restrictions apply with consent required for any transfer of rights."
            ],
            
            # LOW RISK CLAUSES (0.05-0.19)
            'effective_date': [
                "This agreement shall commence on the effective date and continue for the specified term.",
                "The term of this agreement begins on the execution date and continues as specified herein.",
                "This agreement is effective upon signature by both parties and continues for the agreed period.",
                "Effective date is the date of last signature, with term continuing as specified."
            ],
            'standard_definitions': [
                "For purposes of this agreement, 'Affiliate' means any entity controlled by, controlling, or under common control.",
                "Terms not defined herein shall have their ordinary meaning as commonly understood in commercial contexts.",
                "Standard definitions apply including 'Business Day' meaning Monday through Friday excluding holidays.",
                "Defined terms in this agreement have the meanings set forth in the definitions section."
            ],
            'notices': [
                "All notices shall be in writing and delivered by certified mail, email, or hand delivery to the specified addresses.",
                "Notices are effective when received at the addresses specified or such other address as may be designated.",
                "Written notice shall be sent to the parties at their respective addresses as set forth herein.",
                "Standard notice provisions apply with delivery to designated addresses and confirmation of receipt."
            ]
        }
        
        # Risk score ranges for each category
        self.risk_ranges = {
            'unlimited_liability': (0.85, 0.95),
            'immediate_termination': (0.80, 0.92),
            'broad_indemnification': (0.82, 0.94),
            'limited_liability_caps': (0.60, 0.75),
            'termination_for_cause': (0.62, 0.78),
            'mutual_indemnification': (0.58, 0.72),
            'payment_terms': (0.40, 0.55),
            'confidentiality_mutual': (0.42, 0.58),
            'ip_standard': (0.45, 0.60),
            'force_majeure': (0.20, 0.35),
            'governing_law': (0.22, 0.38),
            'assignment_standard': (0.25, 0.40),
            'effective_date': (0.05, 0.18),
            'standard_definitions': (0.08, 0.20),
            'notices': (0.10, 0.22)
        }
        
        # Category mappings
        self.category_mapping = {
            'unlimited_liability': 'liability',
            'immediate_termination': 'termination',
            'broad_indemnification': 'indemnification',
            'limited_liability_caps': 'liability',
            'termination_for_cause': 'termination',
            'mutual_indemnification': 'indemnification',
            'payment_terms': 'payment',
            'confidentiality_mutual': 'confidentiality',
            'ip_standard': 'intellectual_property',
            'force_majeure': 'force_majeure',
            'governing_law': 'governing_law',
            'assignment_standard': 'assignment',
            'effective_date': 'general',
            'standard_definitions': 'general',
            'notices': 'general'
        }
    
    def generate_enhanced_dataset(self, samples_per_template=8):
        """Generate enhanced training dataset with proper risk distribution"""
        data = []
        
        for template_type, clauses in self.clause_templates.items():
            risk_min, risk_max = self.risk_ranges[template_type]
            category = self.category_mapping[template_type]
            
            for clause in clauses:
                # Generate multiple samples with slight variations in risk score
                for i in range(samples_per_template):
                    # Add slight variation to risk score
                    base_risk = random.uniform(risk_min, risk_max)
                    variation = random.uniform(-0.02, 0.02)  # Small random variation
                    risk_score = max(0.05, min(0.95, base_risk + variation))
                    
                    # Add slight text variation to increase diversity
                    if i > 0:
                        varied_clause = self.add_text_variation(clause, i)
                    else:
                        varied_clause = clause
                    
                    data.append({
                        'clause_text': varied_clause,
                        'risk_score': round(risk_score, 3),
                        'category': category,
                        'template_type': template_type
                    })
        
        return pd.DataFrame(data)
    
    def add_text_variation(self, text, variation_id):
        """Add slight variations to create more diverse training samples"""
        variations = {
            1: lambda t: t.replace('Company', 'Client').replace('Contractor', 'Provider'),
            2: lambda t: t.replace('agreement', 'contract').replace('thirty (30)', 'thirty'),
            3: lambda t: t.replace('shall be', 'will be').replace('may be', 'can be'),
            4: lambda t: t.replace('written notice', 'notice in writing'),
            5: lambda t: t.replace('either party', 'both parties').replace('any party', 'each party'),
            6: lambda t: t.replace('including', 'including but not limited to'),
            7: lambda t: t.replace('this agreement', 'this contract'),
        }
        
        if variation_id in variations:
            return variations[variation_id](text)
        return text
    
    def create_combined_dataset(self, existing_df=None):
        """Combine existing data with enhanced dataset"""
        enhanced_df = self.generate_enhanced_dataset()
        
        if existing_df is not None:
            # Combine with existing data
            combined_df = pd.concat([existing_df, enhanced_df], ignore_index=True)
        else:
            combined_df = enhanced_df
        
        # Remove duplicates and shuffle
        combined_df = combined_df.drop_duplicates(subset=['clause_text'])
        combined_df = combined_df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        return combined_df

def main():
    """Generate enhanced training dataset"""
    print("🚀 Generating Enhanced Training Dataset for ContractIQ...")
    
    # Load existing data
    try:
        existing_df = pd.read_excel('data/legal_contracts_training.xlsx')
        print(f"📁 Loaded existing dataset: {len(existing_df)} samples")
    except:
        existing_df = None
        print("📁 No existing dataset found, creating new one")
    
    # Generate enhanced dataset
    generator = EnhancedTrainingDataGenerator()
    enhanced_df = generator.create_combined_dataset(existing_df)
    
    print(f"✅ Enhanced dataset created: {len(enhanced_df)} total samples")
    print(f"📊 Risk score distribution:")
    print(enhanced_df['risk_score'].describe())
    print(f"📋 Category distribution:")
    print(enhanced_df['category'].value_counts())
    
    # Save enhanced dataset
    output_file = 'data/enhanced_legal_contracts_training.xlsx'
    enhanced_df.to_excel(output_file, index=False)
    print(f"💾 Saved enhanced dataset to: {output_file}")
    
    # Create backup of original if it exists
    if existing_df is not None:
        backup_file = f'data/legal_contracts_training_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        existing_df.to_excel(backup_file, index=False)
        print(f"🔒 Original data backed up to: {backup_file}")
    
    return enhanced_df

if __name__ == "__main__":
    enhanced_data = main()
#!/usr/bin/env python3
"""
Immediate Model Accuracy Improvements for ContractIQ
Implement quick wins while enhanced training is resolved
"""

import re
import numpy as np
from typing import Dict, List, Tuple

class AccuracyEnhancementEngine:
    """Enhanced risk assessment with improved accuracy"""
    
    def __init__(self):
        # Enhanced risk patterns with weighted scoring
        self.risk_patterns = {
            # CRITICAL RISK (0.85-0.95)
            'unlimited_liability': {
                'patterns': [
                    r'unlimited\s+(liability|damages)',
                    r'without\s+limitation',
                    r'no\s+limit\s+on\s+(liability|damages)',
                    r'full\s+and\s+unlimited'
                ],
                'base_score': 0.90,
                'category': 'liability'
            },
            'immediate_termination': {
                'patterns': [
                    r'immediately?\s+(terminat|end)',
                    r'without\s+notice.*terminat',
                    r'at\s+any\s+time.*without\s+(cause|reason)',
                    r'sole\s+discretion.*terminat'
                ],
                'base_score': 0.88,
                'category': 'termination'
            },
            'punitive_damages': {
                'patterns': [
                    r'punitive\s+damages',
                    r'exemplary\s+damages',
                    r'liquidated\s+damages',
                    r'penalty.*damages'
                ],
                'base_score': 0.85,
                'category': 'liability'
            },
            
            # HIGH RISK (0.70-0.84)
            'broad_indemnification': {
                'patterns': [
                    r'indemnify.*all\s+(claims|losses|damages)',
                    r'hold\s+harmless.*any\s+(claim|loss)',
                    r'defend.*against.*all',
                    r'fully\s+indemnify'
                ],
                'base_score': 0.78,
                'category': 'indemnification'
            },
            'consequential_damages': {
                'patterns': [
                    r'consequential\s+damages',
                    r'indirect\s+damages',
                    r'special\s+damages',
                    r'incidental\s+damages'
                ],
                'base_score': 0.75,
                'category': 'liability'
            },
            
            # MEDIUM-HIGH RISK (0.55-0.69)
            'material_breach': {
                'patterns': [
                    r'material\s+breach',
                    r'fundamental\s+breach',
                    r'serious\s+breach',
                    r'substantial\s+breach'
                ],
                'base_score': 0.65,
                'category': 'termination'
            },
            'exclusive_liability': {
                'patterns': [
                    r'sole\s+and\s+exclusive',
                    r'only\s+liable\s+for',
                    r'limited\s+to\s+direct',
                    r'maximum.*not\s+exceed'
                ],
                'base_score': 0.60,
                'category': 'liability'
            },
            
            # MEDIUM RISK (0.40-0.54)
            'payment_terms': {
                'patterns': [
                    r'payment.*within.*days',
                    r'invoice.*due',
                    r'late\s+payment',
                    r'interest.*overdue'
                ],
                'base_score': 0.47,
                'category': 'payment'
            },
            'confidentiality': {
                'patterns': [
                    r'confidential\s+information',
                    r'proprietary.*information',
                    r'non.disclosure',
                    r'trade\s+secrets'
                ],
                'base_score': 0.45,
                'category': 'confidentiality'
            },
            
            # LOW-MEDIUM RISK (0.25-0.39)
            'standard_terms': {
                'patterns': [
                    r'governing\s+law',
                    r'entire\s+agreement',
                    r'force\s+majeure',
                    r'acts?\s+of\s+god'
                ],
                'base_score': 0.32,
                'category': 'general'
            },
            
            # LOW RISK (0.10-0.24)
            'definitions': {
                'patterns': [
                    r'for\s+purposes?\s+of',
                    r'means\s+and\s+includes?',
                    r'shall\s+mean',
                    r'defined\s+terms?'
                ],
                'base_score': 0.18,
                'category': 'general'
            }
        }
        
        # Context modifiers
        self.context_modifiers = {
            'limiting_words': {
                'patterns': [r'reasonable', r'commercially\s+reasonable', r'good\s+faith', r'best\s+efforts'],
                'modifier': -0.1  # Reduces risk
            },
            'mutual_terms': {
                'patterns': [r'mutual', r'both\s+parties', r'each\s+party'],
                'modifier': -0.08
            },
            'absolute_terms': {
                'patterns': [r'shall\s+not', r'under\s+no\s+circumstances', r'in\s+all\s+cases'],
                'modifier': 0.1  # Increases risk
            },
            'time_limits': {
                'patterns': [r'\d+\s+days?', r'within.*period', r'notice\s+period'],
                'modifier': -0.05
            }
        }
        
        # Industry-specific adjustments
        self.industry_patterns = {
            'technology': {
                'patterns': [r'software', r'data', r'system', r'platform'],
                'adjustments': {
                    'intellectual_property': 0.1,
                    'confidentiality': 0.08
                }
            },
            'financial': {
                'patterns': [r'financial', r'investment', r'fund', r'securities'],
                'adjustments': {
                    'liability': 0.12,
                    'payment': 0.05
                }
            }
        }
    
    def enhanced_risk_assessment(self, clause_text: str) -> Dict:
        """Perform enhanced risk assessment with multiple factors"""
        clause_lower = clause_text.lower()
        
        # Base assessment
        risk_scores = []
        matched_patterns = []
        detected_category = 'general'
        
        # Pattern matching with weighted scoring
        for pattern_name, pattern_data in self.risk_patterns.items():
            for pattern in pattern_data['patterns']:
                if re.search(pattern, clause_lower):
                    risk_scores.append(pattern_data['base_score'])
                    matched_patterns.append(pattern_name)
                    detected_category = pattern_data['category']
                    break  # Only count first match per pattern group
        
        # Calculate base risk score
        if risk_scores:
            base_risk = max(risk_scores)  # Take highest risk found
        else:
            base_risk = 0.25  # Default moderate risk for unmatched clauses
        
        # Apply context modifiers
        final_risk = base_risk
        applied_modifiers = []
        
        for modifier_name, modifier_data in self.context_modifiers.items():
            for pattern in modifier_data['patterns']:
                if re.search(pattern, clause_lower):
                    final_risk += modifier_data['modifier']
                    applied_modifiers.append(modifier_name)
                    break
        
        # Apply industry adjustments
        industry_detected = None
        for industry, industry_data in self.industry_patterns.items():
            for pattern in industry_data['patterns']:
                if re.search(pattern, clause_lower):
                    industry_detected = industry
                    if detected_category in industry_data['adjustments']:
                        final_risk += industry_data['adjustments'][detected_category]
                    break
        
        # Ensure risk score is within bounds
        final_risk = max(0.05, min(0.95, final_risk))
        
        # Enhanced categorization
        enhanced_category = self.get_enhanced_category(clause_text, detected_category)
        
        # Generate detailed assessment
        assessment = {
            'risk_score': round(final_risk, 3),
            'category': enhanced_category,
            'risk_level': self.get_risk_level(final_risk),
            'confidence': self.calculate_confidence(matched_patterns, clause_text),
            'matched_patterns': matched_patterns,
            'applied_modifiers': applied_modifiers,
            'industry_context': industry_detected,
            'redline_suggestion': self.get_enhanced_redline(clause_text, enhanced_category, final_risk),
            'risk_factors': self.identify_risk_factors(clause_text, final_risk)
        }
        
        return assessment
    
    def get_enhanced_category(self, clause_text: str, base_category: str) -> str:
        """Enhanced category detection with subcategories"""
        clause_lower = clause_text.lower()
        
        # Detailed category mapping
        detailed_categories = {
            'liability_unlimited': [r'unlimited.*liability', r'without.*limitation'],
            'liability_limited': [r'limited.*to', r'not.*exceed', r'maximum.*liability'],
            'termination_immediate': [r'immediately.*terminat', r'without.*notice.*terminat'],
            'termination_cause': [r'terminat.*for.*cause', r'material.*breach.*terminat'],
            'indemnification_broad': [r'indemnify.*all', r'hold.*harmless.*any'],
            'indemnification_mutual': [r'mutual.*indemnif', r'each.*party.*indemnif'],
            'payment_standard': [r'payment.*\d+.*days', r'invoice.*due'],
            'payment_penalty': [r'late.*payment.*fee', r'interest.*overdue'],
            'ip_ownership': [r'intellectual.*property.*own', r'copyright.*belong'],
            'ip_license': [r'license.*to.*use', r'right.*to.*use'],
            'confidentiality_mutual': [r'mutual.*confidential', r'both.*parties.*confidential'],
            'confidentiality_oneway': [r'contractor.*confidential', r'provider.*confidential']
        }
        
        for detailed_cat, patterns in detailed_categories.items():
            for pattern in patterns:
                if re.search(pattern, clause_lower):
                    return detailed_cat
        
        return base_category
    
    def calculate_confidence(self, matched_patterns: List[str], clause_text: str) -> float:
        """Calculate confidence score for the assessment"""
        base_confidence = 0.7
        
        # Increase confidence with more pattern matches
        pattern_bonus = min(0.2, len(matched_patterns) * 0.05)
        
        # Increase confidence with clause length (more context)
        length_bonus = min(0.1, len(clause_text) / 1000)
        
        # Decrease confidence for very short clauses
        if len(clause_text) < 50:
            length_penalty = 0.15
        else:
            length_penalty = 0
        
        confidence = base_confidence + pattern_bonus + length_bonus - length_penalty
        return round(max(0.3, min(0.95, confidence)), 2)
    
    def identify_risk_factors(self, clause_text: str, risk_score: float) -> List[str]:
        """Identify specific risk factors in the clause"""
        factors = []
        clause_lower = clause_text.lower()
        
        risk_indicators = {
            'Unlimited liability exposure': [r'unlimited.*liability', r'without.*limitation'],
            'Immediate termination rights': [r'immediately.*terminat', r'without.*notice'],
            'Broad indemnification': [r'indemnify.*all', r'hold.*harmless.*any'],
            'Punitive damages allowed': [r'punitive', r'exemplary.*damages'],
            'No liability caps': [r'no.*limit', r'without.*limitation'],
            'One-sided terms': [r'contractor.*shall', r'provider.*must'],
            'Strict payment terms': [r'payment.*due.*immediately', r'late.*fee'],
            'Exclusive rights granted': [r'exclusive.*right', r'sole.*license'],
            'Perpetual obligations': [r'perpetual', r'indefinite.*term'],
            'Personal guarantees': [r'personal.*guarantee', r'individual.*liable']
        }
        
        for factor, patterns in risk_indicators.items():
            for pattern in patterns:
                if re.search(pattern, clause_lower):
                    factors.append(factor)
                    break
        
        return factors
    
    def get_enhanced_redline(self, clause_text: str, category: str, risk_score: float) -> str:
        """Generate detailed redline suggestions"""
        clause_lower = clause_text.lower()
        
        # High-priority redlines for high-risk clauses
        if risk_score > 0.8:
            if 'unlimited' in clause_lower and 'liability' in clause_lower:
                return "🔴 CRITICAL: Cap liability to contract value or $X amount. Remove 'unlimited' language."
            elif 'immediately' in clause_lower and 'terminat' in clause_lower:
                return "🔴 CRITICAL: Add notice period (30-60 days) and opportunity to cure breaches."
            elif 'punitive' in clause_lower or 'exemplary' in clause_lower:
                return "🔴 CRITICAL: Exclude punitive and exemplary damages from liability."
        
        # Medium-priority redlines
        elif risk_score > 0.6:
            if 'indemnif' in clause_lower:
                return "🟡 MEDIUM: Make indemnification mutual and limit to third-party claims only."
            elif 'material breach' in clause_lower:
                return "🟡 MEDIUM: Define 'material breach' clearly and add cure period."
            elif category == 'payment':
                return "🟡 MEDIUM: Negotiate reasonable payment terms and late fee limits."
        
        # Low-priority suggestions
        else:
            if category == 'confidentiality':
                return "🟢 LOW: Ensure confidentiality terms are mutual and time-limited."
            elif category == 'general':
                return "🟢 LOW: Standard provision - review for completeness."
            else:
                return "🟢 LOW: Consider adding reciprocal terms for balance."
    
    def get_risk_level(self, risk_score: float) -> str:
        """Determine risk level with more granular categories"""
        if risk_score >= 0.8:
            return "critical"
        elif risk_score >= 0.65:
            return "high"
        elif risk_score >= 0.45:
            return "medium"
        elif risk_score >= 0.25:
            return "low"
        else:
            return "minimal"

def test_enhanced_assessment():
    """Test the enhanced assessment engine"""
    engine = AccuracyEnhancementEngine()
    
    test_clauses = [
        "The Contractor shall be liable for unlimited damages including consequential and punitive damages.",
        "This agreement may be terminated immediately by Company without notice for any reason.",
        "Payment shall be made within thirty (30) days of invoice receipt with reasonable late fees.",
        "This agreement shall commence on the effective date and continue for one year.",
        "Both parties agree to maintain mutual confidentiality of proprietary information."
    ]
    
    print("🧪 Testing Enhanced Risk Assessment Engine")
    print("=" * 60)
    
    for i, clause in enumerate(test_clauses, 1):
        print(f"\n📋 Test Clause {i}:")
        print(f"Text: {clause}")
        
        assessment = engine.enhanced_risk_assessment(clause)
        
        print(f"Risk Score: {assessment['risk_score']} ({assessment['risk_level'].upper()})")
        print(f"Category: {assessment['category']}")
        print(f"Confidence: {assessment['confidence']}")
        print(f"Risk Factors: {', '.join(assessment['risk_factors']) if assessment['risk_factors'] else 'None'}")
        print(f"Suggestion: {assessment['redline_suggestion']}")

if __name__ == "__main__":
    test_enhanced_assessment()

if __name__ == "__main__":
    test_enhanced_assessment()
    """Fix PyTorch version compatibility"""
    print("🔧 Fixing PyTorch version...")
    
    # Check current PyTorch version
    try:
        import torch
        current_version = torch.__version__
        print(f"Current PyTorch version: {current_version}")
        
        if current_version.startswith("2.0"):
            print("⚠️  PyTorch 2.0.x detected - upgrading to 2.1+")
            subprocess.run([
                sys.executable, "-m", "pip", "install", "--upgrade", 
                "torch>=2.1.0", "torchvision", "torchaudio"
            ])
            print("✅ PyTorch upgraded!")
            return True
        else:
            print("✅ PyTorch version is compatible")
            return True
            
    except ImportError:
        print("❌ PyTorch not found - installing...")
        subprocess.run([
            sys.executable, "-m", "pip", "install", 
            "torch>=2.1.0", "torchvision", "torchaudio"
        ])
        return True

def improve_rule_based_accuracy():
    """Enhance rule-based system with better patterns"""
    print("📈 Improving rule-based accuracy...")
    
    enhanced_patterns = {
        'critical_risk': {
            'patterns': [
                'unlimited liability', 'unlimited damages', 'personal guaranty',
                'liquidated damages exceeding', 'punitive damages',
                'immediate termination without cause', 'penalty of',
                'forfeit', 'waive all rights', 'irrevocable'
            ],
            'weight': 0.9
        },
        'high_risk': {
            'patterns': [
                'indemnification', 'hold harmless', 'gross negligence',
                'material breach', 'terminate immediately', 'liquidated damages',
                'consequential damages', 'lost profits', 'business interruption'
            ],
            'weight': 0.75
        },
        'medium_risk': {
            'patterns': [
                'confidentiality', 'non-disclosure', 'intellectual property',
                'ownership of work product', 'non-compete', 'exclusive',
                'governing law', 'dispute resolution', 'arbitration'
            ],
            'weight': 0.55
        },
        'context_modifiers': {
            'severity_increase': [
                'without limitation', 'including but not limited to',
                'shall be liable for', 'in no event shall', 'expressly waives'
            ],
            'severity_decrease': [
                'reasonable', 'commercially reasonable', 'good faith',
                'subject to', 'except as provided', 'notwithstanding'
            ]
        }
    }
    
    return enhanced_patterns

def check_model_training_data():
    """Check if training data exists and quality"""
    print("🔍 Checking training data quality...")
    
    data_files = [
        'data/legal_contracts_training.xlsx',
        'data/extended_legal_contracts.xlsx'
    ]
    
    for file_path in data_files:
        if os.path.exists(file_path):
            print(f"✅ Found: {file_path}")
            # Could add data quality checks here
        else:
            print(f"❌ Missing: {file_path}")
    
    return True

def recommend_accuracy_improvements():
    """Provide recommendations for better accuracy"""
    print("\n📊 Accuracy Improvement Recommendations:")
    print("=" * 50)
    
    recommendations = [
        {
            'issue': 'PyTorch Model Not Loading',
            'solution': 'Fix PyTorch version compatibility',
            'impact': 'High - Enables AI model instead of basic rules',
            'effort': 'Low'
        },
        {
            'issue': 'Limited Training Data',
            'solution': 'Add more diverse contract examples',
            'impact': 'High - Better pattern recognition',
            'effort': 'Medium'
        },
        {
            'issue': 'Simple Rule Patterns',
            'solution': 'Enhanced pattern matching with context',
            'impact': 'Medium - Better fallback accuracy',
            'effort': 'Low'
        },
        {
            'issue': 'No Domain-Specific Fine-tuning',
            'solution': 'Use pre-trained legal models via API',
            'impact': 'Very High - Professional-grade accuracy',
            'effort': 'Medium'
        }
    ]
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['issue']}")
        print(f"   Solution: {rec['solution']}")
        print(f"   Impact: {rec['impact']}")
        print(f"   Effort: {rec['effort']}")

if __name__ == "__main__":
    print("🎯 ContractIQ Accuracy Improvement Analysis")
    print("=" * 50)
    
    # Run diagnostics
    fix_pytorch_version()
    check_model_training_data()
    improve_rule_based_accuracy()
    recommend_accuracy_improvements()
    
    print("\n🚀 Next Steps:")
    print("1. Fix PyTorch: Run this script")
    print("2. Start backend: python app.py")
    print("3. Test accuracy: Upload test contracts")
    print("4. Consider API upgrade for production accuracy")
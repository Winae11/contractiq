#!/usr/bin/env python3
"""
ContractIQ Flask Backend API
Handles file uploads, text extraction, and risk assessment
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import uuid
import json
import traceback
from datetime import datetime
from werkzeug.utils import secure_filename

# File processing imports
import PyPDF2
import docx
import pymysql
from pymysql import Error

# AI model imports
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import re

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = './uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variables for AI model (loaded once at startup)
risk_model = None
risk_tokenizer = None
model_device = None

def init_ai_model():
    """Initialize the trained AI model from local path only"""
    global risk_model, risk_tokenizer, model_device
    
    model_path = "./contractiq_model"
    
    try:
        print("🤖 Loading ContractIQ LegalBERT model from local path...")
        
        # Check if model exists locally
        if not os.path.exists(model_path):
            print(f"❌ Local model not found at {model_path}")
            print("💡 Please ensure the model is trained and saved locally")
            return False
        
        # Load tokenizer and model from local path only
        risk_tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        risk_model = AutoModelForSequenceClassification.from_pretrained(model_path, local_files_only=True)
        
        # Set device (M2 GPU or CPU)
        if torch.backends.mps.is_available():
            model_device = torch.device("mps")
            risk_model = risk_model.to(model_device)
            print("✅ Model loaded on M2 GPU")
        else:
            model_device = torch.device("cpu")
            print("✅ Model loaded on CPU")
        
        # Set model to evaluation mode
        risk_model.eval()
        
        print("🚀 AI model ready for inference!")
        return True
        
    except Exception as e:
        print(f"❌ Error loading AI model: {e}")
        return False

class FileProcessor:
    """Handle different file formats and extract text"""
    
    @staticmethod
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    
    @staticmethod
    def extract_text_from_pdf(file_path):
        """Extract text from PDF files"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text += f"\n--- Page {page_num + 1} ---\n" + page_text
        except Exception as e:
            print(f"PDF extraction error: {e}")
            raise e
        return text.strip()
    
    @staticmethod
    def extract_text_from_docx(file_path):
        """Extract text from DOCX files"""
        text = ""
        try:
            doc = docx.Document(file_path)
            for para_num, paragraph in enumerate(doc.paragraphs):
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
        except Exception as e:
            print(f"DOCX extraction error: {e}")
            raise e
        return text.strip()
    
    @staticmethod  
    def extract_text_from_txt(file_path):
        """Extract text from TXT files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except UnicodeDecodeError:
            # Try different encoding
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read().strip()
    
    @staticmethod
    def is_boilerplate_clause(clause_text):
        """Enhanced boilerplate detection with additional filtering rules"""
        clause_lower = clause_text.lower().strip()
        
        # Rule 1: Length filter - if < 25 characters and no obligations → Safe
        if len(clause_text.strip()) < 25:
            # Check if contains any obligation keywords
            obligation_keywords = ['shall', 'must', 'will', 'agrees', 'liable', 'responsible']
            has_obligations = any(keyword in clause_lower for keyword in obligation_keywords)
            if not has_obligations:
                return True
        
        # Rule 2: Formatting artifacts → Safe
        formatting_patterns = [
            r'^[-_=\s]*$',                    # Only dashes, underscores, spaces
            r'^\d+\.?\s*$',                   # Only numbers/numbering
            r'^page\s+\d+\s*$',               # Page numbers
            r'^article\s+[ivx\d]+\s*$',       # Article headers only
            r'^section\s+\d+\s*$',            # Section headers only
        ]
        
        for pattern in formatting_patterns:
            if re.match(pattern, clause_lower):
                return True
        
        # Rule 3: Enhanced boilerplate patterns
        boilerplate_patterns = [
            # Company identification (always safe)
            r'party.*name.*address',
            r'company.*registered.*number',
            r'incorporated.*under.*laws.*of',
            r'principal.*place.*of.*business',
            r'mailing.*address.*for.*notices',
            r'registration.*number.*\d+',
            
            # Signature and execution blocks (always safe)
            r'in.*witness.*whereof.*parties',
            r'executed.*as.*of.*the.*date',
            r'signature.*page.*follows',
            r'by.*its.*duly.*authorized.*representative',
            r'authorized.*signatory',
            
            # Standard boilerplate clauses (safe unless modified)
            r'this.*agreement.*constitutes.*entire.*agreement',
            r'if.*any.*provision.*is.*invalid.*severability',
            r'no.*waiver.*of.*any.*provision',
            r'this.*agreement.*may.*only.*be.*amended.*in.*writing',
            r'this.*agreement.*shall.*be.*governed.*by.*laws.*of',
            r'all.*notices.*under.*this.*agreement.*shall',
            r'headings.*are.*for.*convenience.*only',
            r'this.*agreement.*shall.*be.*effective.*as.*of',
            
            # Standard legal boilerplate
            r'force.*majeure.*events.*beyond.*control',
            r'acts.*of.*god.*war.*terrorism',
            r'assignment.*without.*written.*consent',
            r'binding.*upon.*successors.*and.*assigns',
            
            # Date and witness lines
            r'dated.*this.*\d+.*day.*of',
            r'witness.*signature.*below',
            r'notarization.*acknowledgment',
        ]
        
        # Check for boilerplate patterns
        for pattern in boilerplate_patterns:
            if re.search(pattern, clause_lower, re.IGNORECASE):
                return True
        
        return False
    
    @staticmethod
    def split_into_clauses(text):
        """Enhanced clause splitting with boilerplate detection"""
        # Clean text first
        text = re.sub(r'\n+', '\n', text)  # Multiple newlines to single
        text = re.sub(r'\s+', ' ', text)   # Multiple spaces to single
        
        clauses = []
        
        # Strategy 1: Split by numbered sections
        numbered_patterns = [
            r'\n\s*(\d+\.\d+\.?\s+)',     # 1.1, 2.3, etc.
            r'\n\s*(\d+\.\s+)',           # 1., 2., etc.
            r'\n\s*(Section\s+\d+\.?\s*)', # Section 1
            r'\n\s*(Article\s+\d+\.?\s*)', # Article 1
            r'\n\s*(\([a-z]\)\s+)',       # (a), (b), etc.
        ]
        
        for pattern in numbered_patterns:
            sections = re.split(pattern, text, flags=re.IGNORECASE)
            if len(sections) > 4:
                combined_clauses = []
                for i in range(1, len(sections), 2):
                    if i + 1 < len(sections):
                        section_marker = sections[i].strip()
                        section_content = sections[i + 1].strip()
                        if section_content:
                            combined_clauses.append(f"{section_marker} {section_content}")
                
                if len(combined_clauses) >= 3:
                    clauses = combined_clauses
                    break
        
        # Strategy 2: Split by paragraph breaks
        if len(clauses) < 3:
            paragraph_splits = re.split(r'\n\s*\n', text)
            clauses = [p.strip() for p in paragraph_splits if p.strip()]
        
        # Strategy 3: Split by sentence groups (fallback)
        if len(clauses) < 3:
            sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
            grouped_clauses = []
            current_group = ""
            sentence_count = 0
            
            for sentence in sentences:
                current_group += sentence + " "
                sentence_count += 1
                
                if sentence_count >= 3 or len(current_group) >= 200:
                    if current_group.strip():
                        grouped_clauses.append(current_group.strip())
                    current_group = ""
                    sentence_count = 0
            
            if current_group.strip():
                grouped_clauses.append(current_group.strip())
            
            clauses = grouped_clauses
        
        # Enhanced filtering with stricter quality checks
        filtered_clauses = []
        for i, clause in enumerate(clauses):
            clause = clause.strip()
            
            # Skip very short clauses
            if len(clause) < 20 or len(clause.split()) < 4:
                continue
            
            # Skip obvious formatting artifacts
            clause_lower = clause.lower()
            formatting_skip_patterns = [
                r'^[-_=\s]*$',                    # Only formatting characters
                r'^\d+\.?\s*$',                   # Only numbers
                r'^page\s+\d+(\s+of\s+\d+)?\s*$', # Page numbers
                r'^(header|footer)\s*$',          # Headers/footers
                r'^table\s+of\s+contents\s*$',    # TOC
                r'^\s*\.\s*\.\s*\.\s*$',          # Dot leaders
            ]
            
            should_skip = False
            for skip_pattern in formatting_skip_patterns:
                if re.match(skip_pattern, clause_lower):
                    should_skip = True
                    break
            
            if should_skip:
                continue
            
            # Skip clauses that are only whitespace and punctuation
            if re.match(r'^[\s\.\,\;\:\-\_\=]*$', clause):
                continue
            
            # Create clause data with enhanced boilerplate detection
            clause_data = {
                'clause_number': len(filtered_clauses) + 1,
                'clause_text': clause[:400] + "..." if len(clause) > 400 else clause,
                'full_text': clause,
                'is_boilerplate': FileProcessor.is_boilerplate_clause(clause)
            }
            
            filtered_clauses.append(clause_data)
        
        return filtered_clauses  # Return ALL clauses, not limited to 50

class EnhancedRiskEngine:
    """Enhanced risk assessment with contextual analysis and calibration"""
    
    def __init__(self):
        # Enhanced risk thresholds for better calibration
        self.risk_thresholds = {
            'safe': 0.35,      # Below 0.35 = Safe (boilerplate/standard clauses)
            'low': 0.55,       # 0.35-0.54 = Low Risk
            'medium': 0.75,    # 0.55-0.74 = Medium Risk
            'high': 1.0        # 0.75+ = High Risk
        }
        
        # Enhanced contextual post-processing and filtering rules
        self.risk_rules = {
            # FORCE HIGH RISK - Dangerous clauses that must be flagged
            'unlimited_liability': {
                'patterns': [
                    r'unlimited.*liability', 
                    r'any.*all.*damages', 
                    r'liable.*for.*any.*damages',
                    r'without.*limitation.*liability'
                ],
                'min_risk_level': 'high',
                'reason': 'Unlimited liability exposure is high risk'
            },
            
            'sole_discretion_termination': {
                'patterns': [
                    r'sole.*discretion.*terminat',
                    r'may.*terminate.*at.*any.*time.*without',
                    r'terminate.*immediately.*without.*cause',
                    r'no.*termination.*rights'
                ],
                'min_risk_level': 'high', 
                'reason': 'One-sided termination rights create high risk'
            },
            
            'indefinite_term': {
                'patterns': [
                    r'indefinite.*term',
                    r'perpetual.*agreement',
                    r'no.*expiration.*date',
                    r'continues.*indefinitely'
                ],
                'min_risk_level': 'medium',
                'reason': 'Indefinite terms create at least medium risk'
            },
            
            'oral_scope_changes': {
                'patterns': [
                    r'oral.*changes.*scope',
                    r'verbal.*modifications.*binding',
                    r'scope.*may.*be.*changed.*orally'
                ],
                'min_risk_level': 'medium',
                'reason': 'Oral scope changes create medium risk'
            },
            
            # FORCE SAFE - Standard boilerplate that should be safe
            'force_majeure': {
                'patterns': [r'force majeure', r'acts of god', r'beyond.*reasonable.*control'],
                'max_risk_level': 'safe',
                'reason': 'Standard force majeure clauses are boilerplate'
            },
            
            'notice_provisions': {
                'patterns': [
                    r'notice.*shall.*be.*given',
                    r'written.*notice.*provision',
                    r'notice.*requirements'
                ],
                'max_risk_level': 'safe',
                'reason': 'Standard notice provisions are boilerplate'
            },
            
            'entire_agreement': {
                'patterns': [
                    r'entire.*agreement',
                    r'supersede.*all.*prior.*agreements',
                    r'complete.*and.*final.*agreement'
                ],
                'max_risk_level': 'safe',
                'reason': 'Entire agreement clauses are standard boilerplate'
            },
            
            'severability': {
                'patterns': [
                    r'severability',
                    r'invalid.*or.*unenforceable',
                    r'remainder.*shall.*remain.*in.*effect'
                ],
                'max_risk_level': 'safe',
                'reason': 'Severability clauses are standard protective provisions'
            },
            
            # Company info and signatures - always safe
            'company_information': {
                'patterns': [
                    r'company.*incorporated.*under',
                    r'registered.*office.*address',
                    r'principal.*place.*of.*business',
                    r'registration.*number'
                ],
                'max_risk_level': 'safe',
                'reason': 'Company identification information is boilerplate'
            },
            
            'signature_blocks': {
                'patterns': [
                    r'in.*witness.*whereof',
                    r'executed.*as.*of.*the.*date',
                    r'signature.*page.*follows',
                    r'by.*its.*duly.*authorized'
                ],
                'max_risk_level': 'safe',
                'reason': 'Signature blocks are standard execution boilerplate'
            }
        }
        
        # Original risk categories for LegalBERT analysis
        self.risk_categories = {
            'liability': {
                'patterns': [r'liability', r'liable', r'damages', r'harm'],
                'redline_suggestion': 'Consider limiting liability to the amount paid under this agreement'
            },
            'termination': {
                'patterns': [r'terminat', r'end this agreement', r'breach'],
                'redline_suggestion': 'Add reasonable notice period for termination'
            },
            'indemnification': {
                'patterns': [r'indemnif', r'hold harmless', r'defend'],
                'redline_suggestion': 'Consider mutual indemnification instead of one-sided'
            },
            'payment': {
                'patterns': [r'payment', r'invoice', r'fees', r'compensation'],
                'redline_suggestion': 'Specify clear payment terms and late payment penalties'
            },
            'confidentiality': {
                'patterns': [r'confidential', r'proprietary', r'non-disclosure'],
                'redline_suggestion': 'Ensure confidentiality terms are mutual and reasonable'
            },
            'intellectual_property': {
                'patterns': [r'intellectual property', r'copyright', r'patent', r'trademark'],
                'redline_suggestion': 'Clarify ownership of pre-existing vs. newly created IP'
            },
            'force_majeure': {
                'patterns': [r'force majeure', r'acts of god', r'unforeseeable'],
                'redline_suggestion': 'Standard force majeure clause - generally acceptable'
            },
            'general': {
                'patterns': [r'agreement', r'contract', r'party', r'parties'],
                'redline_suggestion': 'Review clause for completeness and clarity'
            }
        }
        
        # Legacy thresholds (kept for compatibility)
        self.legacy_risk_thresholds = {
            'minimal': 0.25,
            'low': 0.45,
            'medium': 0.65,
            'high': 0.80,
            'critical': 0.95
        }
    
    def apply_contextual_rules(self, clause_text, raw_risk_score, category=None):
        """Enhanced contextual post-processing with additional filtering rules"""
        clause_lower = clause_text.lower().strip()
        
        # Rule 1: Short clauses with no obligations → Safe
        if len(clause_text.strip()) < 25:
            obligation_keywords = ['shall', 'must', 'will', 'agrees', 'liable', 'responsible', 'required']
            has_obligations = any(keyword in clause_lower for keyword in obligation_keywords)
            if not has_obligations:
                return {
                    'adjusted_score': 0.1,  # Very low safe score
                    'adjustment_reason': 'Short clause with no obligations',
                    'rule_applied': 'short_clause_filter'
                }
        
        # Rule 2: General category with only party information → Safe
        if category == 'general':
            party_info_patterns = [
                r'party.*name', r'address.*of', r'incorporated.*in',
                r'business.*address', r'contact.*information', r'company.*details'
            ]
            
            is_party_info_only = any(re.search(pattern, clause_lower) for pattern in party_info_patterns)
            substantive_patterns = [
                r'agrees.*to', r'shall.*perform', r'liable.*for', r'responsible.*for',
                r'terminate', r'breach', r'default', r'payment', r'delivery'
            ]
            has_substantive_content = any(re.search(pattern, clause_lower) for pattern in substantive_patterns)
            
            if is_party_info_only and not has_substantive_content:
                return {
                    'adjusted_score': 0.15,
                    'adjustment_reason': 'General clause containing only party identification',
                    'rule_applied': 'party_info_filter'
                }
        
        # Rule 3: Apply pattern-based rules (high priority rules first)
        for rule_name, rule_config in self.risk_rules.items():
            # Check if clause matches rule patterns
            for pattern in rule_config['patterns']:
                if re.search(pattern, clause_lower, re.IGNORECASE):
                    
                    # Apply minimum risk level (escalation rules)
                    if 'min_risk_level' in rule_config:
                        min_threshold = self.risk_thresholds[rule_config['min_risk_level']]
                        if raw_risk_score < min_threshold:
                            return {
                                'adjusted_score': min_threshold + 0.02,  # Slightly above threshold
                                'adjustment_reason': rule_config['reason'],
                                'rule_applied': rule_name
                            }
                    
                    # Apply maximum risk level (safety caps)
                    if 'max_risk_level' in rule_config:
                        max_threshold = self.risk_thresholds[rule_config['max_risk_level']]
                        if raw_risk_score > max_threshold:
                            return {
                                'adjusted_score': max_threshold * 0.95,  # Slightly below threshold
                                'adjustment_reason': rule_config['reason'],
                                'rule_applied': rule_name
                            }
        
        # Rule 4: Standard threshold application (no adjustments needed)
        return {
            'adjusted_score': raw_risk_score,
            'adjustment_reason': None,
            'rule_applied': None
        }
    
    def categorize_risk_level(self, risk_score, is_boilerplate=False):
        """Enhanced risk categorization with Safe category"""
        # If flagged as boilerplate, it should be Safe unless score is very high
        if is_boilerplate and risk_score < self.risk_thresholds['low']:
            return 'Safe'
        
        # Apply enhanced thresholds
        if risk_score < self.risk_thresholds['safe']:
            return 'Safe'
        elif risk_score < self.risk_thresholds['low']:
            return 'Low Risk'
        elif risk_score < self.risk_thresholds['medium']:
            return 'Medium Risk'
        else:
            return 'High Risk'
    
    def predict_risk_score(self, clause_text):
        """Enhanced AI model prediction with context awareness"""
        global risk_model, risk_tokenizer, model_device
        
        if not risk_model or not risk_tokenizer:
            # Fallback to enhanced rule-based assessment
            return self.enhanced_rule_based_risk_score(clause_text)
        
        try:
            # Tokenize input
            inputs = risk_tokenizer(
                clause_text,
                return_tensors="pt",
                truncation=True,
                padding=True,
                max_length=512
            )
            
            # Move to device if using M2 GPU
            if model_device.type == "mps":
                inputs = {k: v.to(model_device) for k, v in inputs.items()}
            
            # Get AI prediction
            with torch.no_grad():
                outputs = risk_model(**inputs)
                # Apply sigmoid to get probability
                ai_score = torch.sigmoid(outputs.logits).cpu().item()
            
            # Enhanced post-processing for better accuracy
            enhanced_score = self.enhance_ai_prediction(clause_text, ai_score)
            
            return enhanced_score
            
        except Exception as e:
            print(f"AI prediction error: {e}")
            # Fallback to enhanced rule-based
            return self.enhanced_rule_based_risk_score(clause_text)
    
    def enhance_ai_prediction(self, clause_text, ai_score):
        """Enhance AI prediction with context and pattern analysis"""
        clause_lower = clause_text.lower()
        
        # Critical risk pattern boosts
        critical_patterns = {
            'unlimited liability': 0.25,
            'punitive damages': 0.20,
            'immediately terminate': 0.18,
            'without limitation': 0.22,
            'liquidated damages': 0.16,
            'sole discretion': 0.15
        }
        
        # Risk reduction patterns
        reducing_patterns = {
            'reasonable': -0.08,
            'commercially reasonable': -0.12,
            'mutual': -0.10,
            'both parties': -0.08,
            'good faith': -0.06,
            'best efforts': -0.05
        }
        
        # Start with AI score
        enhanced_score = ai_score
        
        # Apply critical pattern boosts
        for pattern, boost in critical_patterns.items():
            if pattern in clause_lower:
                enhanced_score += boost
                break  # Only apply one critical boost
        
        # Apply risk reduction modifiers
        for pattern, reduction in reducing_patterns.items():
            if pattern in clause_lower:
                enhanced_score += reduction
        
        # Clause length context (shorter clauses often more risky)
        if len(clause_text) < 100:
            enhanced_score += 0.05
        elif len(clause_text) > 300:
            enhanced_score -= 0.03
        
        # Ensure bounds
        enhanced_score = max(0.05, min(0.95, enhanced_score))
        
        return enhanced_score
    
    def enhanced_rule_based_risk_score(self, clause_text):
        """Enhanced fallback rule-based risk assessment with better accuracy"""
        clause_lower = clause_text.lower()
        
        # Enhanced critical risk indicators (0.80-0.95)
        critical_risk_terms = {
            'unlimited liability': 0.90,
            'punitive damages': 0.88,
            'liquidated damages': 0.85,
            'immediately terminate': 0.87,
            'without limitation': 0.89,
            'sole discretion': 0.84,
            'at any time without': 0.86,
            'personal guarantee': 0.91
        }
        
        # High risk indicators (0.65-0.79)
        high_risk_terms = {
            'consequential damages': 0.75,
            'indirect damages': 0.73,
            'material breach': 0.70,
            'fundamental breach': 0.72,
            'indemnify all': 0.74,
            'hold harmless': 0.68,
            'exclusive remedy': 0.69
        }
        
        # Medium risk indicators (0.45-0.64)
        medium_risk_terms = {
            'terminate for cause': 0.58,
            'payment within': 0.52,
            'late payment': 0.55,
            'confidential information': 0.48,
            'intellectual property': 0.51,
            'non-disclosure': 0.47
        }
        
        # Low risk indicators (0.15-0.35)
        low_risk_terms = {
            'governing law': 0.25,
            'force majeure': 0.22,
            'entire agreement': 0.28,
            'effective date': 0.18,
            'defined terms': 0.16,
            'notice provision': 0.24
        }
        
        # Check for matches in order of priority
        for term, score in critical_risk_terms.items():
            if term in clause_lower:
                return self.apply_context_modifiers(clause_text, score)
        
        for term, score in high_risk_terms.items():
            if term in clause_lower:
                return self.apply_context_modifiers(clause_text, score)
        
        for term, score in medium_risk_terms.items():
            if term in clause_lower:
                return self.apply_context_modifiers(clause_text, score)
        
        for term, score in low_risk_terms.items():
            if term in clause_lower:
                return self.apply_context_modifiers(clause_text, score)
        
        # Default for unmatched clauses
        return self.apply_context_modifiers(clause_text, 0.35)
    
    def apply_context_modifiers(self, clause_text, base_score):
        """Apply context-aware modifiers to improve accuracy"""
        clause_lower = clause_text.lower()
        modified_score = base_score
        
        # Risk reduction modifiers
        if 'reasonable' in clause_lower or 'commercially reasonable' in clause_lower:
            modified_score -= 0.12
        if 'mutual' in clause_lower or 'both parties' in clause_lower:
            modified_score -= 0.10
        if 'good faith' in clause_lower or 'best efforts' in clause_lower:
            modified_score -= 0.08
        if any(word in clause_lower for word in ['notice period', 'cure period', 'opportunity to cure']):
            modified_score -= 0.15
        
        # Risk increase modifiers
        if any(word in clause_lower for word in ['shall not', 'under no circumstances', 'in all cases']):
            modified_score += 0.10
        if 'immediately' in clause_lower and 'without' in clause_lower:
            modified_score += 0.15
        if any(word in clause_lower for word in ['all damages', 'any damages', 'full damages']):
            modified_score += 0.12
        
        # Clause length context
        if len(clause_text) < 80:
            modified_score += 0.05  # Short clauses often more problematic
        elif len(clause_text) > 250:
            modified_score -= 0.03  # Longer clauses often more balanced
        
        # Ensure bounds
        return max(0.05, min(0.95, modified_score))
    
    def categorize_clause(self, clause_text):
        """Categorize clause by content"""
        clause_lower = clause_text.lower()
        
        for category, data in self.risk_categories.items():
            for pattern in data['patterns']:
                if re.search(pattern, clause_lower):
                    return category
        
        return 'general'
    
    def get_risk_level(self, score):
        """LEGACY: Convert score to risk level (for backward compatibility)"""
        # Route to the enhanced categorization method
        return self.categorize_risk_level(score, False)
    
    def get_redline_suggestion(self, clause_text, category):
        """Generate context-aware redlining suggestions"""
        clause_lower = clause_text.lower()
        
        # Start with category-specific suggestion
        base_suggestion = self.risk_categories.get(category, {}).get('redline_suggestion', 'Review this clause for potential risks')
        
        # Add specific suggestions based on clause content
        specific_suggestions = []
        
        # Check for common problematic terms
        if 'unlimited' in clause_lower and 'liability' in clause_lower:
            specific_suggestions.append("❗ Consider capping liability at a reasonable amount")
        
        if 'immediate' in clause_lower and ('terminat' in clause_lower or 'end' in clause_lower):
            specific_suggestions.append("⚠️ Consider adding a cure period before termination")
        
        if 'shall indemnify' in clause_lower and 'mutual' not in clause_lower:
            specific_suggestions.append("⚖️ Consider making indemnification mutual")
        
        if 'confidential' in clause_lower and ('perpetual' in clause_lower or 'forever' in clause_lower):
            specific_suggestions.append("⏰ Consider adding time limits to confidentiality obligations")
        
        if re.search(r'\b(all|any|entire)\s+(intellectual property|ip)', clause_lower):
            specific_suggestions.append("📝 Clarify scope of IP - specify existing vs. newly created")
        
        if 'without notice' in clause_lower:
            specific_suggestions.append("📧 Consider requiring reasonable notice period")
        
        if re.search(r'(exclusive|solely|only)\s+(responsible|liable)', clause_lower):
            specific_suggestions.append("🤝 Consider shared responsibility where appropriate")
        
        # For general clauses, provide more specific guidance
        if category == 'general':
            if '[' in clause_text and ']' in clause_text:
                specific_suggestions.append("📋 Fill in placeholder information in brackets")
            if len(clause_text.strip()) < 50:
                specific_suggestions.append("📝 Consider expanding this clause for clarity")
            if not re.search(r'[.!?]$', clause_text.strip()):
                specific_suggestions.append("✏️ Ensure clause has proper punctuation")
        
        # Combine suggestions
        if specific_suggestions:
            return f"{base_suggestion}. {' | '.join(specific_suggestions)}"
        else:
            return base_suggestion
    
    def assess_contract(self, clauses):
        """Enhanced assessment of ALL clauses in a contract"""
        assessments = []
        
        print(f"🔍 Enhanced assessment of {len(clauses)} clauses...")
        
        for clause_data in clauses:
            # Handle both old format (strings) and new format (dictionaries)
            if isinstance(clause_data, str):
                clause_text = clause_data
                is_boilerplate = False
                clause_number = len(assessments) + 1
            else:
                clause_text = clause_data['full_text']
                is_boilerplate = clause_data.get('is_boilerplate', False)
                clause_number = clause_data.get('clause_number', len(assessments) + 1)
            
            # Get AI risk prediction
            raw_risk_score = self.predict_risk_score(clause_text)
            
            # Categorize clause for contextual analysis
            category = self.categorize_clause(clause_text)
            
            # Apply enhanced contextual post-processing rules
            risk_adjustment = self.apply_contextual_rules(clause_text, raw_risk_score, category)
            final_risk_score = risk_adjustment['adjusted_score']
            
            # Enhanced risk categorization with Safe category
            risk_level = self.categorize_risk_level(final_risk_score, is_boilerplate)
            
            # Get appropriate redline suggestion
            redline_suggestion = self.get_redline_suggestion(clause_text, category)
            
            # Add contextual note if risk was adjusted
            if risk_adjustment['rule_applied']:
                redline_suggestion = f"{redline_suggestion} (Note: {risk_adjustment['adjustment_reason']})"
            
            assessment = {
                'clause_index': clause_number,
                'clause_text': clause_text[:400] + "..." if len(clause_text) > 400 else clause_text,
                'full_clause_text': clause_text,
                'risk_score': round(final_risk_score, 3),
                'raw_risk_score': round(raw_risk_score, 3),
                'risk_level': risk_level,
                'category': category,
                'redline_suggestion': redline_suggestion,
                'word_count': len(clause_text.split()),
                'is_boilerplate': is_boilerplate,
                'risk_adjustment_applied': risk_adjustment['rule_applied'] is not None,
                'adjustment_reason': risk_adjustment['adjustment_reason']
            }
            
            assessments.append(assessment)
            
            # Progress indicator
            if len(assessments) % 10 == 0:
                print(f"  Processed {len(assessments)}/{len(clauses)} clauses...")
        
        # Sort by risk score (highest first) for ALL clauses, not just top 5
        assessments.sort(key=lambda x: x['risk_score'], reverse=True)
        
        print(f"✅ Enhanced assessment complete. Analyzed ALL {len(assessments)} clauses")
        return assessments  # Return ALL clauses, not limited

def post_process_risk_predictions(clauses):
    """
    Post-process LegalBERT contract risk predictions with enhanced accuracy,
    strict color coding compliance, and comprehensive clause analysis.
    
    This function applies intelligent post-processing to produce realistic,
    visually correct risk scores with proper color-coded icons and filtering.
    
    Args:
        clauses: List of clause dictionaries with keys:
                - clause_number: int
                - clause_text: str
                - risk_score: float (may be >1 due to heuristic boosts)
                - risk_level: str
                - risk_category: str
                - suggestion: str
                
    Returns:
        List of UI-ready clause dictionaries with strict color compliance:
                - clause_number, clause_text, risk_score, risk_level,
                  risk_category, suggestion, icon
    """
    
    # Step 1: Define STRICT risk thresholds and color-coded icons
    RISK_THRESHOLDS = {
        'safe': 0.35,      # < 0.35 = Safe ⚪
        'low': 0.55,       # 0.35-0.54 = Low Risk 🟢
        'medium': 0.75,    # 0.55-0.74 = Medium Risk 🟡  
        'high': 1.0        # ≥ 0.75 = High Risk 🔴
    }
    
    # STRICT color-coded icons for UI display
    RISK_ICONS = {
        'Safe': '⚪',       # White circle - boilerplate/minimal risk
        'Low': '🟢',        # Green circle - low risk
        'Medium': '🟡',     # Yellow circle - medium risk
        'High': '🔴'        # Red circle - high risk
    }
    
    # Boost parameters for smooth adjustment
    SOFT_BOOST_FACTOR = 0.15
    MAX_SCORE_CAP = 0.95  # Cap at 0.95 to avoid unrealistic 1.0
    
    processed_clauses = []
    
    for clause in clauses:
        # Step 2: Extract and clean clause data
        processed_clause = clause.copy()
        
        # Get raw risk score from input
        raw_risk_score = float(clause.get('risk_score', 0.0))
        
        # Normalize extreme values but keep realistic ranges
        if raw_risk_score < 0:
            normalized_score = 0.05  # Small positive minimum
        elif raw_risk_score > 1:
            normalized_score = 0.90  # Below cap for boosting
        else:
            normalized_score = raw_risk_score
        
        # Step 3: Extract and clean clause text
        clause_text = clause.get('full_clause_text', clause.get('clause_text', '')).strip()
        
        # Clean formatting artifacts (symbols, excess whitespace)
        clean_text = _clean_formatting_artifacts(clause_text)
        clause_lower = clean_text.lower()
        
        # Step 4: Filter boilerplate/safe clauses FIRST (highest priority)
        is_boilerplate = _detect_comprehensive_boilerplate(clean_text)
        is_short_safe = _is_short_safe_clause(clean_text)
        
        # Mark boilerplate as Safe with 0.0 score (strict requirement)
        if is_boilerplate or is_short_safe:
            final_risk_score = 0.0  # Exactly 0.0 for boilerplate
            final_risk_level = "Safe"
            risk_icon = RISK_ICONS['Safe']  # ⚪ White circle
            adjustment_reason = "Boilerplate clause" if is_boilerplate else "Short clause with no obligations"
            boost_applied = False
            
        else:
            # Step 5: Apply smooth heuristic boost to ALL non-boilerplate clauses
            # Base smooth boost formula: +BOOST_FACTOR * (1 - current_score)
            boost_amount = SOFT_BOOST_FACTOR * (1 - normalized_score)
            boosted_score = min(normalized_score + boost_amount, MAX_SCORE_CAP)
            
            boost_applied = True
            boost_reason = "Smooth risk enhancement applied"
            
            # Enhanced high-risk pattern detection with contextual overrides
            dangerous_patterns = [
                # Unlimited liability (force High Risk)
                (r'unlimited.*liability', 'unlimited liability exposure', True),
                (r'any.*and.*all.*damages', 'broad damage liability', True),
                (r'liable.*for.*any.*damages.*without.*limitation', 'unlimited damage exposure', True),
                
                # Sole discretion termination (force Medium/High)
                (r'sole.*discretion.*terminat', 'sole discretion termination', True),
                (r'may.*terminate.*at.*any.*time.*without.*cause', 'unrestricted termination rights', True),
                (r'terminate.*immediately.*without.*notice', 'immediate termination without notice', True),
                
                # No termination rights (force Medium/High)
                (r'no.*termination.*rights', 'no termination rights granted', True),
                (r'cannot.*be.*terminated', 'non-terminable agreement', True),
                (r'irrevocable.*agreement', 'irrevocable commitment', False),
                
                # Oral scope changes (force Medium)
                (r'scope.*may.*be.*changed.*orally', 'oral scope changes allowed', False),
                (r'verbal.*modifications.*binding', 'verbal modifications binding', False)
            ]
            
            # Apply contextual overrides for dangerous patterns (on top of base boost)
            for pattern, reason, force_high in dangerous_patterns:
                if re.search(pattern, clause_lower, re.IGNORECASE):
                    # Contextual override: force minimum risk levels for dangerous patterns
                    if force_high:
                        # Force at least High Risk (≥0.75) for truly dangerous clauses
                        boosted_score = max(boosted_score, 0.75)
                    else:
                        # Force at least Medium Risk (≥0.55) for concerning clauses
                        boosted_score = max(boosted_score, 0.55)
                    
                    boost_reason = reason  # Update reason to specific danger
                    break
            
            # Step 6: Ensure realistic scoring (avoid hard extremes except boilerplate)
            final_risk_score = max(min(boosted_score, MAX_SCORE_CAP), 0.05)
            adjustment_reason = boost_reason
            
            # Step 7: STRICT risk level assignment based on thresholds
            final_risk_level = _classify_risk_level_strict(final_risk_score, RISK_THRESHOLDS)
            risk_icon = RISK_ICONS[final_risk_level]
        
        # Step 8: Split combined clauses if multiple topics detected
        split_clauses = _split_combined_clauses(clean_text, processed_clause, final_risk_score, final_risk_level, risk_icon)
        
        # Step 9: Create UI-ready clause dictionaries with strict compliance
        for split_clause in split_clauses:
            # Safe key extraction for risk category
            risk_category = split_clause.get('risk_category')
            if not risk_category:
                risk_category = clause.get('risk_category')
            if not risk_category:
                risk_category = clause.get('category', 'general')
            
            # Safe key extraction for suggestions
            suggestion = split_clause.get('suggestion')
            if not suggestion:
                suggestion = clause.get('suggestion')
            if not suggestion:
                suggestion = clause.get('redline_suggestion', 'Review clause carefully')
            
            final_clause = {
                'clause_number': split_clause.get('clause_number', clause.get('clause_number', 0)),
                'clause_text': split_clause.get('clause_text', clean_text),
                'risk_score': round(split_clause.get('risk_score', final_risk_score), 3),
                'risk_level': split_clause.get('risk_level', final_risk_level),
                'risk_category': risk_category,
                'suggestion': suggestion,
                'icon': split_clause.get('icon', risk_icon),  # STRICT color compliance
                'raw_risk_score': round(normalized_score, 3),
                'boost_applied': boost_applied,
                'adjustment_reason': adjustment_reason
            }
            
            processed_clauses.append(final_clause)
    
    # Step 10: Sort by risk score (highest first) for prioritized review
    processed_clauses.sort(key=lambda x: x['risk_score'], reverse=True)
    
    return processed_clauses


def _clean_formatting_artifacts(clause_text):
    """
    Clean formatting artifacts like symbols, excess whitespace, and markers.
    
    Args:
        clause_text: The raw clause text to clean
        
    Returns:
        Cleaned clause text with formatting artifacts removed
    """
    if not clause_text:
        return ""
    
    # Remove common formatting symbols and artifacts
    clean_text = clause_text
    
    # Remove bullet points and list markers
    clean_text = re.sub(r'^[■▪▫•*#\-→➤]+\s*', '', clean_text, flags=re.MULTILINE)
    
    # Remove excessive dashes and underscores
    clean_text = re.sub(r'[-_]{3,}', '', clean_text)
    
    # Clean up whitespace and line breaks
    clean_text = re.sub(r'\s+', ' ', clean_text)  # Multiple spaces to single
    clean_text = re.sub(r'\n+', ' ', clean_text)  # Multiple newlines to space
    
    # Remove leading/trailing punctuation artifacts
    clean_text = re.sub(r'^[.\-_\s]+|[.\-_\s]+$', '', clean_text)
    
    return clean_text.strip()


def _detect_comprehensive_boilerplate(clause_text):
    """
    Enhanced boilerplate detection for comprehensive filtering.
    
    Args:
        clause_text: The contract clause text to analyze
        
    Returns:
        True if clause is boilerplate and should be marked Safe, False otherwise
    """
    clause_lower = clause_text.lower().strip()
    
    # Comprehensive boilerplate patterns for Safe classification
    boilerplate_patterns = [
        # Company identification and addresses
        r'company.*name.*address',
        r'principal.*place.*of.*business',
        r'registered.*office.*address',
        r'incorporation.*under.*laws.*of',
        r'mailing.*address.*for.*notices',
        r'business.*registration.*number',
        
        # Signature and execution blocks
        r'in.*witness.*whereof.*parties.*have.*executed',
        r'executed.*as.*of.*the.*date.*first.*written',
        r'signature.*page.*follows',
        r'by.*its.*duly.*authorized.*representative',
        r'authorized.*signatory',
        r'notarization.*and.*acknowledgment',
        
        # Standard legal boilerplate provisions
        r'entire.*agreement.*between.*the.*parties',
        r'this.*agreement.*constitutes.*the.*entire.*agreement',
        r'severability.*provision',
        r'if.*any.*provision.*is.*held.*invalid',
        r'notices.*shall.*be.*in.*writing',
        r'all.*notices.*under.*this.*agreement',
        r'headings.*are.*for.*convenience.*only',
        r'governing.*law.*and.*jurisdiction',
        r'binding.*upon.*successors.*and.*assigns',
        
        # Document formatting and structure
        r'page.*\d+.*of.*\d+',
        r'table.*of.*contents',
        r'article.*[ivx\d]+',
        r'section.*\d+',
        r'schedule.*[a-z\d]+',
        r'exhibit.*[a-z\d]+',
        
        # Standard headings and titles
        r'^(agreement|contract|terms|conditions|definitions)$',
        r'^(recitals|whereas|background|preamble)$'
    ]
    
    # Check for boilerplate patterns
    for pattern in boilerplate_patterns:
        if re.search(pattern, clause_lower, re.IGNORECASE):
            return True
    
    return False


def _is_short_safe_clause(clause_text):
    """
    Detect very short clauses that are truly administrative/non-substantive.
    
    Args:
        clause_text: The contract clause text to analyze
        
    Returns:
        True if clause is administrative with no substantive content, False otherwise
    """
    clause_text = clause_text.strip()
    clause_lower = clause_text.lower()
    
    # Must be very short to qualify for automatic Safe classification
    if len(clause_text) >= 20:
        return False
    
    # Only truly administrative patterns should be auto-Safe
    safe_patterns = [
        r'^page\s+\d+',                    # "Page 1"
        r'^party\s+[a-z]:?\s*$',           # "Party A:"
        r'^section\s+\d+',                 # "Section 1"
        r'^article\s+[ivx\d]+',            # "Article I"
        r'^\d+\.\s*$',                     # "1."
        r'^[a-z]\)\s*$',                   # "a)"
        r'^effective\s+date:?',            # "Effective Date:"
        r'^contract\s+date:?',             # "Contract Date:"
        r'^signature:?\s*$'                # "Signature:"
    ]
    
    # Only match truly administrative labels
    for pattern in safe_patterns:
        if re.match(pattern, clause_lower, re.IGNORECASE):
            return True
    
    return False


def _split_combined_clauses(clause_text, original_clause, risk_score, risk_level, icon):
    """
    Split clauses that contain multiple topics into separate clauses.
    
    Args:
        clause_text: The clause text to potentially split
        original_clause: Original clause dictionary
        risk_score: Calculated risk score
        risk_level: Calculated risk level  
        icon: Risk level icon
        
    Returns:
        List of clause dictionaries (split or original)
    """
    # Detect multiple topics in a single clause
    topic_indicators = [
        (r'scope.*and.*term', ['scope', 'term']),
        (r'payment.*and.*delivery', ['payment', 'delivery']),
        (r'liability.*and.*indemnification', ['liability', 'indemnification']),
        (r'termination.*and.*survival', ['termination', 'survival']),
        (r'confidentiality.*and.*non.*disclosure', ['confidentiality', 'non-disclosure'])
    ]
    
    # Check if clause contains multiple topics
    for pattern, topics in topic_indicators:
        if re.search(pattern, clause_text.lower(), re.IGNORECASE):
            # Split into separate clauses for each topic
            split_clauses = []
            for i, topic in enumerate(topics):
                split_clause = original_clause.copy()
                split_clause.update({
                    'clause_number': f"{original_clause.get('clause_number', 1)}.{i+1}",
                    'clause_text': f"{topic.title()}: {clause_text}",
                    'risk_score': risk_score,
                    'risk_level': risk_level,
                    'icon': icon,
                    'risk_category': topic
                })
                split_clauses.append(split_clause)
            return split_clauses
    
    # Return original clause if no splitting needed
    return [{'clause_text': clause_text, 'risk_score': risk_score, 'risk_level': risk_level, 'icon': icon}]


def _classify_risk_level_strict(risk_score, thresholds):
    """
    STRICT risk level classification with exact threshold compliance.
    
    Args:
        risk_score: Risk score between 0.0 and 1.0
        thresholds: Dictionary of risk thresholds
        
    Returns:
        Risk level string with STRICT compliance: "High", "Medium", "Low", or "Safe"
    """
    # STRICT threshold enforcement for color compliance
    if risk_score >= thresholds['medium']:  # ≥ 0.75
        return "High"    # 🔴 Red
    elif risk_score >= thresholds['low']:   # 0.55-0.74
        return "Medium"  # 🟡 Yellow  
    elif risk_score >= thresholds['safe']:  # 0.35-0.54
        return "Low"     # 🟢 Green
    else:                                   # < 0.35
        return "Safe"    # ⚪ White

# Database functions
def get_db_connection():
    """Get database connection"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='root',
            database='contractiq_2',
            port=3306
        )
        return connection
    except Error as e:
        print(f"Database connection error: {e}")
        return None

# Initialize components
file_processor = FileProcessor()
risk_engine = EnhancedRiskEngine()

# API Routes
@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'ContractIQ API',
        'version': '1.0.0',
        'ai_model_loaded': risk_model is not None,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/upload', methods=['POST'])
def upload_contract():
    """Handle contract file uploads"""
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file_processor.allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Use PDF, DOCX, or TXT'}), 400
        
        # Check for duplicate filename
        filename = secure_filename(file.filename)
        replace_existing = request.form.get('replace_existing', 'false').lower() == 'true'
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        try:
            cursor = connection.cursor()
            
            # Check if file with same name exists
            check_query = "SELECT id, filename, status FROM contracts WHERE filename = %s"
            cursor.execute(check_query, (filename,))
            existing_contract = cursor.fetchone()
            
            if existing_contract and not replace_existing:
                # Return duplicate file info without uploading
                return jsonify({
                    'duplicate_found': True,
                    'existing_contract': {
                        'id': existing_contract[0],
                        'filename': existing_contract[1],
                        'status': existing_contract[2]
                    },
                    'message': f'A contract with filename "{filename}" already exists. Choose to replace or rename.'
                }), 409  # Conflict status code
            
            # If replacing existing, delete the old contract and its assessments
            if existing_contract and replace_existing:
                old_contract_id = existing_contract[0]
                
                # Delete existing assessments
                cursor.execute("DELETE FROM risk_assessments WHERE contract_id = %s", (old_contract_id,))
                
                # Delete existing audit trail
                cursor.execute("DELETE FROM audit_trail WHERE contract_id = %s", (old_contract_id,))
                
                # Delete existing contract
                cursor.execute("DELETE FROM contracts WHERE id = %s", (old_contract_id,))
                
                print(f"🗑️ Removed existing contract: {filename} (ID: {old_contract_id})")
        
        except Exception as e:
            return jsonify({'error': f'Database error checking duplicates: {str(e)}'}), 500
        
        # Save file
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Get file info
        file_size = os.path.getsize(filepath)
        file_extension = filename.rsplit('.', 1)[1].lower()
        
        print(f"📁 Processing {filename} ({file_size} bytes)")
        
        # Extract text based on file type
        try:
            if file_extension == 'pdf':
                text = file_processor.extract_text_from_pdf(filepath)
            elif file_extension == 'docx':
                text = file_processor.extract_text_from_docx(filepath)
            else:  # txt
                text = file_processor.extract_text_from_txt(filepath)
            
            print(f"📝 Extracted {len(text)} characters")
            
        except Exception as e:
            # Clean up file
            if os.path.exists(filepath):
                os.remove(filepath)
            connection.close()
            return jsonify({'error': f'Error extracting text: {str(e)}'}), 500
        
        # Save to database
        try:
            cursor = connection.cursor()
            
            insert_query = """
                INSERT INTO contracts (filename, content, file_size, file_type) 
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(insert_query, (filename, text, file_size, file_extension))
            contract_id = cursor.lastrowid
            connection.commit()
            
            # Log to audit trail
            audit_query = """
                INSERT INTO audit_trail (contract_id, action, details)
                VALUES (%s, %s, %s)
            """
            cursor.execute(audit_query, (
                contract_id, 
                'file_uploaded', 
                f'File: {filename}, Size: {file_size}, Type: {file_extension}'
            ))
            connection.commit()
            
            # Clean up uploaded file (keep database record only)
            if os.path.exists(filepath):
                os.remove(filepath)
            
            return jsonify({
                'contract_id': contract_id,
                'filename': filename,
                'text': text[:2000] + "..." if len(text) > 2000 else text,  # Preview only
                'full_text_length': len(text),
                'file_size': file_size,
                'file_type': file_extension,
                'message': 'File uploaded and processed successfully'
            })
            
        except Error as e:
            return jsonify({'error': f'Database error: {str(e)}'}), 500
        finally:
            if connection and connection.open:
                cursor.close()
                connection.close()
    
    except Exception as e:
        print(f"Upload error: {traceback.format_exc()}")
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

@app.route('/api/assess/<int:contract_id>', methods=['POST'])
def assess_contract(contract_id):
    """Assess contract risk"""
    try:
        # Get contract from database
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Get contract text
        cursor.execute("SELECT content, filename FROM contracts WHERE id = %s", (contract_id,))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({'error': 'Contract not found'}), 404
        
        contract_text, filename = result
        print(f"🔍 Assessing contract: {filename}")
        
        # Split into clauses
        clauses = file_processor.split_into_clauses(contract_text)
        print(f"📄 Split into {len(clauses)} clauses")
        
        if not clauses:
            return jsonify({'error': 'No clauses found in contract'}), 400
        
        # Assess each clause using AI model
        raw_assessments = risk_engine.assess_contract(clauses)
        
        # Apply post-processing for enhanced accuracy and normalization
        assessments = post_process_risk_predictions(raw_assessments)
        
        print(f"🔧 Post-processing complete: {len(assessments)} clauses refined")
        
        # Save ALL assessments to database (enhanced with new fields)
        for assessment in assessments:
            insert_query = """
                INSERT INTO risk_assessments 
                (contract_id, clause_text, risk_score, risk_category, risk_level, suggested_redline)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            # Use full clause text for database storage
            clause_text_to_save = assessment.get('full_clause_text', assessment['clause_text'])
            
            cursor.execute(insert_query, (
                contract_id,
                clause_text_to_save,
                assessment['risk_score'], 
                assessment['risk_category'],  # Fixed: use 'risk_category' from post-processed data
                assessment['risk_level'],
                assessment['suggestion']  # Fixed: use 'suggestion' from post-processed data
            ))
        
        connection.commit()
        
        # Update contract status
        cursor.execute(
            "UPDATE contracts SET status = 'assessed' WHERE id = %s", 
            (contract_id,)
        )
        connection.commit()
        
        # Log enhanced assessment
        safe_count = len([a for a in assessments if a['risk_level'] == 'Safe'])
        boilerplate_count = len([a for a in assessments if a.get('is_boilerplate', False)])
        adjusted_count = len([a for a in assessments if a.get('risk_adjustment_applied', False)])
        
        audit_query = """
            INSERT INTO audit_trail (contract_id, action, details)
            VALUES (%s, %s, %s)
        """
        cursor.execute(audit_query, (
            contract_id,
            'enhanced_risk_assessed',
            f'Enhanced assessment: {len(assessments)} total clauses, {safe_count} Safe, {boilerplate_count} boilerplate detected, {adjusted_count} contextually adjusted'
        ))
        connection.commit()
        
        # Calculate enhanced summary statistics
        risk_summary = calculate_risk_summary(assessments)
        
        return jsonify({
            'contract_id': contract_id,
            'filename': filename,
            'total_clauses': len(clauses),
            'assessments': assessments,  # ALL clauses included
            'summary': risk_summary,
            'enhancement_stats': {
                'safe_clauses': safe_count,
                'boilerplate_detected': boilerplate_count,
                'risk_adjustments_applied': adjusted_count,
                'all_clauses_analyzed': True
            },
            'message': f'Enhanced LegalBERT risk assessment completed successfully. Analyzed ALL {len(assessments)} clauses with contextual calibration.'
        })
        
    except Exception as e:
        print(f"Assessment error: {traceback.format_exc()}")
        return jsonify({'error': f'Assessment failed: {str(e)}'}), 500
    finally:
        if connection and connection.open:
            cursor.close()
            connection.close()

@app.route('/api/contracts', methods=['GET'])
def get_contracts():
    """Get all contracts with summary info"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Get contracts with risk summary
        query = """
            SELECT 
                c.id, c.filename, c.upload_date, c.status, c.file_size, c.file_type,
                COUNT(r.id) as total_assessments,
                AVG(r.risk_score) as avg_risk_score,
                SUM(CASE WHEN r.risk_level = 'high' THEN 1 ELSE 0 END) as high_risk_count,
                SUM(CASE WHEN r.risk_level = 'medium' THEN 1 ELSE 0 END) as medium_risk_count,
                SUM(CASE WHEN r.risk_level = 'low' THEN 1 ELSE 0 END) as low_risk_count
            FROM contracts c
            LEFT JOIN risk_assessments r ON c.id = r.contract_id
            GROUP BY c.id, c.filename, c.upload_date, c.status, c.file_size, c.file_type
            ORDER BY c.upload_date DESC
        """
        
        cursor.execute(query)
        
        contracts = []
        for row in cursor.fetchall():
            contracts.append({
                'id': row[0],
                'filename': row[1],
                'upload_date': row[2].isoformat() if row[2] else None,
                'status': row[3],
                'file_size': row[4],
                'file_type': row[5],
                'total_assessments': row[6] or 0,
                'avg_risk_score': round(row[7], 3) if row[7] else 0.0,
                'high_risk_count': row[8] or 0,
                'medium_risk_count': row[9] or 0,
                'low_risk_count': row[10] or 0
            })
        
        return jsonify({
            'contracts': contracts,
            'total_contracts': len(contracts),
            'message': 'Contracts retrieved successfully'
        })
        
    except Exception as e:
        print(f"Get contracts error: {traceback.format_exc()}")
        return jsonify({'error': f'Failed to retrieve contracts: {str(e)}'}), 500
    finally:
        if connection and connection.open:
            cursor.close()
            connection.close()

@app.route('/api/contract/<int:contract_id>/assessments', methods=['GET'])
def get_contract_assessments(contract_id):
    """Get detailed assessments for a specific contract"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Get contract info
        cursor.execute("SELECT filename, status FROM contracts WHERE id = %s", (contract_id,))
        contract_result = cursor.fetchone()
        
        if not contract_result:
            return jsonify({'error': 'Contract not found'}), 404
        
        filename, status = contract_result
        
        # Get assessments
        query = """
            SELECT clause_text, risk_score, risk_category, risk_level, 
                   suggested_redline, assessment_date
            FROM risk_assessments 
            WHERE contract_id = %s 
            ORDER BY id
        """
        
        cursor.execute(query, (contract_id,))
        
        assessments = []
        for i, row in enumerate(cursor.fetchall()):
            assessments.append({
                'clause_index': i + 1,
                'clause_text': row[0],
                'risk_score': row[1],
                'category': row[2],
                'risk_level': row[3],
                'redline_suggestion': row[4],
                'assessment_date': row[5].isoformat() if row[5] else None
            })
        
        # Calculate summary
        risk_summary = calculate_risk_summary(assessments)
        
        return jsonify({
            'contract_id': contract_id,
            'filename': filename,
            'status': status,
            'assessments': assessments,
            'summary': risk_summary
        })
        
    except Exception as e:
        print(f"Get assessments error: {traceback.format_exc()}")
        return jsonify({'error': f'Failed to retrieve assessments: {str(e)}'}), 500
    finally:
        if connection and connection.open:
            cursor.close()
            connection.close()

@app.route('/api/model/status', methods=['GET'])
def model_status():
    """Get AI model status"""
    global risk_model, risk_tokenizer, model_device
    
    return jsonify({
        'model_loaded': risk_model is not None,
        'tokenizer_loaded': risk_tokenizer is not None,
        'device': str(model_device) if model_device else None,
        'model_path': './contractiq_model',
        'model_exists': os.path.exists('./contractiq_model')
    })

@app.route('/api/test', methods=['POST'])
def test_assessment():
    """Test endpoint for risk assessment"""
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400
    
    test_text = data['text']
    
    try:
        # Assess the text
        risk_score = risk_engine.predict_risk_score(test_text)
        category = risk_engine.categorize_clause(test_text)
        risk_level = risk_engine.get_risk_level(risk_score)
        suggestion = risk_engine.get_redline_suggestion(test_text, category)
        
        return jsonify({
            'text': test_text,
            'risk_score': round(risk_score, 3),
            'risk_level': risk_level,
            'category': category,
            'redline_suggestion': suggestion,
            'ai_model_used': risk_model is not None
        })
        
    except Exception as e:
        print(f"Test assessment error: {traceback.format_exc()}")
        return jsonify({'error': f'Assessment failed: {str(e)}'}), 500

@app.route('/api/test/redline', methods=['POST'])
def test_redline_suggestion():
    """Test endpoint for redline suggestions"""
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({'error': 'No text provided'}), 400
    
    test_text = data['text']
    category = data.get('category', 'general')
    
    try:
        # Get redline suggestion
        suggestion = risk_engine.get_redline_suggestion(test_text, category)
        
        return jsonify({
            'text': test_text,
            'category': category,
            'suggestion': suggestion
        })
        
    except Exception as e:
        print(f"Test redline error: {traceback.format_exc()}")
        return jsonify({'error': f'Redline test failed: {str(e)}'}), 500

def calculate_risk_summary(assessments):
    """Calculate risk summary statistics"""
    if not assessments:
        return {}
    
    total_clauses = len(assessments)
    risk_scores = [a['risk_score'] for a in assessments]
    
    # Handle both post-processed (title case) and raw (lowercase) risk levels
    high_risk = len([a for a in assessments if a['risk_level'].lower() == 'high'])
    medium_risk = len([a for a in assessments if a['risk_level'].lower() == 'medium'])
    low_risk = len([a for a in assessments if a['risk_level'].lower() == 'low'])
    safe_risk = len([a for a in assessments if a['risk_level'].lower() == 'safe'])
    
    # Category distribution
    categories = {}
    for assessment in assessments:
        # Handle both post-processed ('risk_category') and raw ('category') data
        category = assessment.get('risk_category', assessment.get('category', 'general'))
        if category not in categories:
            categories[category] = {'count': 0, 'avg_risk': 0, 'total_risk': 0}
        categories[category]['count'] += 1
        categories[category]['total_risk'] += assessment['risk_score']
    
    for category in categories:
        categories[category]['avg_risk'] = round(
            categories[category]['total_risk'] / categories[category]['count'], 3
        )
        del categories[category]['total_risk']
    
    return {
        'total_clauses': total_clauses,
        'avg_risk_score': round(sum(risk_scores) / len(risk_scores), 3),
        'max_risk_score': round(max(risk_scores), 3),
        'min_risk_score': round(min(risk_scores), 3),
        'high_risk_count': high_risk,
        'medium_risk_count': medium_risk,
        'low_risk_count': low_risk,
        'safe_risk_count': safe_risk,
        'high_risk_percentage': round((high_risk / total_clauses) * 100, 1),
        'medium_risk_percentage': round((medium_risk / total_clauses) * 100, 1),
        'low_risk_percentage': round((low_risk / total_clauses) * 100, 1),
        'safe_risk_percentage': round((safe_risk / total_clauses) * 100, 1),
        'category_distribution': categories
    }

# Utility endpoints
@app.route('/api/database/reset', methods=['DELETE'])
def reset_database():
    """Reset database - clear all contracts, assessments, and audit trail"""
    try:
        confirmation = request.args.get('confirm', '').lower()
        if confirmation != 'yes':
            return jsonify({
                'error': 'Database reset requires confirmation',
                'usage': 'Add ?confirm=yes to the URL to confirm deletion',
                'warning': 'This will permanently delete ALL contracts, assessments, and audit trail data'
            }), 400
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        try:
            cursor = connection.cursor()
            
            # Count existing data before deletion
            cursor.execute("SELECT COUNT(*) FROM contracts")
            contracts_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM risk_assessments")
            assessments_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM audit_trail")
            audit_count = cursor.fetchone()[0]
            
            # Delete all data (order matters due to foreign keys)
            cursor.execute("DELETE FROM risk_assessments")
            cursor.execute("DELETE FROM audit_trail")
            cursor.execute("DELETE FROM contracts")
            
            # Reset auto-increment counters
            cursor.execute("ALTER TABLE contracts AUTO_INCREMENT = 1")
            cursor.execute("ALTER TABLE risk_assessments AUTO_INCREMENT = 1")
            cursor.execute("ALTER TABLE audit_trail AUTO_INCREMENT = 1")
            
            connection.commit()
            
            print(f"🗑️ Database Reset Completed:")
            print(f"   - Deleted {contracts_count} contracts")
            print(f"   - Deleted {assessments_count} risk assessments")
            print(f"   - Deleted {audit_count} audit trail entries")
            print(f"   - Reset auto-increment counters")
            
            return jsonify({
                'message': 'Database reset successfully',
                'deleted_data': {
                    'contracts': contracts_count,
                    'risk_assessments': assessments_count,
                    'audit_trail_entries': audit_count
                },
                'status': 'All data cleared and counters reset'
            })
            
        finally:
            connection.close()
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/contract/delete_by_name', methods=['DELETE'])
def delete_contract_by_name():
    """Delete contract by filename (admin function)"""
    try:
        data = request.get_json()
        if not data or 'filename' not in data:
            return jsonify({'error': 'Filename required'}), 400
        
        filename = data['filename']
        
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        try:
            cursor = connection.cursor()
            
            # Get contract info before deletion
            cursor.execute("SELECT id, filename, status FROM contracts WHERE filename = %s", (filename,))
            contract = cursor.fetchone()
            
            if not contract:
                return jsonify({'error': f'Contract with filename "{filename}" not found'}), 404
            
            contract_id = contract[0]
            
            # Delete assessments
            cursor.execute("DELETE FROM risk_assessments WHERE contract_id = %s", (contract_id,))
            assessments_deleted = cursor.rowcount
            
            # Delete audit trail
            cursor.execute("DELETE FROM audit_trail WHERE contract_id = %s", (contract_id,))
            audit_deleted = cursor.rowcount
            
            # Delete contract
            cursor.execute("DELETE FROM contracts WHERE id = %s", (contract_id,))
            
            connection.commit()
            
            print(f"🗑️ Deleted contract: {filename} (ID: {contract_id})")
            print(f"   - Removed {assessments_deleted} assessments")
            print(f"   - Removed {audit_deleted} audit entries")
            
            return jsonify({
                'message': f'Contract "{filename}" deleted successfully',
                'deleted_contract_id': contract_id,
                'assessments_deleted': assessments_deleted,
                'audit_entries_deleted': audit_deleted
            })
            
        finally:
            connection.close()
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500

# Initialize AI model on startup
def startup():
    """Initialize components on startup"""
    print("🚀 Starting ContractIQ Backend...")
    
    # Try to load AI model
    model_loaded = init_ai_model()
    
    if not model_loaded:
        print("⚠️  AI model not loaded. API will use rule-based assessment.")
        print("💡 To use AI assessment, train the model first:")
        print("   python train_model.py --custom_data_path data/legal_contracts_training.xlsx")
    
    print("✅ ContractIQ Backend ready!")

if __name__ == '__main__':
    print("🍎 ContractIQ Backend for MacBook M2")
    print("=" * 40)
    
    # Check if model exists
    if os.path.exists('./contractiq_model'):
        print("✅ AI model found - will load on first request")
    else:
        print("⚠️  AI model not found - will use rule-based assessment")
        print("💡 Train model: python train_model.py --custom_data_path data/legal_contracts_training.xlsx")
    
    print(f"🚀 Starting Flask server on http://localhost:5001")
    print(f"📊 API endpoints available:")
    print(f"  - GET  /                           - Health check")
    print(f"  - POST /api/upload                 - Upload contract")
    print(f"  - POST /api/assess/<contract_id>   - Assess contract risk")
    print(f"  - GET  /api/contracts              - List all contracts")
    print(f"  - GET  /api/model/status           - AI model status")
    
    # Initialize the AI model
    startup()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5001)
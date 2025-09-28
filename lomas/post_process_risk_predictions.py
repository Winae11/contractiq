#!/usr/bin/env python3
"""
LegalBERT Contract Risk Prediction Post-Processing Function

This module provides comprehensive post-processing for LegalBERT contract risk predictions,
including normalization, heuristic boosts, boilerplate detection, and risk level classification.
"""

import re
from typing import List, Dict, Any


def post_process_risk_predictions(clauses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Post-process LegalBERT contract risk predictions with normalization, 
    heuristic boosts, and boilerplate detection.
    
    Args:
        clauses: List of clause dictionaries containing:
            - "clause_number": int - Sequential clause identifier
            - "clause_text": str - Full text of the contract clause
            - "risk_score": float - Raw risk score (can be >1 from heuristics)
            - "risk_level": str - Current risk level classification
            - "risk_category": str - Risk category (liability, payment, etc.)
            - "suggestion": str - Redline suggestion text
    
    Returns:
        List of updated clause dictionaries with:
            - Normalized risk scores [0,1]
            - Applied heuristic boosts (capped at 1.0)
            - Boilerplate detection and "Safe" classification
            - Updated risk levels based on enhanced thresholds
            - All original fields preserved and enhanced
    
    Risk Level Thresholds:
        - High Risk: >= 0.75
        - Medium Risk: 0.55 - 0.74
        - Low Risk: 0.35 - 0.54
        - Safe: < 0.35
    """
    
    # Enhanced risk thresholds for accurate classification
    RISK_THRESHOLDS = {
        'safe': 0.35,
        'low': 0.55, 
        'medium': 0.75,
        'high': 1.0
    }
    
    # Heuristic boost amount for high-risk patterns
    HEURISTIC_BOOST = 0.15
    
    processed_clauses = []
    
    for clause in clauses:
        # Create a copy to avoid modifying original data
        processed_clause = clause.copy()
        
        # Step 1: Normalize risk score to [0,1] range
        raw_risk_score = float(clause.get('risk_score', 0.0))
        normalized_score = min(max(raw_risk_score, 0.0), 1.0)
        
        # Step 2: Extract clause text for analysis
        clause_text = clause.get('clause_text', '').strip()
        clause_lower = clause_text.lower()
        
        # Step 3: Apply heuristic boosts for high-risk patterns
        boosted_score = normalized_score
        boost_applied = False
        boost_reason = ""
        
        # High-risk patterns that warrant score increases
        high_risk_patterns = [
            # Unlimited liability patterns
            (r'unlimited.*liability', 'unlimited liability exposure'),
            (r'any.*and.*all.*damages', 'broad damage liability'),
            (r'liable.*for.*any.*damages', 'extensive liability scope'),
            
            # Sole discretion termination patterns  
            (r'sole.*discretion.*terminat', 'sole discretion termination'),
            (r'may.*terminate.*at.*any.*time.*without', 'unrestricted termination rights'),
            (r'terminate.*immediately.*without.*cause', 'immediate termination without cause'),
            
            # No termination rights patterns
            (r'no.*termination.*rights', 'no termination rights granted'),
            (r'cannot.*be.*terminated', 'non-terminable agreement'),
            (r'irrevocable.*agreement', 'irrevocable commitment')
        ]
        
        # Check for high-risk patterns and apply boosts
        for pattern, reason in high_risk_patterns:
            if re.search(pattern, clause_lower, re.IGNORECASE):
                boosted_score = min(boosted_score + HEURISTIC_BOOST, 1.0)
                boost_applied = True
                boost_reason = reason
                break
        
        # Step 4: Identify and handle boilerplate clauses
        is_boilerplate = _is_boilerplate_clause(clause_text)
        
        # Step 5: Apply special handling for short clauses without obligations
        is_short_safe = _is_short_safe_clause(clause_text)
        
        # Step 6: Determine final risk score and level
        if is_short_safe:
            # Very short clauses with no obligations are automatically safe
            final_risk_score = 0.0
            final_risk_level = "Safe"
            adjustment_reason = "Short clause with no legal obligations"
            
        elif is_boilerplate and boosted_score < RISK_THRESHOLDS['low']:
            # Boilerplate clauses are safe unless boosted to concerning levels
            final_risk_score = min(boosted_score, RISK_THRESHOLDS['safe'] * 0.9)
            final_risk_level = "Safe" 
            adjustment_reason = "Standard boilerplate clause"
            
        else:
            # Apply normal risk classification with boosts
            final_risk_score = boosted_score
            final_risk_level = _classify_risk_level(final_risk_score, RISK_THRESHOLDS)
            adjustment_reason = boost_reason if boost_applied else "Standard risk assessment"
        
        # Step 7: Update clause dictionary with processed results
        processed_clause.update({
            'risk_score': round(final_risk_score, 3),
            'raw_risk_score': round(normalized_score, 3),
            'risk_level': final_risk_level,
            'is_boilerplate': is_boilerplate,
            'boost_applied': boost_applied,
            'adjustment_reason': adjustment_reason,
            'processing_notes': {
                'normalized_from': raw_risk_score,
                'boost_amount': HEURISTIC_BOOST if boost_applied else 0.0,
                'final_classification': final_risk_level
            }
        })
        
        processed_clauses.append(processed_clause)
    
    # Step 8: Sort clauses by risk score (highest first) for prioritized review
    processed_clauses.sort(key=lambda x: x['risk_score'], reverse=True)
    
    return processed_clauses


def _is_boilerplate_clause(clause_text: str) -> bool:
    """
    Identify boilerplate clauses that should typically be classified as "Safe".
    
    Args:
        clause_text: The contract clause text to analyze
        
    Returns:
        True if the clause appears to be standard boilerplate, False otherwise
    """
    clause_lower = clause_text.lower().strip()
    
    # Boilerplate patterns that indicate standard, low-risk contract language
    boilerplate_patterns = [
        # Company identification and addresses
        r'company.*name.*address',
        r'principal.*place.*of.*business', 
        r'registered.*office.*address',
        r'incorporation.*details',
        r'business.*registration.*number',
        
        # Signature and execution blocks
        r'in.*witness.*whereof.*parties',
        r'executed.*as.*of.*the.*date',
        r'signature.*page.*follows',
        r'duly.*authorized.*representative',
        r'notarization.*acknowledgment',
        
        # Standard boilerplate provisions
        r'entire.*agreement.*between.*parties',
        r'this.*agreement.*constitutes.*the.*entire',
        r'severability.*provision',
        r'if.*any.*provision.*is.*invalid',
        r'notices.*shall.*be.*in.*writing',
        r'written.*notice.*requirements',
        r'headings.*are.*for.*convenience.*only',
        r'governing.*law.*and.*jurisdiction',
        
        # Page headers and formatting
        r'page.*\d+.*of.*\d+',
        r'contract.*page.*header',
        r'document.*footer.*information'
    ]
    
    # Check if clause matches any boilerplate patterns
    for pattern in boilerplate_patterns:
        if re.search(pattern, clause_lower, re.IGNORECASE):
            return True
    
    return False


def _is_short_safe_clause(clause_text: str) -> bool:
    """
    Identify very short clauses without legal obligations that should be "Safe".
    
    Args:
        clause_text: The contract clause text to analyze
        
    Returns:
        True if clause is short and contains no obligations, False otherwise
    """
    clause_text = clause_text.strip()
    clause_lower = clause_text.lower()
    
    # Must be very short to qualify for automatic safe classification
    if len(clause_text) >= 25:
        return False
    
    # Obligation keywords that indicate legal requirements
    obligation_keywords = [
        'shall', 'must', 'will', 'agrees', 'liable', 'responsible', 
        'required', 'obligated', 'bound', 'covenant', 'undertake'
    ]
    
    # If clause contains any obligation keywords, it's not automatically safe
    has_obligations = any(keyword in clause_lower for keyword in obligation_keywords)
    
    # Short clause with no obligations is safe (e.g., "Effective Date: Jan 1, 2024")
    return not has_obligations


def _classify_risk_level(risk_score: float, thresholds: Dict[str, float]) -> str:
    """
    Classify risk score into appropriate risk level category.
    
    Args:
        risk_score: Normalized risk score between 0.0 and 1.0
        thresholds: Dictionary of risk level thresholds
        
    Returns:
        Risk level string: "High", "Medium", "Low", or "Safe"
    """
    if risk_score >= thresholds['medium']:
        return "High"
    elif risk_score >= thresholds['low']:
        return "Medium"
    elif risk_score >= thresholds['safe']:
        return "Low"
    else:
        return "Safe"


# Example usage and testing
if __name__ == "__main__":
    # Example test data
    sample_clauses = [
        {
            "clause_number": 1,
            "clause_text": "Company ABC Inc., Address: 123 Main St, City State ZIP",
            "risk_score": 0.6,
            "risk_level": "Medium",
            "risk_category": "general",
            "suggestion": "Standard company information"
        },
        {
            "clause_number": 2, 
            "clause_text": "Contractor shall have unlimited liability for any and all damages arising from this agreement",
            "risk_score": 0.5,
            "risk_level": "Medium",
            "risk_category": "liability",
            "suggestion": "Consider limiting liability exposure"
        },
        {
            "clause_number": 3,
            "clause_text": "Effective Date: January 1, 2024",
            "risk_score": 0.3,
            "risk_level": "Low", 
            "risk_category": "general",
            "suggestion": "Standard effective date clause"
        },
        {
            "clause_number": 4,
            "clause_text": "This agreement constitutes the entire agreement between the parties",
            "risk_score": 0.4,
            "risk_level": "Low",
            "risk_category": "general", 
            "suggestion": "Standard entire agreement clause"
        }
    ]
    
    # Process the sample clauses
    processed = post_process_risk_predictions(sample_clauses)
    
    # Display results
    print("🔍 LegalBERT Risk Prediction Post-Processing Results")
    print("=" * 60)
    
    for clause in processed:
        print(f"\nClause {clause['clause_number']}: {clause['risk_level']}")
        print(f"  Text: {clause['clause_text'][:50]}...")
        print(f"  Risk Score: {clause['risk_score']} (was {clause['raw_risk_score']})")
        print(f"  Boilerplate: {clause['is_boilerplate']}")
        print(f"  Boost Applied: {clause['boost_applied']}")
        print(f"  Reason: {clause['adjustment_reason']}")
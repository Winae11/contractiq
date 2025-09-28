#!/usr/bin/env python3
"""
ContractIQ - Simplified Flask App for Deployment
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
import os
import uuid
import json
import re
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__, 
           template_folder='frontend/templates',
           static_folder='frontend/static')
CORS(app)
app.secret_key = 'contractiq-secret-key-2024'

# Configuration
app.config['UPLOAD_FOLDER'] = './uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# In-memory storage for demo (replace with database in production)
contracts_db = {}
assessments_db = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def simple_risk_assessment(text):
    """Simple rule-based risk assessment for demo"""
    text_lower = text.lower()
    
    # High risk patterns
    high_risk_patterns = [
        'unlimited liability', 'punitive damages', 'liquidated damages',
        'immediately terminate', 'without limitation', 'sole discretion'
    ]
    
    # Medium risk patterns
    medium_risk_patterns = [
        'consequential damages', 'material breach', 'indemnify',
        'hold harmless', 'exclusive remedy'
    ]
    
    # Low risk patterns
    low_risk_patterns = [
        'governing law', 'force majeure', 'entire agreement',
        'notice provision', 'effective date'
    ]
    
    # Calculate risk score
    risk_score = 0.3  # Base score
    
    for pattern in high_risk_patterns:
        if pattern in text_lower:
            risk_score += 0.3
    
    for pattern in medium_risk_patterns:
        if pattern in text_lower:
            risk_score += 0.2
    
    for pattern in low_risk_patterns:
        if pattern in text_lower:
            risk_score += 0.1
    
    # Cap at 0.95
    risk_score = min(risk_score, 0.95)
    
    # Determine risk level
    if risk_score >= 0.75:
        risk_level = 'High Risk'
    elif risk_score >= 0.55:
        risk_level = 'Medium Risk'
    elif risk_score >= 0.35:
        risk_level = 'Low Risk'
    else:
        risk_level = 'Safe'
    
    return risk_score, risk_level

def split_into_clauses(text):
    """Simple clause splitting"""
    # Split by paragraphs or numbered sections
    clauses = []
    
    # Try numbered sections first
    sections = re.split(r'\n\s*\d+\.\s+', text)
    if len(sections) > 3:
        clauses = [s.strip() for s in sections[1:] if s.strip() and len(s.strip()) > 20]
    
    # Fallback to paragraphs
    if len(clauses) < 3:
        paragraphs = re.split(r'\n\s*\n', text)
        clauses = [p.strip() for p in paragraphs if p.strip() and len(p.strip()) > 20]
    
    # Limit to reasonable number
    return clauses[:50]

# Routes
@app.route('/')
def home():
    """Home page"""
    # Get system status
    system_status = {
        'backend_connected': True,
        'total_contracts': len(contracts_db),
        'model_loaded': False  # Simple demo mode
    }
    
    # Get recent contracts
    recent_contracts = []
    for contract_id, contract in list(contracts_db.items())[-5:]:
        contract_data = contract.copy()
        contract_data['id'] = contract_id
        
        # Add assessment summary if available
        if contract_id in assessments_db:
            assessments = assessments_db[contract_id]
            if assessments:
                avg_risk = sum(a['risk_score'] for a in assessments) / len(assessments)
                contract_data['avg_risk_score'] = avg_risk
                contract_data['high_risk_count'] = len([a for a in assessments if a['risk_level'] == 'High Risk'])
                contract_data['medium_risk_count'] = len([a for a in assessments if a['risk_level'] == 'Medium Risk'])
                contract_data['low_risk_count'] = len([a for a in assessments if a['risk_level'] == 'Low Risk'])
        
        recent_contracts.append(contract_data)
    
    return render_template('home.html', 
                         system_status=system_status,
                         contracts=recent_contracts)

@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    contracts = []
    for contract_id, contract in contracts_db.items():
        contract_data = contract.copy()
        contract_data['id'] = contract_id
        
        # Add assessment summary
        if contract_id in assessments_db:
            assessments = assessments_db[contract_id]
            if assessments:
                avg_risk = sum(a['risk_score'] for a in assessments) / len(assessments)
                contract_data['avg_risk_score'] = avg_risk
                contract_data['total_assessments'] = len(assessments)
        
        contracts.append(contract_data)
    
    return render_template('dashboard.html', contracts=contracts)

@app.route('/upload')
def upload_contract():
    """Upload contract page"""
    return render_template('upload.html')

@app.route('/upload', methods=['POST'])
def upload_contract_post():
    """Handle contract upload"""
    try:
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('upload_contract'))
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('upload_contract'))
        
        if not allowed_file(file.filename):
            flash('File type not allowed. Use PDF, DOCX, or TXT', 'error')
            return redirect(url_for('upload_contract'))
        
        # Save file temporarily and extract text
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Simple text extraction (for demo)
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
        except:
            text = "Sample contract text for demonstration purposes."
        
        # Clean up file
        if os.path.exists(filepath):
            os.remove(filepath)
        
        # Store in memory
        contract_id = str(uuid.uuid4())
        contracts_db[contract_id] = {
            'filename': filename,
            'content': text,
            'upload_date': datetime.now(),
            'status': 'uploaded',
            'file_size': len(text),
            'file_type': filename.rsplit('.', 1)[1].lower() if '.' in filename else 'txt'
        }
        
        flash(f'Contract "{filename}" uploaded successfully!', 'success')
        return redirect(url_for('assess_contract', contract_id=contract_id))
        
    except Exception as e:
        flash(f'Upload failed: {str(e)}', 'error')
        return redirect(url_for('upload_contract'))

@app.route('/assess/<contract_id>')
def assess_contract(contract_id):
    """Assess contract page"""
    if contract_id not in contracts_db:
        flash('Contract not found', 'error')
        return redirect(url_for('dashboard'))
    
    contract = contracts_db[contract_id]
    
    # Perform assessment if not done
    if contract_id not in assessments_db:
        text = contract['content']
        clauses = split_into_clauses(text)
        
        assessments = []
        for i, clause in enumerate(clauses):
            risk_score, risk_level = simple_risk_assessment(clause)
            
            assessments.append({
                'clause_index': i + 1,
                'clause_text': clause[:200] + '...' if len(clause) > 200 else clause,
                'risk_score': round(risk_score, 3),
                'risk_level': risk_level,
                'category': 'general',
                'redline_suggestion': f'Review this {risk_level.lower()} clause carefully'
            })
        
        assessments_db[contract_id] = assessments
        contracts_db[contract_id]['status'] = 'assessed'
    
    return render_template('assess.html', 
                         contract=contract,
                         contract_id=contract_id)

@app.route('/analysis/<contract_id>')
def analysis(contract_id):
    """Analysis results page"""
    if contract_id not in contracts_db:
        flash('Contract not found', 'error')
        return redirect(url_for('dashboard'))
    
    contract = contracts_db[contract_id]
    assessments = assessments_db.get(contract_id, [])
    
    # Calculate summary
    if assessments:
        total_clauses = len(assessments)
        avg_risk = sum(a['risk_score'] for a in assessments) / total_clauses
        high_risk = len([a for a in assessments if a['risk_level'] == 'High Risk'])
        medium_risk = len([a for a in assessments if a['risk_level'] == 'Medium Risk'])
        low_risk = len([a for a in assessments if a['risk_level'] == 'Low Risk'])
        safe_risk = len([a for a in assessments if a['risk_level'] == 'Safe'])
        
        summary = {
            'total_clauses': total_clauses,
            'avg_risk_score': round(avg_risk, 3),
            'high_risk_count': high_risk,
            'medium_risk_count': medium_risk,
            'low_risk_count': low_risk,
            'safe_risk_count': safe_risk
        }
    else:
        summary = {}
    
    return render_template('analysis.html',
                         contract=contract,
                         contract_id=contract_id,
                         assessments=assessments,
                         summary=summary)

@app.route('/test')
def test_clause():
    """Test clause page"""
    return render_template('test.html')

@app.route('/test', methods=['POST'])
def test_clause_post():
    """Handle clause testing"""
    clause_text = request.form.get('clause_text', '').strip()
    
    if not clause_text:
        flash('Please enter some text to analyze', 'error')
        return redirect(url_for('test_clause'))
    
    # Perform assessment
    risk_score, risk_level = simple_risk_assessment(clause_text)
    
    result = {
        'text': clause_text,
        'risk_score': round(risk_score, 3),
        'risk_level': risk_level,
        'category': 'general',
        'suggestion': f'This clause has {risk_level.lower()}. Review carefully.'
    }
    
    return render_template('test.html', result=result)

@app.route('/settings')
def settings():
    """Settings page"""
    return render_template('settings.html')

# API endpoints for AJAX calls
@app.route('/api/assess/<contract_id>', methods=['POST'])
def api_assess_contract(contract_id):
    """API endpoint for contract assessment"""
    try:
        if contract_id not in contracts_db:
            return jsonify({'error': 'Contract not found'}), 404
        
        contract = contracts_db[contract_id]
        text = contract['content']
        clauses = split_into_clauses(text)
        
        assessments = []
        for i, clause in enumerate(clauses):
            risk_score, risk_level = simple_risk_assessment(clause)
            
            assessments.append({
                'clause_index': i + 1,
                'clause_text': clause[:200] + '...' if len(clause) > 200 else clause,
                'risk_score': round(risk_score, 3),
                'risk_level': risk_level,
                'category': 'general',
                'redline_suggestion': f'Review this {risk_level.lower()} clause carefully'
            })
        
        assessments_db[contract_id] = assessments
        contracts_db[contract_id]['status'] = 'assessed'
        
        return jsonify({
            'contract_id': contract_id,
            'assessments': assessments,
            'message': 'Assessment completed successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Custom filters for templates
@app.template_filter('filesize')
def filesize_filter(size):
    """Convert bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"

@app.template_filter('datetime')
def datetime_filter(dt):
    """Format datetime for display"""
    if isinstance(dt, datetime):
        return dt.strftime('%Y-%m-%d %H:%M')
    return str(dt)

if __name__ == '__main__':
    print("🚀 ContractIQ - Deployment Ready Version")
    print("=" * 50)
    print("✅ Simplified for free deployment")
    print("🌐 Ready for Render/Heroku/Railway")
    print("📊 Demo mode with in-memory storage")
    print("🔗 Visit: http://localhost:5000")
    
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import requests
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "supersecret")

# Backend API Configuration
BACKEND_URL = "http://localhost:5001"
REQUEST_TIMEOUT = 10

def make_api_request(endpoint, method='GET', data=None, files=None):
    """Centralized API request handler with proper error handling"""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        print(f"Making {method} request to: {url}")
        
        if method == 'GET':
            print("Sending GET request")
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
        elif method == 'POST':
            if files:
                print(f"Sending POST request with files: {list(files.keys())}")
                response = requests.post(url, files=files, data=data, timeout=REQUEST_TIMEOUT)
            else:
                print("Sending POST request with JSON data")
                response = requests.post(url, json=data, timeout=REQUEST_TIMEOUT)
        elif method == 'DELETE':
            print("Sending DELETE request")
            response = requests.delete(url, json=data, timeout=REQUEST_TIMEOUT)
        
        print(f"Response status: {response.status_code}")
        
        print("Returning response")
        return response
    except requests.exceptions.ConnectionError as e:
        print(f"Connection error: {e}")
        flash("Backend service is not available. Please ensure the API server is running.", "danger")
        return None
    except requests.exceptions.Timeout as e:
        print(f"Timeout error: {e}")
        flash("Request timed out. Please try again.", "warning")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request exception: {e}")
        flash(f"API request failed: {str(e)}", "danger")
        return None
    except Exception as e:
        print(f"Unexpected error in make_api_request: {e}")
        flash(f"Unexpected error: {str(e)}", "danger")
        return None

@app.route("/")
def home():
    """Enhanced home page with system status"""
    contracts = []
    system_status = {"backend_connected": False, "total_contracts": 0, "model_loaded": False}
    
    # Check backend connection and get contracts
    response = make_api_request("/api/contracts")
    if response and response.status_code == 200:
        try:
            data = response.json()
            contracts = data.get("contracts", [])
            system_status["backend_connected"] = True
            system_status["total_contracts"] = len(contracts)
            
            # Process contracts to ensure safe data types
            for contract in contracts:
                # Ensure risk counts are integers
                contract["high_risk_count"] = int(contract.get("high_risk_count", 0))
                contract["medium_risk_count"] = int(contract.get("medium_risk_count", 0))
                contract["low_risk_count"] = int(contract.get("low_risk_count", 0))
                
                # Ensure avg_risk_score is float
                if contract.get("avg_risk_score"):
                    try:
                        contract["avg_risk_score"] = float(contract["avg_risk_score"])
                    except (ValueError, TypeError):
                        contract["avg_risk_score"] = 0.0
                else:
                    contract["avg_risk_score"] = 0.0
        except Exception as e:
            print(f"Error processing contracts data: {e}")
            contracts = []
    
    # Check AI model status
    model_response = make_api_request("/api/model/status")
    if model_response and model_response.status_code == 200:
        try:
            model_data = model_response.json()
            system_status["model_loaded"] = model_data.get("model_loaded", False)
        except Exception as e:
            print(f"Error processing model status: {e}")
    
    return render_template("home.html", 
                         contracts=contracts[:6],  # Show top 6 recent contracts
                         system_status=system_status)

@app.route("/upload", methods=["GET", "POST"])
def upload_contract():
    """Enhanced upload with progress tracking and validation"""
    if request.method == "POST":
        # Validate file upload
        if 'file' not in request.files:
            flash("Please select a file to upload.", "danger")
            return redirect(url_for("upload_contract"))
        
        file = request.files['file']
        if file.filename == '':
            flash("No file selected.", "danger")
            return redirect(url_for("upload_contract"))
        
        # Check file extension
        allowed_extensions = {'.pdf', '.docx', '.txt'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in allowed_extensions:
            flash(f"Invalid file type. Please upload {', '.join(allowed_extensions)} files only.", "danger")
            return redirect(url_for("upload_contract"))
        
        # Check file size (16MB limit)
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > 16 * 1024 * 1024:  # 16MB
            flash("File size exceeds 16MB limit.", "danger")
            return redirect(url_for("upload_contract"))
        
        try:
            # Reset file pointer to beginning
            file.seek(0)
            files = {"file": (file.filename, file.read(), file.content_type)}
            print(f"Uploading file: {file.filename}")
            response = make_api_request("/api/upload", method='POST', files=files)
            print(f"Got response object: {response}")
            print(f"Response is None: {response is None}")
            print(f"Response is falsy: {not response}")
            
            if response is None:
                print("No response from backend")
                return redirect(url_for("upload_contract"))
            
            print(f"Backend response status: {response.status_code}")
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"Response data: {data}")
                    contract_id = data.get('contract_id')
                    filename = data.get('filename')
                    if contract_id:
                        print(f"Redirecting to assess contract {contract_id}")
                        flash(f"Contract '{filename}' uploaded successfully!", "success")
                        return redirect(url_for("assess_contract", contract_id=contract_id))
                    else:
                        print("No contract ID in response")
                        flash("Upload successful but no contract ID returned.", "warning")
                        return redirect(url_for("dashboard"))
                except Exception as e:
                    print(f"Error parsing upload response: {e}")
                    print(f"Response content: {response.text}")
                    flash("Upload may have succeeded but response parsing failed.", "warning")
                    return redirect(url_for("dashboard"))
            elif response.status_code == 409:
                # Handle duplicate file - redirect to assess existing contract
                try:
                    data = response.json()
                    print(f"409 response data: {data}")
                    existing_contract = data.get('existing_contract', {})
                    contract_id = existing_contract.get('id')
                    if contract_id:
                        flash(f"Contract '{existing_contract.get('filename')}' already exists. Redirecting to assessment.", "info")
                        return redirect(url_for("assess_contract", contract_id=contract_id))
                    else:
                        print("No contract ID in 409 response")
                        flash("File already exists but couldn't get contract details.", "warning")
                        return redirect(url_for("dashboard"))
                except Exception as e:
                    print(f"Error parsing 409 response: {e}")
                    flash("File already exists. Please check dashboard.", "warning")
                    return redirect(url_for("dashboard"))
            else:
                try:
                    error_data = response.json()
                    flash(f"Upload failed: {error_data.get('error', 'Unknown error')}", "danger")
                except:
                    flash("Upload failed. Please try again.", "danger")
        
        except Exception as e:
            flash(f"Upload error: {str(e)}", "danger")
    
    return render_template("upload.html")

@app.route("/assess/<int:contract_id>", methods=["GET", "POST"])
def assess_contract(contract_id):
    """Trigger contract assessment"""
    if request.method == "POST":
        response = make_api_request(f"/api/assess/{contract_id}", method='POST')
        
        if response and response.status_code == 200:
            flash("Contract assessment completed successfully!", "success")
            return redirect(url_for("analysis", contract_id=contract_id))
        else:
            flash("Assessment failed. Please try again.", "danger")
            return redirect(url_for("dashboard"))
    
    # GET request - show assessment confirmation page
    response = make_api_request(f"/api/contracts")
    if response and response.status_code == 200:
        try:
            contracts = response.json().get("contracts", [])
            contract = next((c for c in contracts if c['id'] == contract_id), None)
            if contract:
                return render_template("assess.html", contract=contract)
        except Exception as e:
            print(f"Error loading contract for assessment: {e}")
    
    flash("Contract not found.", "danger")
    return redirect(url_for("dashboard"))

@app.route("/dashboard")
def dashboard():
    """Enhanced dashboard with filtering and sorting"""
    contracts = []
    stats = {
        "total": 0,
        "assessed": 0,
        "pending": 0,
        "high_risk": 0,
        "avg_risk": 0.0
    }
    
    response = make_api_request("/api/contracts")
    if response and response.status_code == 200:
        try:
            data = response.json()
            contracts = data.get("contracts", [])
            
            # Process contracts and calculate stats
            for contract in contracts:
                # Update basic stats
                stats["total"] += 1
                
                if contract.get("status") == "assessed":
                    stats["assessed"] += 1
                else:
                    stats["pending"] += 1
                
                # Ensure risk counts are integers
                contract["high_risk_count"] = int(contract.get("high_risk_count", 0))
                contract["medium_risk_count"] = int(contract.get("medium_risk_count", 0))
                contract["low_risk_count"] = int(contract.get("low_risk_count", 0))
                
                # Process risk scores
                if "avg_risk_score" in contract and contract["avg_risk_score"] is not None:
                    try:
                        risk_score = float(contract["avg_risk_score"])
                        contract["avg_risk_score"] = risk_score
                        contract["risk_percentage"] = f"{risk_score * 100:.0f}%"
                        if risk_score >= 0.7:  # 70% or higher is high risk
                            stats["high_risk"] += 1
                    except (ValueError, TypeError):
                        contract["risk_percentage"] = "0%"
                        contract["avg_risk_score"] = 0.0
                else:
                    contract["risk_percentage"] = "0%"
                    contract["avg_risk_score"] = 0.0
            
            # Calculate average risk
            if stats["total"] > 0:
                total_risk = sum(float(c.get("avg_risk_score", 0)) for c in contracts)
                stats["avg_risk"] = round(total_risk / stats["total"], 3)
        except Exception as e:
            print(f"Error processing dashboard data: {e}")
    
    return render_template(
        "dashboard.html",
        contracts=contracts,
        stats=stats
    )

@app.route("/analysis/<int:contract_id>")
def analysis(contract_id):
    """Enhanced analysis page with detailed insights"""
    response = make_api_request(f"/api/contract/{contract_id}/assessments")
    
    if not response:
        return redirect(url_for("dashboard"))
    
    if response.status_code == 200:
        try:
            data = response.json()
            
            # Process assessments for better visualization
            assessments = data.get("assessments", [])
            
            # Sort assessments by risk level (high first)
            risk_order = {"High": 5, "Medium": 4, "Low": 3, "Safe": 2}
            assessments.sort(key=lambda x: risk_order.get(x.get("risk_level", "Low"), 1), reverse=True)
            
            # Process summary data to ensure safe types
            summary = data.get("summary", {})
            if summary:
                # Ensure counts are integers
                for field in ["high_risk_count", "medium_risk_count", "low_risk_count", "safe_risk_count", "total_clauses"]:
                    if field in summary:
                        try:
                            summary[field] = int(summary[field])
                        except (ValueError, TypeError):
                            summary[field] = 0
                
                # Ensure risk scores are floats
                for field in ["avg_risk_score", "max_risk_score"]:
                    if field in summary:
                        try:
                            summary[field] = float(summary[field])
                        except (ValueError, TypeError):
                            summary[field] = 0.0
            
            return render_template(
                "analysis.html",
                contract_id=contract_id,
                filename=data.get("filename", "Unknown Contract"),
                status=data.get("status", "unknown"),
                summary=summary,
                assessments=assessments
            )
        except Exception as e:
            print(f"Error processing analysis data: {e}")
            flash("Error loading contract analysis.", "danger")
    else:
        flash("Failed to load contract analysis.", "danger")
    
    return redirect(url_for("dashboard"))

@app.route("/test", methods=["GET", "POST"])
def test_clause():
    """Enhanced clause testing with better UX"""
    result = None
    sample_clauses = [
        "The Company shall have unlimited liability for any damages arising from this agreement.",
        "Either party may terminate this agreement with 30 days written notice.",
        "Both parties agree to maintain confidentiality for a period of 2 years.",
        "Payment terms are net 30 days from invoice date with 2% late fee."
    ]
    
    if request.method == "POST":
        clause = request.form.get("clause", "").strip()
        if not clause:
            flash("Please enter a clause to test.", "warning")
        elif len(clause) < 10:
            flash("Clause is too short. Please enter a more detailed clause.", "warning")
        else:
            response = make_api_request("/api/test", method='POST', data={"text": clause})
            if response and response.status_code == 200:
                try:
                    result = response.json()
                except Exception as e:
                    print(f"Error processing test result: {e}")
                    flash("Error processing test result.", "danger")
            else:
                flash("Test failed. Please try again.", "danger")
    
    return render_template("test.html", result=result, sample_clauses=sample_clauses)

@app.route("/settings")
def settings():
    """Enhanced settings page with system diagnostics"""
    model_status = {}
    backend_health = {}
    
    # Get model status
    model_response = make_api_request("/api/model/status")
    if model_response and model_response.status_code == 200:
        try:
            model_status = model_response.json()
        except Exception as e:
            print(f"Error getting model status: {e}")
    
    # Get backend health
    health_response = make_api_request("/")
    if health_response and health_response.status_code == 200:
        try:
            backend_health = health_response.json()
        except Exception as e:
            print(f"Error getting backend health: {e}")
    
    return render_template("settings.html", 
                         model_status=model_status,
                         backend_health=backend_health,
                         backend_url=BACKEND_URL)

@app.route("/api/assess/<int:contract_id>", methods=["POST"])
def api_assess_contract(contract_id):
    """AJAX endpoint for contract assessment"""
    response = make_api_request(f"/api/assess/{contract_id}", method='POST')
    
    if response and response.status_code == 200:
        return jsonify({"success": True, "message": "Assessment completed"})
    else:
        return jsonify({"success": False, "message": "Assessment failed"}), 500

@app.route("/database/reset", methods=["POST"])
def reset_database():
    """Reset database - clear all contracts and assessments"""
    response = make_api_request("/api/database/reset?confirm=yes", method='DELETE')
    
    if response and response.status_code == 200:
        flash("Database reset successfully!", "success")
    else:
        flash("Database reset failed!", "danger")
    
    return redirect(url_for("settings"))

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('errors/500.html'), 500

# Template filters
@app.template_filter('datetime')
def datetime_filter(value):
    """Format datetime for display"""
    if isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
            return dt.strftime('%Y-%m-%d %H:%M')
        except:
            return value
    return value

@app.template_filter('filesize')
def filesize_filter(value):
    """Format file size in human readable format"""
    try:
        size = int(value)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    except:
        return value

@app.template_filter('risk_color')
def risk_color_filter(risk_level):
    """Get Bootstrap color class for risk level"""
    colors = {
        'High': 'danger',
        'Medium': 'warning', 
        'Low': 'success',
        'Safe': 'secondary'
    }
    return colors.get(risk_level, 'secondary')

@app.template_filter('risk_icon')
def risk_icon_filter(risk_level):
    """Get Font Awesome icon for risk level"""
    icons = {
        'High': 'fa-circle-exclamation',
        'Medium': 'fa-circle-minus', 
        'Low': 'fa-circle-check',
        'Safe': 'fa-circle'
    }
    return icons.get(risk_level, 'fa-circle')

if __name__ == "__main__":
    print("ðŸš€ ContractIQ Frontend starting...")
    print(f"ðŸ“¡ Backend API: {BACKEND_URL}")
    app.run(debug=True, port=3000, host='0.0.0.0')
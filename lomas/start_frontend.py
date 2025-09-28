#!/usr/bin/env python3
"""
Start ContractIQ Flask Frontend
"""

import sys
import os

# Add frontend directory to path
frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend')
sys.path.insert(0, frontend_path)

# Import and run Flask app
from flask_app import app

if __name__ == "__main__":
    print("Starting ContractIQ Flask Frontend...")
    print("Frontend URL: http://localhost:5000")
    print("Backend API: http://localhost:5001")
    print("Make sure the backend is running first!")
    
    # Change to the frontend directory
    os.chdir(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
    app.run(debug=True, port=3000, host='0.0.0.0')
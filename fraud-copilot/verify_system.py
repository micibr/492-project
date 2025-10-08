#!/usr/bin/env python3
"""
System verification script for Fraud Detection Demo
"""
import json
import os
import sys
import requests
import subprocess

def check_file_exists(filepath, description):
    """Check if a file exists and report status."""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False

def check_json_valid(filepath, description):
    """Check if a JSON file is valid."""
    try:
        with open(filepath, 'r') as f:
            json.load(f)
        print(f"✅ {description}: Valid JSON")
        return True
    except Exception as e:
        print(f"❌ {description}: Invalid JSON - {e}")
        return False

def check_python_syntax(filepath, description):
    """Check if a Python file has valid syntax."""
    try:
        subprocess.run([sys.executable, '-m', 'py_compile', filepath], 
                      capture_output=True, check=True)
        print(f"✅ {description}: Valid Python syntax")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description}: Syntax error - {e}")
        return False

def check_api_endpoint(url, description):
    """Check if an API endpoint is responding."""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"✅ {description}: {url} - Status {response.status_code}")
            return True
        else:
            print(f"❌ {description}: {url} - Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {description}: {url} - Error: {e}")
        return False

def main():
    print("🔍 Fraud Detection System Verification")
    print("=" * 50)
    
    all_good = True
    
    # Check critical files
    print("\n📁 File Structure:")
    files_to_check = [
        ("backend/app.py", "FastAPI Application"),
        ("backend/models.py", "Data Models"),
        ("backend/metrics.py", "Metrics Module"),
        ("backend/rules.py", "Rules Engine"),
        ("backend/guardrails.py", "Guardrails Module"),
        ("backend/requirements.txt", "Dependencies"),
        ("frontend/index.html", "Frontend HTML"),
        ("frontend/assets/fraud-demo.js", "Frontend JavaScript"),
        ("start_demo.sh", "Startup Script"),
        ("README.md", "Documentation"),
    ]
    
    for filepath, description in files_to_check:
        if not check_file_exists(filepath, description):
            all_good = False
    
    # Check JSON files
    print("\n📊 Data Files:")
    json_files = [
        ("backend/data/transactions_v1.json", "Transaction Dataset"),
    ]
    
    for filepath, description in json_files:
        if not check_json_valid(filepath, description):
            all_good = False
    
    # Check Python syntax
    print("\n🐍 Python Syntax:")
    python_files = [
        ("backend/app.py", "FastAPI App"),
        ("backend/models.py", "Models"),
        ("backend/metrics.py", "Metrics"),
        ("backend/rules.py", "Rules"),
        ("backend/guardrails.py", "Guardrails"),
    ]
    
    for filepath, description in python_files:
        if not check_python_syntax(filepath, description):
            all_good = False
    
    # Check dataset content
    print("\n📈 Dataset Analysis:")
    try:
        with open("backend/data/transactions_v1.json", 'r') as f:
            data = json.load(f)
        print(f"✅ Total transactions: {len(data)}")
        
        fraud_count = sum(1 for txn in data if txn['label'] == 'FRAUD')
        fraud_rate = fraud_count / len(data) * 100
        print(f"✅ Fraud cases: {fraud_count} ({fraud_rate:.1f}%)")
        
        if len(data) >= 200:
            print("✅ Dataset size: Meets requirement (≥200 transactions)")
        else:
            print(f"⚠️  Dataset size: {len(data)} (target: ≥200)")
            all_good = False
            
        if 20 <= fraud_rate <= 35:
            print("✅ Fraud rate: Within acceptable range (20-35%)")
        else:
            print(f"⚠️  Fraud rate: {fraud_rate:.1f}% (target: ~25%)")
            
    except Exception as e:
        print(f"❌ Dataset analysis failed: {e}")
        all_good = False
    
    # Check API (if running)
    print("\n🌐 API Status:")
    api_endpoints = [
        ("http://localhost:8000/", "Health Check"),
    ]
    
    for url, description in api_endpoints:
        if not check_api_endpoint(url, description):
            print("   (Backend may not be running - start with ./start_demo.sh)")
    
    # Final status
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 SYSTEM VERIFICATION PASSED!")
        print("✅ All critical files present and valid")
        print("✅ Dataset meets requirements")
        print("✅ Python syntax is correct")
        print("")
        print("🚀 Ready to run demo:")
        print("   ./start_demo.sh")
    else:
        print("❌ SYSTEM VERIFICATION FAILED!")
        print("   Please fix the issues above before running the demo")
        sys.exit(1)

if __name__ == "__main__":
    main()

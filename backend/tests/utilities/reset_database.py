#!/usr/bin/env python3
"""
Database Reset Utility for ContractIQ
Clears all submitted contract history, assessments, and audit trail
"""

import requests
import sys

BACKEND_URL = "http://localhost:5001"

def reset_database():
    """Reset the database and clear all contract history"""
    
    print("🗑️ ContractIQ Database Reset Utility")
    print("=" * 50)
    
    # Check current database status
    print("\n📊 Checking current database status...")
    try:
        response = requests.get(f"{BACKEND_URL}/api/contracts")
        if response.status_code == 200:
            contracts = response.json()['contracts']
            total_contracts = len(contracts)
            assessed_contracts = len([c for c in contracts if c['status'] == 'assessed'])
            pending_contracts = len([c for c in contracts if c['status'] == 'uploaded'])
            
            print(f"   📄 Total contracts: {total_contracts}")
            print(f"   ✅ Assessed contracts: {assessed_contracts}")
            print(f"   ⏳ Pending contracts: {pending_contracts}")
            
            if total_contracts == 0:
                print("\n✅ Database is already empty!")
                return
                
        else:
            print(f"   ❌ Error checking status: {response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
        print("   Make sure the backend server is running on localhost:5001")
        return
    
    # Confirmation prompt
    print(f"\n⚠️ WARNING: This will permanently delete ALL contract data!")
    print(f"   - All {total_contracts} contracts will be removed")
    print(f"   - All risk assessments will be deleted")
    print(f"   - All audit trail entries will be cleared")
    print(f"   - Database counters will be reset")
    
    # Interactive confirmation
    confirm = input(f"\n❓ Are you sure you want to proceed? Type 'YES' to confirm: ")
    
    if confirm != 'YES':
        print("❌ Database reset cancelled.")
        return
    
    # Perform the reset
    print("\n🔄 Resetting database...")
    try:
        response = requests.delete(f"{BACKEND_URL}/api/database/reset?confirm=yes")
        
        if response.status_code == 200:
            result = response.json()
            deleted_data = result['deleted_data']
            
            print("✅ Database reset completed successfully!")
            print(f"   📄 Deleted {deleted_data['contracts']} contracts")
            print(f"   📊 Deleted {deleted_data['risk_assessments']} risk assessments")
            print(f"   📝 Deleted {deleted_data['audit_trail_entries']} audit entries")
            print(f"   🔄 Reset auto-increment counters")
            
        else:
            error_info = response.json()
            print(f"❌ Reset failed: {error_info.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Connection error during reset: {e}")

def show_help():
    """Show usage information"""
    print("ContractIQ Database Reset Utility")
    print("=" * 40)
    print()
    print("Usage:")
    print("  python reset_database.py        - Interactive reset")
    print("  python reset_database.py --help - Show this help")
    print()
    print("What this does:")
    print("  • Clears all uploaded contracts")
    print("  • Removes all risk assessments")
    print("  • Deletes audit trail history")
    print("  • Resets database ID counters")
    print()
    print("Requirements:")
    print("  • Backend server must be running (localhost:5001)")
    print("  • Database must be accessible")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h', 'help']:
        show_help()
    else:
        reset_database()
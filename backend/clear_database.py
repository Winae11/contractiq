#!/usr/bin/env python3
"""
ContractIQ Database Cleanup Script
Safely clears all contract data from the database and uploaded files
"""

import pymysql
import os
import shutil
from pymysql import Error

def get_db_connection():
    """Get database connection"""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='root',
            database='contractiq_2',
            port=3306,
            charset='utf8mb4'
        )
        return connection
    except Error as e:
        print(f"❌ Database connection error: {e}")
        return None

def clear_database():
    """Clear all contract-related data from database"""
    connection = get_db_connection()
    if not connection:
        print("❌ Failed to connect to database")
        return False
    
    try:
        cursor = connection.cursor()
        
        # Get count of existing data
        cursor.execute("SELECT COUNT(*) FROM contracts")
        contract_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM risk_assessments")
        assessment_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM audit_trail")
        audit_count = cursor.fetchone()[0]
        
        print(f"📊 Current database state:")
        print(f"   - Contracts: {contract_count}")
        print(f"   - Risk assessments: {assessment_count}")
        print(f"   - Audit trail entries: {audit_count}")
        
        if contract_count == 0 and assessment_count == 0 and audit_count == 0:
            print("✅ Database is already empty!")
            return True
        
        print("\n🧹 Clearing database tables...")
        
        # Clear in correct order (foreign key dependencies)
        
        # 1. Clear risk assessments (references contracts)
        cursor.execute("DELETE FROM risk_assessments")
        print(f"   ✅ Cleared {assessment_count} risk assessments")
        
        # 2. Clear audit trail (references contracts)
        cursor.execute("DELETE FROM audit_trail")
        print(f"   ✅ Cleared {audit_count} audit trail entries")
        
        # 3. Clear contracts (main table)
        cursor.execute("DELETE FROM contracts")
        print(f"   ✅ Cleared {contract_count} contracts")
        
        # Reset auto-increment counters
        cursor.execute("ALTER TABLE contracts AUTO_INCREMENT = 1")
        cursor.execute("ALTER TABLE risk_assessments AUTO_INCREMENT = 1")
        cursor.execute("ALTER TABLE audit_trail AUTO_INCREMENT = 1")
        print("   ✅ Reset ID counters")
        
        # Commit changes
        connection.commit()
        print("✅ Database cleared successfully!")
        
        return True
        
    except Error as e:
        print(f"❌ Database error: {e}")
        connection.rollback()
        return False
        
    finally:
        if connection:
            connection.close()

def clear_uploaded_files():
    """Clear all uploaded files from uploads directory"""
    uploads_dir = "/Users/lomasjha/Desktop/ContractIQ/uploads"
    
    if not os.path.exists(uploads_dir):
        print(f"📁 Uploads directory doesn't exist: {uploads_dir}")
        return True
    
    try:
        # Count files before deletion
        files = [f for f in os.listdir(uploads_dir) if os.path.isfile(os.path.join(uploads_dir, f))]
        file_count = len(files)
        
        if file_count == 0:
            print("✅ No uploaded files to clear!")
            return True
        
        print(f"\n🗑️ Clearing {file_count} uploaded files...")
        
        # Remove all files in uploads directory
        for filename in files:
            file_path = os.path.join(uploads_dir, filename)
            try:
                os.remove(file_path)
                print(f"   ✅ Removed: {filename}")
            except Exception as e:
                print(f"   ❌ Failed to remove {filename}: {e}")
        
        print("✅ Uploaded files cleared successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error clearing uploaded files: {e}")
        return False

def main():
    print("🧹 ContractIQ Database & File Cleanup")
    print("=" * 40)
    
    # Ask for confirmation
    print("\n⚠️  This will permanently delete:")
    print("   - All uploaded contracts")
    print("   - All risk assessments") 
    print("   - All audit trail data")
    print("   - All uploaded files")
    
    confirm = input("\n❓ Are you sure you want to continue? (yes/no): ").lower().strip()
    
    if confirm not in ['yes', 'y']:
        print("❌ Operation cancelled.")
        return
    
    print("\n🚀 Starting cleanup process...")
    
    # Clear database
    db_success = clear_database()
    
    # Clear uploaded files
    files_success = clear_uploaded_files()
    
    # Summary
    print("\n" + "=" * 40)
    if db_success and files_success:
        print("✅ Cleanup completed successfully!")
        print("🎉 ContractIQ is now ready for fresh uploads")
    else:
        print("⚠️ Cleanup completed with some issues")
        if not db_success:
            print("❌ Database cleanup failed")
        if not files_success:
            print("❌ File cleanup failed")

if __name__ == "__main__":
    main()
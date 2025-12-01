"""
Database Setup for ContractIQ Copilot
Creates MySQL tables and initial configuration
"""

import pymysql
from pymysql import Error
import sys

def setup_database():
    """Set up MySQL database and tables"""
    
    # Get database credentials
    print("Setting up ContractIQ database...")
    
    # Use your MySQL root password here
    mysql_password = input("Enter MySQL root password: ")
    
    try:
        # First connect without database to create it
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password=mysql_password,
            port=3306
        )
        
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS contractiq_2")
        print("Database 'contractiq_2' created or already exists")
        
        # Close initial connection
        cursor.close()
        connection.close()
        
        # Reconnect to the specific database
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password=mysql_password,
            database='contractiq_2',
            port=3306
        )
        
        print("Connected to MySQL database")
            
        cursor = connection.cursor()
        
        # Create contracts table
        contracts_table = """
            CREATE TABLE IF NOT EXISTS contracts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                filename VARCHAR(255) NOT NULL,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                content TEXT,
                status VARCHAR(50) DEFAULT 'uploaded',
                file_size INT,
                file_type VARCHAR(10)
            )
        """
        cursor.execute(contracts_table)
        print("Created 'contracts' table")
        
        # Create risk assessments table
        risk_table = """
            CREATE TABLE IF NOT EXISTS risk_assessments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                contract_id INT,
                clause_text TEXT,
                risk_score FLOAT,
                risk_category VARCHAR(100),
                risk_level VARCHAR(20),
                suggested_redline TEXT,
                assessment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (contract_id) REFERENCES contracts(id) ON DELETE CASCADE
            )
        """
        cursor.execute(risk_table)
        print("Created 'risk_assessments' table")
        
        # Create company policies table
        policies_table = """
            CREATE TABLE IF NOT EXISTS company_policies (
                id INT AUTO_INCREMENT PRIMARY KEY,
                policy_name VARCHAR(255) NOT NULL,
                policy_text TEXT,
                risk_keywords TEXT,
                risk_threshold FLOAT DEFAULT 0.5,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        """
        cursor.execute(policies_table)
        print("Created 'company_policies' table")
        
        # Create audit trail table
        audit_table = """
            CREATE TABLE IF NOT EXISTS audit_trail (
                id INT AUTO_INCREMENT PRIMARY KEY,
                contract_id INT,
                action VARCHAR(100),
                user_id VARCHAR(100) DEFAULT 'system',
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (contract_id) REFERENCES contracts(id) ON DELETE CASCADE
            )
        """
        cursor.execute(audit_table)
        print("Created 'audit_trail' table")
        
        # Insert sample company policies
        sample_policies = [
            ("Unlimited Liability Policy", 
             "Contracts must not contain unlimited liability clauses", 
             "unlimited,liability,damages,consequential", 0.8),
            ("Termination Notice Policy", 
             "All contracts must have minimum 30-day termination notice", 
             "immediate,termination,terminate", 0.6),
            ("Indemnification Policy", 
             "Indemnification clauses should be mutual", 
             "shall indemnify,will indemnify,indemnification", 0.7)
        ]
        
        insert_policy = """
            INSERT IGNORE INTO company_policies 
            (policy_name, policy_text, risk_keywords, risk_threshold) 
            VALUES (%s, %s, %s, %s)
        """
        
        cursor.executemany(insert_policy, sample_policies)
        print("Added sample company policies")
        
        # Commit all changes
        connection.commit()
        print("\nDatabase setup completed successfully!")
        print(f"Database: contractiq_2")
        print(f"Tables created: 4")
        print(f"Sample policies: {len(sample_policies)}")
        
        return True
        
    except Error as e:
        print(f"MySQL Error: {e}")
        return False
        
    except Exception as e:
        print(f"Error: {e}")
        return False
        
    finally:
        if connection:
            cursor.close()
            connection.close()
            print("MySQL connection closed")

def test_database_connection():
    """Test database connection and show tables"""
    mysql_password = input("Enter MySQL root password to test connection: ")
    
    connection = None
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password=mysql_password,
            database='contractiq_2',
            port=3306
        )
        
        cursor = connection.cursor()
        
        # Show all tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print("\nAvailable tables:")
        for table in tables:
            print(f"  - {table[0]}")
            
        # Show table structures
        for table in tables:
            table_name = table[0]
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            print(f"\n{table_name} structure:")
            for col in columns:
                print(f"  - {col[0]}: {col[1]}")
        
        return True
        
    except Error as e:
        print(f"Connection test failed: {e}")
        return False
        
    finally:
        if connection:
            cursor.close()
            connection.close()

if __name__ == "__main__":
    print("ContractIQ Database Setup")
    print("=" * 40)
    
    choice = input("\nChoose option:\n1. Setup database\n2. Test connection\n3. Both\nEnter choice (1-3): ")
    
    if choice in ['1', '3']:
        if setup_database():
            print("\nDatabase setup successful!")
        else:
            print("\nDatabase setup failed!")
            sys.exit(1)
    
    if choice in ['2', '3']:
        print("\n" + "="*40)
        if test_database_connection():
            print("\nDatabase connection test successful!")
        else:
            print("\nDatabase connection test failed!")
#!/usr/bin/env python
"""
Test database connection and optionally create schema
Run this after setting up your .env file with MySQL credentials
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_connection():
    """Test MySQL connection"""
    try:
        from sqlalchemy import create_engine, text
        
        db_url = os.getenv('DATABASE_URL')
        if not db_url:
            print("ERROR: DATABASE_URL not set in .env file")
            return False
        
        print(f"Testing connection to: {db_url.split('@')[1] if '@' in db_url else 'unknown'}")
        
        # Create engine
        engine = create_engine(db_url)
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("✓ MySQL connection successful!")
            return True
            
    except ImportError:
        print("ERROR: SQLAlchemy not installed. Run: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check MySQL is running")
        print("2. Verify DATABASE_URL in .env is correct")
        print("3. Check username and password")
        print("4. Ensure hospital_db database exists (create in HeidiSQL if missing)")
        return False

def create_schema():
    """Create database schema from init-db-mysql.sql"""
    try:
        from sqlalchemy import create_engine, text
        
        print("\nCreating database schema...")
        
        # Read SQL file
        sql_file = os.path.join(os.path.dirname(__file__), '..', 'scripts', 'init-db-mysql.sql')
        if not os.path.exists(sql_file):
            print(f"ERROR: {sql_file} not found")
            return False
        
        with open(sql_file, 'r') as f:
            sql_content = f.read()
        
        # Connect and execute
        db_url = os.getenv('DATABASE_URL')
        engine = create_engine(db_url)
        
        # Split by semicolon and execute statements
        statements = [s.strip() for s in sql_content.split(';') if s.strip()]
        
        with engine.connect() as connection:
            for statement in statements:
                if statement:
                    try:
                        connection.execute(text(statement))
                    except Exception as e:
                        # Some statements might error if tables exist, that's OK
                        if "already exists" not in str(e):
                            print(f"Warning: {e}")
            connection.commit()
        
        print("✓ Database schema created successfully!")
        return True
        
    except Exception as e:
        print(f"✗ Schema creation failed: {e}")
        return False

if __name__ == '__main__':
    print("Hospital Management System - Database Setup Tester\n")
    
    # Test connection
    if test_connection():
        # If connection works, optionally create schema
        if len(sys.argv) > 1 and sys.argv[1] == '--create':
            create_schema()
        else:
            print("\nTo create database schema, run:")
            print("  python test_db.py --create")
    else:
        sys.exit(1)

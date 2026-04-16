#!/usr/bin/env python
"""Test that all imports work correctly"""

try:
    print("Testing imports...")
    
    print("1. Importing database...")
    from database import db
    print("   ✓ database imported")
    
    print("2. Importing Flask app...")
    from app import app
    print("   ✓ app imported")
    
    print("3. Testing app context...")
    with app.app_context():
        print("   ✓ app context works")
        print("   ✓ All models imported successfully")
    
    print("\n✓ All imports successful - no circular import errors!")
    
except ImportError as e:
    print(f"\n✗ Import Error: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()

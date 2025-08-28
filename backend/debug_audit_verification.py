#!/usr/bin/env python3
"""
Debug script to verify audit trail functionality for campaigns, employees, and employee rotations
"""

import sys
import os
import uuid
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.sql_connection import select_query, insert_query
from audit.services import log_audit_trail, get_audit_trail_with_employee_details
from core.audit_decorator import audit_campaign, audit_employee, audit_employee_rotation
from core.audit_decorator import extract_result_id, extract_employee_id_from_kwargs

def get_existing_employee_id():
    """Get an existing employee ID from the database for testing"""
    try:
        result = select_query("SELECT id FROM employees LIMIT 1")
        if result:
            return result[0]['id']
        else:
            print("⚠️ No employees found in database")
            return None
    except Exception as e:
        print(f"⚠️ Error getting employee ID: {e}")
        return None

def test_database_connection():
    """Test database connection"""
    print("🔍 Testing database connection...")
    try:
        result = select_query("SELECT 1 as test")
        if result and result[0]['test'] == 1:
            print("✅ Database connection successful!")
            return True
        else:
            print("❌ Database connection failed!")
            return False
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_audit_trail_table():
    """Test audit_trail table"""
    print("\n🔍 Testing audit_trail table...")
    try:
        # Check if table exists
        result = select_query("SELECT COUNT(*) as count FROM audit_trail")
        if result:
            count = result[0]['count']
            print(f"✅ audit_trail table exists with {count} entries")
            
            # Show existing entries for context
            if count > 0:
                print("   Existing audit trail entries:")
                existing_sql = "SELECT action_type, entity_type, entity_id, created_at FROM audit_trail ORDER BY created_at DESC LIMIT 3"
                existing = select_query(existing_sql)
                for entry in existing:
                    print(f"     - {entry['action_type']} on {entry['entity_type']} ({entry['entity_id']}) at {entry['created_at']}")
            
            return True
        else:
            print("❌ audit_trail table not accessible")
            return False
    except Exception as e:
        print(f"❌ Error accessing audit_trail: {e}")
        return False

def test_campaign_audit_decorator():
    """Test campaign audit decorator"""
    print("\n🔍 Testing Campaign Audit Decorator...")
    try:
        # Get an existing employee ID
        employee_id = get_existing_employee_id()
        if not employee_id:
            print("   ❌ Cannot test without existing employee")
            return False
        
        @audit_campaign("TEST_CREATE",
                       get_entity_id=extract_result_id,
                       get_new_value=lambda result, *args, **kwargs: result,
                       get_employee_id=extract_employee_id_from_kwargs)
        def test_create_campaign(campaign_data, logged_by_employee_id=None):
            """Test function to simulate campaign creation"""
            print(f"   Executing test campaign creation with logged_by_employee_id: {logged_by_employee_id}")
            return {"campaign_id": "test-campaign-123", "name": "Test Campaign"}
        
        # Test the decorated function
        print("   Testing decorated campaign creation...")
        result = test_create_campaign({"name": "Test"}, logged_by_employee_id=employee_id)
        print(f"   Function result: {result}")
        
        # Check if audit trail was created
        verify_sql = "SELECT * FROM audit_trail WHERE action_type = 'TEST_CREATE' AND entity_type = 'campaigns'"
        audit_result = select_query(verify_sql)
        if audit_result:
            print(f"✅ Campaign audit trail created: {audit_result[0]['id']}")
            return True
        else:
            print("❌ No campaign audit trail created")
            return False
            
    except Exception as e:
        print(f"❌ Error testing campaign audit decorator: {e}")
        return False

def test_employee_audit_decorator():
    """Test employee audit decorator"""
    print("\n🔍 Testing Employee Audit Decorator...")
    try:
        # Get an existing employee ID
        employee_id = get_existing_employee_id()
        if not employee_id:
            print("   ❌ Cannot test without existing employee")
            return False
        
        @audit_employee("TEST_CREATE",
                       get_entity_id=extract_result_id,
                       get_new_value=lambda result, *args, **kwargs: result,
                       get_employee_id=extract_employee_id_from_kwargs)
        def test_create_employee(employee_data, logged_by_employee_id=None):
            """Test function to simulate employee creation"""
            print(f"   Executing test employee creation with logged_by_employee_id: {logged_by_employee_id}")
            return {"id": "test-employee-456", "name": "Test Employee"}
        
        # Test the decorated function
        print("   Testing decorated employee creation...")
        result = test_create_employee({"name": "Test"}, logged_by_employee_id=employee_id)
        print(f"   Function result: {result}")
        
        # Check if audit trail was created
        verify_sql = "SELECT * FROM audit_trail WHERE action_type = 'TEST_CREATE' AND entity_type = 'employees'"
        audit_result = select_query(verify_sql)
        if audit_result:
            print(f"✅ Employee audit trail created: {audit_result[0]['id']}")
            return True
        else:
            print("❌ No employee audit trail created")
            return False
            
    except Exception as e:
        print(f"❌ Error testing employee audit decorator: {e}")
        return False

def test_employee_rotation_audit_decorator():
    """Test employee rotation audit decorator"""
    print("\n🔍 Testing Employee Rotation Audit Decorator...")
    try:
        # Get an existing employee ID
        employee_id = get_existing_employee_id()
        if not employee_id:
            print("   ❌ Cannot test without existing employee")
            return False
        
        @audit_employee_rotation("TEST_CREATE",
                                get_entity_id=extract_result_id,
                                get_new_value=lambda result, *args, **kwargs: result,
                                get_employee_id=extract_employee_id_from_kwargs)
        def test_create_employee_rotation(mapping_data, logged_by_employee_id=None):
            """Test function to simulate employee rotation creation"""
            print(f"   Executing test employee rotation creation with logged_by_employee_id: {logged_by_employee_id}")
            return {"id": "test-mapping-789", "employee_id": "test-employee", "rotation_id": "test-rotation"}
        
        # Test the decorated function
        print("   Testing decorated employee rotation creation...")
        result = test_create_employee_rotation({"employee_id": "test"}, logged_by_employee_id=employee_id)
        print(f"   Function result: {result}")
        
        # Check if audit trail was created
        verify_sql = "SELECT * FROM audit_trail WHERE action_type = 'TEST_CREATE' AND entity_type = 'employee_rotations'"
        audit_result = select_query(verify_sql)
        if audit_result:
            print(f"✅ Employee rotation audit trail created: {audit_result[0]['id']}")
            return True
        else:
            print("❌ No employee rotation audit trail created")
            return False
            
    except Exception as e:
        print(f"❌ Error testing employee rotation audit decorator: {e}")
        return False

def test_manual_audit_logging():
    """Test manual audit trail logging"""
    print("\n🔍 Testing Manual Audit Trail Logging...")
    try:
        # Get an existing employee ID
        employee_id = get_existing_employee_id()
        if not employee_id:
            print("   ❌ Cannot test without existing employee")
            return False
        
        # Test logging entries for each module
        modules = [
            ("campaigns", str(uuid.uuid4())),
            ("employees", str(uuid.uuid4())),
            ("employee_rotations", str(uuid.uuid4()))
        ]
        
        for entity_type, entity_id in modules:
            print(f"   Testing {entity_type}...")
            success = log_audit_trail(
                employee_id=employee_id,  # Use existing employee ID
                action_type="TEST_MANUAL",
                entity_type=entity_type,
                entity_id=entity_id,
                old_value={"test": "old"},
                new_value={"test": "new"}
            )
            
            if success:
                print(f"     ✅ Manual logging successful for {entity_type}")
            else:
                print(f"     ❌ Manual logging failed for {entity_type}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing manual audit logging: {e}")
        return False

def verify_audit_trail_entries():
    """Verify all audit trail entries were created"""
    print("\n🔍 Verifying Audit Trail Entries...")
    try:
        # Get all test entries
        verify_sql = """
            SELECT action_type, entity_type, entity_id, created_at 
            FROM audit_trail 
            WHERE action_type LIKE 'TEST%'
            ORDER BY created_at DESC
        """
        results = select_query(verify_sql)
        
        if results:
            print(f"✅ Found {len(results)} test audit trail entries:")
            for entry in results:
                print(f"   - {entry['action_type']} on {entry['entity_type']} ({entry['entity_id']}) at {entry['created_at']}")
            return True
        else:
            print("❌ No test audit trail entries found")
            return False
            
    except Exception as e:
        print(f"❌ Error verifying audit trail entries: {e}")
        return False

def cleanup_test_data():
    """Clean up test data"""
    print("\n🧹 Cleaning up test data...")
    try:
        cleanup_sql = "DELETE FROM audit_trail WHERE action_type LIKE 'TEST%'"
        result = select_query(cleanup_sql)
        print("✅ Test data cleaned up")
        return True
    except Exception as e:
        print(f"❌ Error cleaning up test data: {e}")
        return False

def main():
    """Main verification function"""
    print("🚀 Starting Audit Trail Verification for Campaigns, Employees, and Employee Rotations")
    print("=" * 80)
    
    # Test database connection
    if not test_database_connection():
        print("\n❌ Cannot proceed without database connection")
        return False
    
    # Test audit trail table
    if not test_audit_trail_table():
        print("\n❌ Cannot proceed without audit_trail table")
        return False
    
    # Test campaign audit decorator
    if not test_campaign_audit_decorator():
        print("\n❌ Campaign audit decorator failed")
        return False
    
    # Test employee audit decorator
    if not test_employee_audit_decorator():
        print("\n❌ Employee audit decorator failed")
        return False
    
    # Test employee rotation audit decorator
    if not test_employee_rotation_audit_decorator():
        print("\n❌ Employee rotation audit decorator failed")
        return False
    
    # Test manual audit logging
    if not test_manual_audit_logging():
        print("\n❌ Manual audit logging failed")
        return False
    
    # Verify all entries were created
    if not verify_audit_trail_entries():
        print("\n❌ Audit trail verification failed")
        return False
    
    # Clean up
    cleanup_test_data()
    
    print("\n🎉 All audit trail tests passed!")
    print("✅ Campaigns module: Audit trails working")
    print("✅ Employees module: Audit trails working")
    print("✅ Employee Rotations module: Audit trails working")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Audit trail verification failed!")
        sys.exit(1)
    else:
        print("\n✅ Audit trail verification completed successfully!")
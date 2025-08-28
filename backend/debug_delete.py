#!/usr/bin/env python3
"""
Debug script to test rotation deletion
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.sql_connection import select_query, delete_query
from rotations.services import delete_rotation

def debug_rotation_deletion(rotation_id: str):
    """Debug the rotation deletion process"""
    print(f"🔍 Debugging deletion of rotation: {rotation_id}")
    print("=" * 60)
    
    # 1. Check if rotation exists
    print("1. Checking if rotation exists...")
    sql_check_rotation = "SELECT rotation_id, name FROM rotations WHERE rotation_id = %s"
    rotation_result = select_query(sql_check_rotation, (rotation_id,))
    if not rotation_result:
        print("❌ Rotation not found!")
        return False
    print(f"✅ Rotation found: {rotation_result[0]['name']}")
    
    # 2. Check employee rotation assignments
    print("\n2. Checking employee rotation assignments...")
    sql_check_assignments = "SELECT COUNT(*) as count FROM employee_rotations WHERE rotation_id = %s"
    assignments_result = select_query(sql_check_assignments, (rotation_id,))
    assignment_count = assignments_result[0]['count'] if assignments_result else 0
    print(f"📊 Found {assignment_count} employee rotation assignments")
    
    if assignment_count > 0:
        print("   - Sample assignments:")
        sql_sample_assignments = "SELECT employee_rotation_id, employee_id FROM employee_rotations WHERE rotation_id = %s LIMIT 3"
        sample_assignments = select_query(sql_sample_assignments, (rotation_id,))
        for assignment in sample_assignments:
            print(f"     * {assignment['employee_rotation_id']} -> Employee {assignment['employee_id']}")
    
    # 3. Check rotation weeks
    print("\n3. Checking rotation weeks...")
    sql_check_weeks = "SELECT COUNT(*) as count FROM rotation_weeks WHERE rotation_id = %s"
    weeks_result = select_query(sql_check_weeks, (rotation_id,))
    weeks_count = weeks_result[0]['count'] if weeks_result else 0
    print(f"📊 Found {weeks_count} rotation weeks")
    
    if weeks_count > 0:
        print("   - Sample weeks:")
        sql_sample_weeks = "SELECT rotation_week_id, week_number FROM rotation_weeks WHERE rotation_id = %s LIMIT 3"
        sample_weeks = select_query(sql_sample_weeks, (rotation_id,))
        for week in sample_weeks:
            print(f"     * Week {week['week_number']}: {week['rotation_week_id']}")
    
    # 4. Check rotation days
    print("\n4. Checking rotation days...")
    sql_check_days = """
        SELECT COUNT(*) as count 
        FROM rotation_days rd 
        JOIN rotation_weeks rw ON rd.rotation_week_id = rw.rotation_week_id 
        WHERE rw.rotation_id = %s
    """
    days_result = select_query(sql_check_days, (rotation_id,))
    days_count = days_result[0]['count'] if days_result else 0
    print(f"📊 Found {days_count} rotation days")
    
    # 5. Check foreign key constraints
    print("\n5. Checking foreign key constraints...")
    sql_check_constraints = """
        SELECT 
            tc.constraint_name,
            tc.table_name,
            kcu.column_name,
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name,
            rc.delete_rule
        FROM information_schema.table_constraints AS tc 
        JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
        JOIN information_schema.referential_constraints AS rc
            ON tc.constraint_name = rc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY' 
        AND (tc.table_name IN ('rotation_weeks', 'rotation_days', 'employee_rotations')
             OR ccu.table_name = 'rotations')
    """
    constraints_result = select_query(sql_check_constraints)
    print(f"📊 Found {len(constraints_result)} foreign key constraints")
    
    for constraint in constraints_result:
        print(f"   - {constraint['table_name']}.{constraint['column_name']} -> "
              f"{constraint['foreign_table_name']}.{constraint['foreign_column_name']} "
              f"(DELETE: {constraint['delete_rule']})")
    
    # 6. Try manual deletion step by step
    print("\n6. Testing manual deletion step by step...")
    
    # Delete employee assignments first
    if assignment_count > 0:
        print("   - Deleting employee rotation assignments...")
        sql_delete_assignments = "DELETE FROM employee_rotations WHERE rotation_id = %s"
        try:
            delete_result = delete_query(sql_delete_assignments, (rotation_id,))
            print(f"     ✅ Employee assignments deleted: {delete_result}")
        except Exception as e:
            print(f"     ❌ Failed to delete employee assignments: {e}")
            return False
    
    # Delete days first
    if days_count > 0:
        print("   - Deleting rotation days...")
        sql_delete_days = """
            DELETE FROM rotation_days 
            WHERE rotation_week_id IN (
                SELECT rotation_week_id FROM rotation_weeks WHERE rotation_id = %s
            )
        """
        try:
            delete_result = delete_query(sql_delete_days, (rotation_id,))
            print(f"     ✅ Rotation days deleted: {delete_result}")
        except Exception as e:
            print(f"     ❌ Failed to delete rotation days: {e}")
            return False
    
    # Delete weeks
    if weeks_count > 0:
        print("   - Deleting rotation weeks...")
        sql_delete_weeks = "DELETE FROM rotation_weeks WHERE rotation_id = %s"
        try:
            delete_result = delete_query(sql_delete_weeks, (rotation_id,))
            print(f"     ✅ Rotation weeks deleted: {delete_result}")
        except Exception as e:
            print(f"     ❌ Failed to delete rotation weeks: {e}")
            return False
    
    # Finally delete the rotation
    print("   - Deleting rotation...")
    try:
        delete_result = delete_query("DELETE FROM rotations WHERE rotation_id = %s", (rotation_id,))
        print(f"     ✅ Rotation deleted: {delete_result}")
        return True
    except Exception as e:
        print(f"     ❌ Failed to delete rotation: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python debug_delete.py <rotation_id>")
        sys.exit(1)
    
    rotation_id = sys.argv[1]
    success = debug_rotation_deletion(rotation_id)
    
    if success:
        print("\n🎉 Rotation deletion completed successfully!")
    else:
        print("\n💥 Rotation deletion failed!")
        sys.exit(1)

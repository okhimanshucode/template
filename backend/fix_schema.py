#!/usr/bin/env python3
"""
Script to check and fix database schema for rotation management
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.sql_connection import select_query, connect_to_postgres

def execute_query(query, values=None):
    """Execute a query without returning results"""
    conn = connect_to_postgres()
    if not conn:
        print("❌ Connection failed.")
        return False
    
    try:
        cursor = conn.cursor()
        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)
        conn.commit()
        return True
    except Exception as e:
        print(f"❌ Query execution failed: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def check_and_fix_schema():
    """Check and fix the database schema"""
    print("🔍 Checking and fixing database schema...")
    print("=" * 60)
    
    # 1. Check if tables exist
    print("1. Checking if tables exist...")
    tables_to_check = ['rotations', 'rotation_weeks', 'rotation_days', 'employee_rotations']
    
    for table in tables_to_check:
        sql_check = "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = %s)"
        result = select_query(sql_check, (table,))
        if result and result[0]['exists']:
            print(f"   ✅ Table '{table}' exists")
        else:
            print(f"   ❌ Table '{table}' does not exist")
            return False
    
    # 2. Check current foreign key constraints
    print("\n2. Checking current foreign key constraints...")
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
        ORDER BY tc.table_name, kcu.column_name
    """
    
    constraints_result = select_query(sql_check_constraints)
    print(f"   📊 Found {len(constraints_result)} foreign key constraints")
    
    for constraint in constraints_result:
        print(f"   - {constraint['table_name']}.{constraint['column_name']} -> "
              f"{constraint['foreign_table_name']}.{constraint['foreign_column_name']} "
              f"(DELETE: {constraint['delete_rule']})")
    
    # 3. Check if we need to add CASCADE constraints
    print("\n3. Checking if CASCADE constraints are needed...")
    
    # Define expected constraints
    expected_constraints = [
        {
            'table': 'rotation_weeks',
            'column': 'rotation_id',
            'foreign_table': 'rotations',
            'foreign_column': 'rotation_id',
            'delete_rule': 'CASCADE'
        },
        {
            'table': 'rotation_days',
            'column': 'rotation_week_id',
            'foreign_table': 'rotation_weeks',
            'foreign_column': 'rotation_week_id',
            'delete_rule': 'CASCADE'
        },
        {
            'table': 'employee_rotations',
            'column': 'rotation_id',
            'foreign_table': 'rotations',
            'foreign_column': 'rotation_id',
            'delete_rule': 'CASCADE'
        }
    ]
    
    constraints_to_add = []
    for expected in expected_constraints:
        found = False
        for constraint in constraints_result:
            if (constraint['table_name'] == expected['table'] and 
                constraint['column_name'] == expected['column'] and
                constraint['foreign_table_name'] == expected['foreign_table'] and
                constraint['foreign_column_name'] == expected['foreign_column']):
                found = True
                if constraint['delete_rule'] != expected['delete_rule']:
                    print(f"   ⚠️  Constraint exists but has wrong delete rule: "
                          f"{constraint['delete_rule']} instead of {expected['delete_rule']}")
                    constraints_to_add.append(expected)
                break
        
        if not found:
            print(f"   ❌ Missing constraint: {expected['table']}.{expected['column']} -> "
                  f"{expected['foreign_table']}.{expected['foreign_column']}")
            constraints_to_add.append(expected)
    
    if not constraints_to_add:
        print("   ✅ All constraints are properly configured with CASCADE")
        return True
    
    # 4. Add missing constraints
    print(f"\n4. Adding {len(constraints_to_add)} missing constraints...")
    
    for constraint in constraints_to_add:
        print(f"   - Adding constraint for {constraint['table']}.{constraint['column']}...")
        
        # First, drop existing constraint if it exists
        drop_sql = f"""
            ALTER TABLE {constraint['table']} 
            DROP CONSTRAINT IF EXISTS {constraint['table']}_{constraint['column']}_fkey
        """
        try:
            execute_query(drop_sql)
            print(f"     ✅ Dropped existing constraint")
        except Exception as e:
            print(f"     ⚠️  Could not drop existing constraint: {e}")
        
        # Add new constraint with CASCADE
        add_sql = f"""
            ALTER TABLE {constraint['table']} 
            ADD CONSTRAINT {constraint['table']}_{constraint['column']}_fkey 
            FOREIGN KEY ({constraint['column']}) 
            REFERENCES {constraint['foreign_table']}({constraint['foreign_column']}) 
            ON DELETE CASCADE
        """
        try:
            execute_query(add_sql)
            print(f"     ✅ Added CASCADE constraint")
        except Exception as e:
            print(f"     ❌ Failed to add constraint: {e}")
            return False
    
    print("\n🎉 Schema check and fix completed!")
    return True

if __name__ == "__main__":
    success = check_and_fix_schema()
    
    if success:
        print("\n🎉 Database schema is now properly configured!")
        print("   You should be able to delete rotations without foreign key constraint errors.")
    else:
        print("\n💥 Failed to fix database schema!")
        sys.exit(1)

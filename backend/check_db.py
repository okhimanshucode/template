#!/usr/bin/env python3
"""
Simple script to check database connection and table structure
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.sql_connection import select_query, connect_to_postgres

def check_database():
    """Check database connection and basic structure"""
    print("🔍 Checking database connection and structure...")
    print("=" * 60)
    
    # 1. Test connection
    print("1. Testing database connection...")
    conn = connect_to_postgres()
    if not conn:
        print("❌ Failed to connect to database!")
        return False
    
    print("✅ Database connection successful!")
    conn.close()
    
    # 2. Check if tables exist
    print("\n2. Checking if required tables exist...")
    tables_to_check = ['rotations', 'rotation_weeks', 'rotation_days', 'employee_rotations']
    
    for table in tables_to_check:
        sql_check = "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = %s)"
        result = select_query(sql_check, (table,))
        if result and result[0]['exists']:
            print(f"   ✅ Table '{table}' exists")
        else:
            print(f"   ❌ Table '{table}' does not exist")
    
    # 3. Check table structure
    print("\n3. Checking table structure...")
    for table in tables_to_check:
        print(f"\n   📋 Table: {table}")
        sql_columns = """
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = %s 
            ORDER BY ordinal_position
        """
        columns = select_query(sql_columns, (table,))
        
        if columns:
            for col in columns:
                nullable = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
                default = f" DEFAULT {col['column_default']}" if col['column_default'] else ""
                print(f"     - {col['column_name']}: {col['data_type']} {nullable}{default}")
        else:
            print(f"     ❌ No columns found")
    
    # 4. Check sample data
    print("\n4. Checking sample data...")
    for table in tables_to_check:
        sql_count = f"SELECT COUNT(*) as count FROM {table}"
        try:
            result = select_query(sql_count)
            if result:
                count = result[0]['count']
                print(f"   📊 Table '{table}': {count} rows")
                
                if count > 0:
                    # Show sample row
                    sql_sample = f"SELECT * FROM {table} LIMIT 1"
                    sample = select_query(sql_sample)
                    if sample:
                        print(f"     Sample row keys: {list(sample[0].keys())}")
            else:
                print(f"   📊 Table '{table}': 0 rows")
        except Exception as e:
            print(f"   ❌ Error checking table '{table}': {e}")
    
    print("\n🎉 Database check completed!")
    return True

if __name__ == "__main__":
    success = check_database()
    
    if not success:
        sys.exit(1)

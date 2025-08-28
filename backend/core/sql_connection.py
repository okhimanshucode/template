import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import threading
import os
import dotenv
dotenv.load_dotenv()

# PostgreSQL connection details
host = os.getenv('DB_HOST')
database = os.getenv('DB_DATABASE')
username = os.getenv('DB_USERNAME')
password = os.getenv('DB_PASSWORD')
port = int(os.getenv('DB_PORT'))

# Create a connection pool instead of individual connections
class ConnectionPool:
    def __init__(self, max_connections=10):
        self.max_connections = max_connections
        self.pool = []
        self.lock = threading.Lock()
    
    @contextmanager
    def get_connection(self):
        with self.lock:
            if self.pool:
                conn = self.pool.pop()
            else:
                conn = psycopg2.connect(
                    host=host,
                    user=username, 
                    password=password,
                    database=database,
                    port=port,
                    cursor_factory=RealDictCursor
                )
        try:
            yield conn
        finally:
            with self.lock:
                if len(self.pool) < self.max_connections:
                    self.pool.append(conn)
                else:
                    conn.close()

# Global pool instance
pool = ConnectionPool()

def connect_to_postgres():
    try:
        conn = psycopg2.connect(
            host=host,
            user=username,
            password=password,
            database=database,
            port=port,
            cursor_factory=RealDictCursor
        )
        return conn
    except psycopg2.InterfaceError as e:
        print("❌ Interface Error:", e)
    except psycopg2.DatabaseError as e:
        print("❌ Database Error:", e)
    except Exception as e:
        print("❌ General Error:", e)
    return None


def select_query(query, values=None):
    conn = connect_to_postgres()
    if not conn:
        print("❌ Connection failed. Cannot execute query.")
        return []
    try:
        cursor = conn.cursor()
        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)
        results = cursor.fetchall()
        return results
    except Exception as e:
        print("❌ Query execution failed:", e)
        return []
    finally:
        conn.close()


def insert_query(query, values):
    conn = connect_to_postgres()
    if not conn:
        print("❌ Connection failed. Cannot execute INSERT.")
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(query, values)
        
        # Check if the query has RETURNING clause
        if 'RETURNING' in query.upper():
            results = cursor.fetchall()
            conn.commit()
            return results
        else:
            conn.commit()
            return True
    except Exception as e:
        print("❌ Insert failed:", e)
        return False
    finally:
        conn.close()


def bulk_insert_query(query, values_list):
    conn = connect_to_postgres()
    if not conn:
        print("❌ Connection failed. Cannot execute bulk INSERT.")
        return False, 0

    try:
        cursor = conn.cursor()
        
        # Use execute_values for efficient bulk insertion
        from psycopg2.extras import execute_values
        execute_values(cursor, query, values_list, page_size=100)
        
        inserted_rows = cursor.rowcount
        conn.commit()
        
        return True, inserted_rows
    except Exception as e:
        print("❌ Bulk insert failed:", e)
        conn.rollback()  # Rollback on error
        return False, 0
    finally:
        conn.close()


def update_query(query, values):
    conn = connect_to_postgres()
    if not conn:
        print("❌ Connection failed. Cannot execute UPDATE.")
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(query, values)
        conn.commit()
        return True
    except Exception as e:
        print("❌ Update failed:", e)
        return False
    finally:
        conn.close()


def delete_query(query, values):
    conn = connect_to_postgres()
    if not conn:
        print("❌ Connection failed. Cannot execute DELETE.")
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(query, values)
        conn.commit()
        return True
    except Exception as e:
        print("❌ Delete failed:", e)
        return False
    finally:
        conn.close()



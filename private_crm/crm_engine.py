# private_crm/crm_engine.py
import sqlite3
import os
from datetime import datetime

# Helper function to get database connection
def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), "crm.db")
    if not os.path.exists(db_path):
        import db_setup
        db_setup.init_db()
    conn = sqlite3.connect(db_path)
    # This row factory returns dictionary-like rows so we can access columns by name!
    conn.row_factory = sqlite3.Row
    return conn

# --- OPERATION 1: Add a Job Application ---
def add_job(company, role, status="Applied", applied_date=None, salary="N/A", referral_status="None", notes=""):
    """
    Inserts a new job application into the 'jobs' table.
    """
    if not applied_date:
        applied_date = datetime.today().strftime('%Y-%m-%d')
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO jobs (company, role, status, applied_date, salary, referral_status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (company, role, status, applied_date, salary, referral_status, notes))
        conn.commit()
        print(f"✅ Successfully logged job application: {role} at {company}!")
        return cursor.lastrowid
    except Exception as e:
        print(f"❌ Error adding job: {e}")
        return None
    finally:
        conn.close()

# --- OPERATION 2: Add a Leetcode Problem ---
def add_leetcode(problem_name, topic, difficulty, date_solved=None, needs_revision=0):
    """
    Logs a solved Leetcode problem. Prevents duplicates by handling unique constraints.
    """
    if not date_solved:
        date_solved = datetime.today().strftime('%Y-%m-%d')
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO leetcode (problem_name, topic, difficulty, date_solved, needs_revision)
            VALUES (?, ?, ?, ?, ?)
        """, (problem_name, topic, difficulty, date_solved, needs_revision))
        conn.commit()
        print(f"✅ Successfully logged Leetcode problem: {problem_name} ({difficulty})!")
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        print(f"⚠️ Problem '{problem_name}' is already logged in the database!")
        return None
    except Exception as e:
        print(f"❌ Error adding Leetcode problem: {e}")
        return None
    finally:
        conn.close()

# --- OPERATION 3: Add an Outreach / Network Record ---
def add_outreach(contact_name, company, linkedin_url="", date_contacted=None, status="Sent", notes=""):
    """
    Tracks a LinkedIn alumni or recruiter outreach.
    """
    if not date_contacted:
        date_contacted = datetime.today().strftime('%Y-%m-%d')
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO outreach (contact_name, company, linkedin_url, date_contacted, status, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (contact_name, company, linkedin_url, date_contacted, status, notes))
        conn.commit()
        print(f"✅ Successfully tracked outreach to {contact_name} at {company}!")
        return cursor.lastrowid
    except Exception as e:
        print(f"❌ Error adding outreach record: {e}")
        return None
    finally:
        conn.close()

# --- OPERATION 4: Update Record Statuses ---
def update_status(table, record_id, new_status):
    """
    Updates the status column of any record in jobs or outreach.
    """
    if table not in ["jobs", "outreach"]:
        print("❌ Invalid table for status update!")
        return False
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE {table} SET status = ? WHERE id = ?", (new_status, record_id))
        conn.commit()
        print(f"✅ Updated status of {table} ID {record_id} to '{new_status}'!")
        return True
    except Exception as e:
        print(f"❌ Error updating status: {e}")
        return False
    finally:
        conn.close()

# --- OPERATION 5: Read and Query Data ---
def fetch_all(table):
    """
    Retrieves all records from a specified table.
    """
    if table not in ["jobs", "leetcode", "outreach"]:
        print("❌ Invalid table name!")
        return []
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT * FROM {table} ORDER BY id DESC")
        rows = cursor.fetchall()
        # Convert sqlite3.Row objects to standard Python dictionaries
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"❌ Error fetching {table}: {e}")
        return []
    finally:
        conn.close()

# --- OPERATION 6: Update Record (Generic) ---
def update_record(table, record_id, fields):
    """
    Updates arbitrary fields for a record in a specified table.
    'fields' is a dictionary of col_name: value.
    """
    if table not in ["jobs", "leetcode", "outreach"]:
        print("❌ Invalid table for record update!")
        return False
    if not fields:
        return True
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Build query dynamically to prevent SQL injection while allowing flexible fields
        columns_to_set = ", ".join([f"{col} = ?" for col in fields.keys()])
        values = list(fields.values())
        values.append(record_id)
        
        query = f"UPDATE {table} SET {columns_to_set} WHERE id = ?"
        cursor.execute(query, values)
        conn.commit()
        print(f"✅ Successfully updated {table} ID {record_id}!")
        return True
    except Exception as e:
        print(f"❌ Error updating {table}: {e}")
        return False
    finally:
        conn.close()

# --- OPERATION 7: Delete Record (Generic) ---
def delete_record(table, record_id):
    """
    Deletes a record by ID from the specified table.
    """
    if table not in ["jobs", "leetcode", "outreach"]:
        print("❌ Invalid table name for delete operation!")
        return False
        
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
        conn.commit()
        print(f"✅ Successfully deleted record {record_id} from {table}!")
        return True
    except Exception as e:
        print(f"❌ Error deleting from {table}: {e}")
        return False
    finally:
        conn.close()


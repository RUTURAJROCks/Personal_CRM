# private_crm/db_setup.py
import sqlite3
import os

def init_db():
    db_path = os.path.join(os.path.dirname(__file__), "crm.db")
    seed_path = os.path.join(os.path.dirname(__file__), "crm_seed.db")
    
    # 1. Check if seed database exists
    if os.path.exists(seed_path):
        import shutil
        print(f"Bootstrapping database from seed file: {seed_path} -> {db_path}")
        shutil.copyfile(seed_path, db_path)
        print("Database 'crm.db' successfully bootstrapped from seed.")
        return

    # 2. Otherwise, connect to local database (creates crm.db file)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Initializing database schemas...")

    # 3. Create 'jobs' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT DEFAULT 'Applied',
        applied_date TEXT NOT NULL,
        salary TEXT DEFAULT 'N/A',
        referral_status TEXT DEFAULT 'None',
        notes TEXT
    )
    """)

    # 4. Create 'leetcode' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leetcode (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        problem_name TEXT NOT NULL UNIQUE,
        topic TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        date_solved TEXT NOT NULL,
        needs_revision INTEGER DEFAULT 0
    )
    """)

    # 5. Create 'outreach' table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS outreach (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contact_name TEXT NOT NULL,
        company TEXT NOT NULL,
        linkedin_url TEXT,
        date_contacted TEXT NOT NULL,
        status TEXT DEFAULT 'Sent',
        notes TEXT
    )
    """)

    # 6. Save and Close
    conn.commit()
    conn.close()
    print("Database 'crm.db' successfully initialized with all tables.")

if __name__ == "__main__":
    init_db()

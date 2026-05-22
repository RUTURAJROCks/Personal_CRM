# private_crm/sheets_sync.py
import os
import sqlite3
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# Define scopes for Google Drive and Google Sheets APIs
SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

def get_gspread_client():
    """
    Authenticates using credentials.json and returns a gspread client.
    """
    creds_path = os.path.join(os.path.dirname(__file__), "credentials.json")
    
    if not os.path.exists(creds_path):
        print(f"\nError: '{creds_path}' not found!")
        print("Please follow Step 1 in the guide to generate your Google Cloud credentials.json file and place it in the private_crm folder.\n")
        return None
        
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, SCOPES)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        print(f"Authentication Failed: {e}")
        return None

def sync_local_to_sheets(sheet_name="Private_CRM", tables=None):
    """
    Pushes specified data from local SQLite database (crm.db) to Google Sheets.
    Acts as a secure cloud backup.
    """
    if tables is None:
        tables = ["jobs", "leetcode", "outreach"]

    client = get_gspread_client()
    if not client:
        return
        
    try:
        # Open the spreadsheet
        spreadsheet = client.open(sheet_name)
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"Google Sheet '{sheet_name}' not found!")
        print("Please ensure you created a Google Sheet named 'Private_CRM' and shared it with your service account email address.")
        return

    # Connect to local SQLite DB
    db_path = os.path.join(os.path.dirname(__file__), "crm.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    
    for table in tables:
        try:
            worksheet = spreadsheet.worksheet(table.capitalize())
        except gspread.exceptions.WorksheetNotFound:
            # If worksheet doesn't exist, create it
            print(f"Worksheet '{table.capitalize()}' not found. Creating it...")
            worksheet = spreadsheet.add_worksheet(title=table.capitalize(), rows="100", cols="20")
            
        # Fetch all records from SQLite table
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        
        # Fetch column names
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [col[1] for col in cursor.fetchall()]
        
        # Prepare data (Header + Rows)
        data_to_sync = [columns]
        for row in rows:
            data_to_sync.append([str(val) if val is not None else "" for val in row])
            
        # Clear existing sheet content and update with new data
        worksheet.clear()
        worksheet.update(values=data_to_sync, range_name="A1")
        print(f"Successfully backed up local table '{table}' to Google Sheets!")

    conn.close()
    print("Database sync to Google Sheets completed successfully!")

if __name__ == "__main__":
    # Test authentication and sync
    sync_local_to_sheets()

# SDE Career CRM & Progress Tracker

A premium, private, local-first Career CRM and DSA Tracker designed specifically for software engineers. This tool operates with zero cloud telemetry, combining a lightning-fast offline SQLite3 engine with a beautiful, high-contrast, editorial dashboard and optional real-time Google Sheets backup.

---

## Visual Showcase

### Dashboard Overview
![Dashboard Overview](private_crm/images_crm/dashboard_overview.png)

### Job Application Pipeline
![Job Pipeline](private_crm/images_crm/job_pipeline.png)

### Leetcode Log & DSA Analytics
![Leetcode Log](private_crm/images_crm/leetcode_log.png)

### Outreach & Networking CRM
![Outreach CRM](private_crm/images_crm/outreach_crm.png)

---

## Key Features

1. **Elegant Editorial Aesthetics:** Fully customized Streamlit dashboard built on a high-legibility geometric UI font (**Inter**), classic serif headers (**Instrument Serif**), and technical monospace tables (**JetBrains Mono**).
2. **Comprehensive Job Application Pipeline:** Log, update, and manage job leads, referral applications, salary offers, interview statuses, and recruiter notes.
3. **Smart Leetcode & DSA Log:** Tracks problem solutions, difficulties, and revision flags. Features an advanced 15-category automatic topic classifier and a real-time topic distribution visual graph.
4. **Outreach & Networking CRM:** Structure recruiter and alumni outreach, track referral pipelines, and manage networking contacts with LinkedIn logs.
5. **Zero-Config Database Seeding:** The repository is configured to be shared publicly without exposing personal data. Upon cloning, the application automatically bootstraps itself from a template seed database (`crm_seed.db`) populated with 376 solved Leetcode problems and mock leads, allowing immediate showcase rendering.
6. **Secure Local-First Architecture:** All live data is saved strictly on your local machine. Credentials and active databases are completely excluded from Git and will never be pushed.

---

## Tech Stack

* **Frontend:** Streamlit 1.57.0 (Custom CSS injection)
* **Database:** SQLite3 (Offline CRUD operations)
* **API Integration:** Google Sheets API, Google Drive API (via `gspread` & `oauth2client` for secure background backup synchronization)

---

## Installation & Getting Started

### 1. Clone and Install Dependencies
Ensure you have Python 3 installed. Navigate to the project directory and install the requirements:
```bash
pip install -r private_crm/requirements.txt
```

### 2. Launch the CRM Dashboard
Start the local dashboard using Streamlit:
```bash
streamlit run private_crm/app.py
```

* **macOS Convenience:** You can also launch the dashboard simply by double-clicking the custom launcher script `Start_CRM.command` located in the root directory.

---

## (Optional) Setting up Google Sheets Cloud Backups

If you want to configure real-time cloud sync to back up your local SQLite database to Google Sheets, follow these simple steps:

### Step 1: Create a Google Cloud Project & Credentials
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project and enable the **Google Sheets API** and the **Google Drive API**.
3. Create a **Service Account** for your project.
4. Generate a new **JSON Key** for the Service Account, rename it to `credentials.json`, and place it in the `private_crm/` folder of this project.
   * *Note: `credentials.json` is automatically ignored in Git to safeguard your keys.*

### Step 2: Share Your Google Sheet
1. Create a fresh Google Sheet in your Google Drive and name it exactly: `Private_CRM`.
2. Open the Sheet and click **Share**.
3. Paste your Service Account's email address (found inside the `credentials.json` file) and grant it **Editor** permissions.

On the next dashboard launch, a manual "Sync with Google Sheets" button will be active in the sidebar, and any additions or modifications will automatically back up to your Google Sheet in the background!

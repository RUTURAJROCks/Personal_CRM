# 💼 Personal CRM & Progress Tracker (private_crm)
A localized, highly efficient progress and career pipeline tracker designed to manage your 30-day job hunt, Leetcode practice, learning milestones, and networking outreach.

---

## 🎯 Features to Build
1.  **Job Application Pipeline**: Track Company, Role, Status (Applied, Interviewing, Offered, Rejected), Salary, and Interview Dates.
2.  **Leetcode & DSA Log**: Track problems solved, topics (DP, Graphs, Trees), difficulty, and revision flags.
3.  **Networking & Outreach CRM**: Track LinkedIn alumni contacted, date of message, referral status, and follow-up reminders.
4.  **Daily Learning & Milestones**: Log daily progress on Python, ML, and RAG roadmaps.

---

## 🛠️ Technology Stack
*   **Language**: Python 3
*   **Database**: SQLite3 (Standard local SQL database, zero-config, single-file `.db`)
*   **Core Libraries**: `sqlite3` (built-in), `datetime` (built-in)
*   **Optional Frontend**: Streamlit (for a beautiful web dashboard built in 100% Python)

---

## 📈 Development Checklist
- [ ] **Step 1**: Initialize the SQLite Database & Schemas (`db_setup.py`)
- [ ] **Step 2**: Create the Core Database Engine (`crm_engine.py`)
- [ ] **Step 3**: Build the CLI Interface for data entry (`crm_cli.py`)
- [ ] **Step 4**: Add Automated Backup & Progress Analytics (`analytics.py`)
- [ ] **Step 5**: (Optional) Deploy a sleek local Streamlit Dashboard (`app.py`)

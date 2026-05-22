# private_crm/app.py
import streamlit as st
import pandas as pd
import crm_engine
import sheets_sync
from datetime import datetime
import threading
import base64
import os

@st.cache_data
def get_image_base64(path):
    with open(path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()


# Helper wrapper for Pandas Styler to maintain compatibility with all Pandas versions
def apply_style_map(styler, func, **kwargs):
    if hasattr(styler, 'map'):
        return styler.map(func, **kwargs)
    else:
        return styler.applymap(func, **kwargs)

# Warm semantic cell stylers for dataframes
def style_difficulty(val):
    if val == "Easy":
        return "background-color: #e2f0d9; color: #385723; font-weight: 500; font-family: 'JetBrains Mono', monospace;"
    elif val == "Medium":
        return "background-color: #fcf2d4; color: #7f6000; font-weight: 500; font-family: 'JetBrains Mono', monospace;"
    elif val == "Hard":
        return "background-color: #fce4d6; color: #c96442; font-weight: 600; font-family: 'JetBrains Mono', monospace;"
    return ""

def style_job_status(val):
    if val == "Applied":
        return "background-color: #e8e6dc; color: #3d3d3a; font-weight: 500;"
    elif val == "Interviewing":
        return "background-color: #fcf2d4; color: #7f6000; font-weight: 500;"
    elif val == "Offered":
        return "background-color: #e2f0d9; color: #385723; font-weight: 600;"
    elif val == "Rejected":
        return "background-color: #fce4d6; color: #c96442; font-weight: 500;"
    return ""

def style_referral_status(val):
    if val == "None":
        return "color: #87867f;"
    elif val == "Requested":
        return "background-color: #fcf2d4; color: #7f6000; font-weight: 500;"
    elif val == "Referred":
        return "background-color: #e2f0d9; color: #385723; font-weight: 600;"
    return ""

def style_revision(val):
    if "Needs Rev" in str(val) or val == 1:
        return "background-color: #fce4d6; color: #c96442; font-weight: 600;"
    elif "Mastered" in str(val) or val == 0:
        return "background-color: #e2f0d9; color: #385723; font-weight: 500;"
    return ""

def style_outreach_status(val):
    if val == "Sent":
        return "background-color: #e8e6dc; color: #3d3d3a; font-weight: 500;"
    elif val == "Replied":
        return "background-color: #fcf2d4; color: #7f6000; font-weight: 500;"
    elif val == "Referral Secured":
        return "background-color: #e2f0d9; color: #385723; font-weight: 600;"
    elif val == "Ghosted":
        return "background-color: #fce4d6; color: #c96442; font-weight: 500;"
    return ""

# Configure the Streamlit page aesthetics
st.set_page_config(
    page_title="Private CRM & Career Tracker",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling using Vanilla CSS (Claude Literary Salon Aesthetic)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital,wght@0,400;1,400&family=Inter:wght@300;400;500;600;700&family=Lora:ital,wght@0,400;0,500;0,600;0,700;1,400&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        /* Claude Surfaces */
        --bg: #f5f4ed;            /* Warm Parchment */
        --surface: #faf9f5;       /* Elevated Ivory */
        --surface-warm: #dedccf;  /* Darker Warm Sand (Sidebar anchor) */
        
        /* Foreground Ramp */
        --fg: #141413;            /* Near-Black */
        --fg-2: #3d3d3a;          /* Dark Charcoal */
        --muted: #5e5d59;         /* Olive Gray */
        --meta: #87867f;          /* Muted Gray */
        
        /* Borders */
        --border: #f0eee6;        /* Light Cream Border */
        --border-soft: #e8e6dc;   /* Warm Sand Border */
        
        /* Brand Accent */
        --accent: #c96442;        /* Terracotta Clay */
        --accent-on: #faf9f5;     /* Ivory on Terracotta */
        --accent-hover: #b85433;  /* Hover Terracotta */
        --accent-active: #aa4c2a; /* Pressed Terracotta */
        
        /* Semantic */
        --success: #17a34a;       /* Warm Sage Green */
        --warn: #eab308;          /* Warm Gold */
        --danger: #b53333;         /* Warm Red */
        
        /* Typography */
        --font-display: "Instrument Serif", "Lora", Georgia, serif;
        --font-body: "Inter", "Plus Jakarta Sans", system-ui, sans-serif;
        --font-mono: "JetBrains Mono", monospace;
        
        /* Sizing & Radius */
        --radius-sm: 8px;
        --radius-md: 12px;
        --radius-lg: 16px;
        
        /* Elevation & Motion */
        --elev-flat: none;
        --elev-ring: 0 0 0 1px var(--border);
        --elev-raised: 0 0 0 1px var(--border), rgba(0, 0, 0, 0.04) 0px 4px 24px;
        --focus-ring: 0 0 0 3px rgba(201, 100, 66, 0.25);
        --motion-fast: 150ms;
        --ease-standard: cubic-bezier(0.2, 0, 0, 1);
    }

    /* Global Overrides */
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: var(--bg) !important;
        color: var(--fg) !important;
        font-family: var(--font-body) !important;
    }
    
    /* Scrollbars Restyling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: var(--bg);
    }
    ::-webkit-scrollbar-thumb {
        background: var(--border-soft);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: var(--muted);
    }
    
    /* Sidebar restyling (Visual Anchoring with Darker Sand) */
    [data-testid="stSidebar"] {
        background-color: var(--surface-warm) !important;
        border-right: 1px solid var(--border-soft) !important;
    }
    [data-testid="stSidebarNav"] {
        background-color: transparent !important;
    }
    
    /* Typography style overrides */
    h1, h2, h3, h4, h5, h6 {
        font-family: var(--font-display) !important;
        font-weight: 500 !important;
        color: var(--fg) !important;
    }
    
    .main-header {
        font-family: var(--font-display) !important;
        font-size: 2.75rem !important;
        font-weight: 500 !important;
        color: var(--fg) !important;
        border-bottom: 2px solid var(--border-soft) !important;
        padding-bottom: 12px !important;
        margin-bottom: 24px !important;
    }
    
    /* Metrics panel CSS custom cards */
    .metric-card {
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-md) !important;
        padding: 18px 22px !important;
        box-shadow: var(--elev-ring) !important;
        transition: all var(--motion-fast) var(--ease-standard) !important;
        display: flex;
        flex-direction: column;
        justify-content: center;
        min-height: 110px;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--elev-raised) !important;
    }
    .metric-label {
        color: var(--muted) !important;
        font-family: var(--font-body) !important;
        font-size: 0.85rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.08em !important;
        margin-bottom: 6px !important;
        font-weight: 500 !important;
    }
    .metric-value {
        color: var(--accent) !important;
        font-family: var(--font-display) !important;
        font-size: 2.3rem !important;
        font-weight: 600 !important;
        line-height: 1.1 !important;
    }
    .metric-card.applications {
        border-left: 4px solid var(--accent) !important;
    }
    .metric-card.interviews {
        border-left: 4px solid var(--warn) !important;
    }
    .metric-card.leetcode {
        border-left: 4px solid var(--success) !important;
    }
    .metric-card.outreach {
        border-left: 4px solid var(--muted) !important;
    }
    
    /* Interactive form inputs */
    .stTextInput input, .stTextArea textarea, .stSelectbox [role="combobox"], .stDateInput input {
        background-color: var(--surface) !important;
        border: 1px solid var(--border-soft) !important;
        border-radius: var(--radius-sm) !important;
        color: var(--fg) !important;
        font-family: var(--font-body) !important;
        padding: 8px 12px !important;
        transition: all var(--motion-fast) var(--ease-standard) !important;
        box-shadow: inset 0 1px 2px rgba(0,0,0,0.02) !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox [role="combobox"]:focus, .stDateInput input:focus {
        border-color: var(--accent) !important;
        box-shadow: var(--focus-ring) !important;
        outline: none !important;
    }
    
    /* Expanders styled like warm ivory panels */
    div[data-testid="stExpander"] {
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-md) !important;
        box-shadow: var(--elev-ring) !important;
        margin-bottom: 20px !important;
        transition: all var(--motion-fast) var(--ease-standard) !important;
    }
    div[data-testid="stExpander"]:hover {
        box-shadow: var(--elev-raised) !important;
    }
    div[data-testid="stExpander"] > details {
        border: none !important;
    }
    div[data-testid="stExpander"] summary {
        font-family: var(--font-display) !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
        color: var(--fg) !important;
        padding: 12px 16px !important;
    }
    
    /* Form containment */
    .stForm {
        background-color: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: var(--radius-lg) !important;
        box-shadow: var(--elev-raised) !important;
        padding: 24px !important;
    }
    
    /* Primary buttons matching terracotta */
    .stButton>button, .stFormSubmitButton>button {
        background-color: var(--accent) !important;
        color: var(--accent-on) !important;
        border: 1px solid var(--accent) !important;
        border-radius: var(--radius-md) !important;
        padding: 8px 24px !important;
        font-family: var(--font-body) !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        transition: all var(--motion-fast) var(--ease-standard) !important;
        cursor: pointer !important;
        box-shadow: 0 2px 4px rgba(201, 100, 66, 0.1) !important;
        width: 100%;
    }
    .stButton>button:hover, .stFormSubmitButton>button:hover {
        background-color: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
        color: var(--accent-on) !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(201, 100, 66, 0.2) !important;
    }
    .stButton>button:active, .stFormSubmitButton>button:active {
        background-color: var(--accent-active) !important;
        transform: translateY(0px) !important;
    }
    
    /* Secondary Action Button - Column 2 in edit forms (e.g. Delete Record) */
    div[data-testid="column"]:nth-of-type(2) button {
        background-color: var(--border-soft) !important;
        color: var(--fg) !important;
        border: 1px solid var(--border-soft) !important;
        box-shadow: none !important;
    }
    div[data-testid="column"]:nth-of-type(2) button:hover {
        background-color: #fce4d6 !important; /* light red-peach */
        border-color: #c96442 !important;     /* terracotta border */
        color: #c96442 !important;            /* red-orange text */
        transform: translateY(-1px) !important;
    }
    div[data-testid="column"]:nth-of-type(2) button:active {
        background-color: #f8cbad !important;
        transform: translateY(0px) !important;
    }
    
    /* Style sidebar radio buttons to look like beautifully custom floating tabs */
    [data-testid="stSidebar"] div[data-testid="stRadio"] [role="radiogroup"] {
        padding: 0 !important;
    }
    [data-testid="stSidebar"] div[data-testid="stRadio"] label {
        background-color: transparent !important;
        border: 1px solid transparent !important;
        border-radius: var(--radius-md) !important;
        padding: 10px 14px !important;
        margin-bottom: 8px !important;
        transition: all var(--motion-fast) var(--ease-standard) !important;
        cursor: pointer !important;
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
    }
    [data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {
        background-color: rgba(250, 249, 245, 0.4) !important; /* soft light highlight */
    }
    [data-testid="stSidebar"] div[data-testid="stRadio"] [data-checked="true"] {
        background-color: var(--surface) !important; /* Ivory card */
        border: 1px solid var(--border) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04), 0 0 0 1px rgba(0, 0, 0, 0.01) !important;
    }
    /* Hide the radio circles to make them look like elegant modern dashboard tabs */
    [data-testid="stSidebar"] div[data-testid="stRadio"] label > div:first-child {
        display: none !important;
    }
    /* Explicitly override Streamlit's white-on-white/dark labels to ensure perfect contrast */
    [data-testid="stSidebar"] div[data-testid="stRadio"] label p {
        color: var(--muted) !important; /* Inactive: Olive Gray */
        font-family: var(--font-body) !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        margin: 0 !important;
        transition: color var(--motion-fast) var(--ease-standard) !important;
    }
    [data-testid="stSidebar"] div[data-testid="stRadio"] label:hover p {
        color: var(--fg) !important; /* Hover: Near-Black */
    }
    [data-testid="stSidebar"] div[data-testid="stRadio"] [data-checked="true"] p {
        color: var(--accent) !important; /* Selected: Terracotta */
        font-weight: 600 !important;
    }
    
    /* Clean dataframes and scrollbars */
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--border-soft) !important;
        border-radius: var(--radius-md) !important;
        background-color: var(--surface) !important;
        padding: 4px 8px 4px 4px !important; /* Added right padding for visual comfort */
    }
    
    /* Elegant floating scrollbars for tables - visible only on interaction/hover */
    div[data-testid="stDataFrame"] ::-webkit-scrollbar {
        width: 10px !important;
        height: 10px !important;
    }
    div[data-testid="stDataFrame"] ::-webkit-scrollbar-track {
        background: transparent !important; /* Transparent track to ensure zero text blockage */
    }
    div[data-testid="stDataFrame"] ::-webkit-scrollbar-thumb {
        background-color: transparent !important; /* Invisible by default */
        background-clip: padding-box !important;
        border: 2px solid transparent !important; /* Shrinks the visible thumb and creates a gap from content */
        border-radius: 6px !important;
        transition: background-color var(--motion-fast) !important;
    }
    div[data-testid="stDataFrame"]:hover ::-webkit-scrollbar-thumb {
        background-color: var(--border-soft) !important; /* Fades in to elegant warm sand on hover */
    }
    div[data-testid="stDataFrame"] ::-webkit-scrollbar-thumb:hover {
        background-color: var(--muted) !important; /* Darkens on scroll/drag */
    }
</style>
""", unsafe_allow_html=True)

# Display Brand Logo
try:
    logo_base64 = get_image_base64("private_crm/images_crm/logo.png")
    st.sidebar.markdown(
        f"""
        <div style="display: flex; justify-content: center; margin-top: 10px; margin-bottom: 10px;">
            <img src="data:image/png;base64,{logo_base64}" style="width: 120px; height: auto; pointer-events: none; -webkit-user-drag: none; user-select: none;">
        </div>
        """,
        unsafe_allow_html=True
    )
except Exception as e:
    st.sidebar.warning("Logo could not be loaded.")

# Define Sidebar Navigation
st.sidebar.markdown("<h2 style=\"font-family: 'Instrument Serif', 'Lora', Georgia, serif; font-weight: 500; text-align: center; color: #141413; font-size: 1.5rem; margin-top: 10px; margin-bottom: 20px;\">CRM Navigation</h2>", unsafe_allow_html=True)
menu = st.sidebar.radio(
    "Go to:",
    ["Dashboard Overview", "Job Pipeline", "Leetcode Log", "Outreach CRM"]
)

st.sidebar.markdown("---")

# Quick Sync Button in Sidebar
creds_file = os.path.join(os.path.dirname(__file__), "credentials.json")
if os.path.exists(creds_file):
    if st.sidebar.button("Sync with Google Sheets"):
        with st.spinner("Backing up local database to Google Sheets..."):
            sheets_sync.sync_local_to_sheets()
            st.sidebar.success("Successfully Synced!")
else:
    st.sidebar.info("Cloud sync is inactive. To enable backups, add your Google credentials.json file to the private_crm/ directory.")

# Fetch fresh data from local engine
jobs_data = crm_engine.fetch_all("jobs")
leetcode_data = crm_engine.fetch_all("leetcode")
outreach_data = crm_engine.fetch_all("outreach")

# Convert list of dicts to DataFrames for easy visualization
df_jobs = pd.DataFrame(jobs_data) if jobs_data else pd.DataFrame(columns=["id", "company", "role", "status", "applied_date", "salary", "referral_status", "notes"])
df_leetcode = pd.DataFrame(leetcode_data) if leetcode_data else pd.DataFrame(columns=["id", "problem_name", "topic", "difficulty", "date_solved", "needs_revision"])
df_outreach = pd.DataFrame(outreach_data) if outreach_data else pd.DataFrame(columns=["id", "contact_name", "company", "linkedin_url", "date_contacted", "status", "notes"])

# =====================================================================
# REUSABLE EDIT & DELETE COMPONENT RENDERERS
# =====================================================================

def render_job_edit_delete(df_jobs, suffix="top"):
    panel_label = f"Edit or Delete Application ({suffix.title()} Panel)"
    with st.expander(panel_label, expanded=False):
        job_options = {f"ID {row['id']} - {row['company']} ({row['role']})": row for _, row in df_jobs.iterrows()}
        selected_job_label = st.selectbox(
            "Select Application to Manage", 
            options=list(job_options.keys()), 
            key=f"select_job_to_edit_{suffix}"
        )
        
        if selected_job_label:
            selected_job = job_options[selected_job_label]
            
            with st.form(f"edit_job_form_{suffix}", clear_on_submit=False):
                col1, col2 = st.columns(2)
                with col1:
                    edit_company = st.text_input("Company Name *", value=selected_job["company"], key=f"edit_job_company_{suffix}")
                    edit_role = st.text_input("Role Title *", value=selected_job["role"], key=f"edit_job_role_{suffix}")
                    edit_salary = st.text_input("Salary / Package Range", value=selected_job["salary"], key=f"edit_job_salary_{suffix}")
                with col2:
                    status_list = ["Applied", "Interviewing", "Offered", "Rejected"]
                    try:
                        status_idx = status_list.index(selected_job["status"])
                    except ValueError:
                        status_idx = 0
                    edit_status = st.selectbox("Application Status", status_list, index=status_idx, key=f"edit_job_status_{suffix}")
                    
                    ref_list = ["None", "Requested", "Referred"]
                    try:
                        ref_idx = ref_list.index(selected_job["referral_status"])
                    except ValueError:
                        ref_idx = 0
                    edit_referral = st.selectbox("Referral Status", ref_list, index=ref_idx, key=f"edit_job_referral_{suffix}")
                    
                    try:
                        date_obj = datetime.strptime(selected_job["applied_date"], '%Y-%m-%d').date()
                    except Exception:
                        date_obj = datetime.today().date()
                    edit_applied_date = st.date_input("Date Applied", date_obj, key=f"edit_job_date_{suffix}")
                    
                edit_notes = st.text_area("Interview Notes / Job Link", value=selected_job["notes"] or "", key=f"edit_job_notes_{suffix}")
                
                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    save_changes = st.form_submit_button("Save Changes", use_container_width=True)
                with btn_col2:
                    delete_rec = st.form_submit_button("Delete Record", use_container_width=True)
                    
                if save_changes:
                    if edit_company and edit_role:
                        formatted_date = edit_applied_date.strftime('%Y-%m-%d')
                        updated_fields = {
                            "company": edit_company,
                            "role": edit_role,
                            "salary": edit_salary,
                            "status": edit_status,
                            "referral_status": edit_referral,
                            "applied_date": formatted_date,
                            "notes": edit_notes
                        }
                        if crm_engine.update_record("jobs", int(selected_job["id"]), updated_fields):
                            st.success(f"Successfully updated application for {edit_role} at {edit_company}! Cloud syncing in background...")
                            threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["jobs"]}).start()
                            st.rerun()
                        else:
                            st.error("Failed to update record in local database.")
                    else:
                        st.error("Company and Role are required!")
                        
                if delete_rec:
                    if crm_engine.delete_record("jobs", int(selected_job["id"])):
                        st.success(f"Successfully deleted application for {selected_job['role']} at {selected_job['company']}! Cloud syncing in background...")
                        threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["jobs"]}).start()
                        st.rerun()
                    else:
                        st.error("Failed to delete record from local database.")

def render_leetcode_edit_delete(df_leetcode, suffix="top"):
    panel_label = f"Edit or Delete Problem ({suffix.title()} Panel)"
    with st.expander(panel_label, expanded=False):
        lc_options = {f"ID {row['id']} - {row['problem_name']} ({row['difficulty']})": row for _, row in df_leetcode.iterrows()}
        selected_lc_label = st.selectbox(
            "Select Problem to Manage", 
            options=list(lc_options.keys()), 
            key=f"select_lc_to_edit_{suffix}"
        )
        
        if selected_lc_label:
            selected_lc = lc_options[selected_lc_label]
            
            with st.form(f"edit_leetcode_form_{suffix}", clear_on_submit=False):
                col1, col2 = st.columns(2)
                with col1:
                    edit_prob_name = st.text_input("Problem Name *", value=selected_lc["problem_name"], key=f"edit_lc_name_{suffix}")
                    topic_list = [
                        "Arrays & Matrices",
                        "Strings",
                        "Linked Lists",
                        "Trees & Tries",
                        "Graphs",
                        "DP",
                        "Greedy",
                        "Recursion & Backtracking",
                        "Searching & Sorting",
                        "Math & Bit Manipulation",
                        "Hash Tables",
                        "Sliding Window / Two Pointers",
                        "Heaps & Priority Queues",
                        "Stacks & Queues",
                        "Other"
                    ]
                    try:
                        topic_idx = topic_list.index(selected_lc["topic"])
                    except ValueError:
                        topic_idx = 0
                    edit_topic = st.selectbox("Topic Category", topic_list, index=topic_idx, key=f"edit_lc_topic_{suffix}")
                with col2:
                    diff_list = ["Easy", "Medium", "Hard"]
                    try:
                        diff_idx = diff_list.index(selected_lc["difficulty"])
                    except ValueError:
                        diff_idx = 0
                    edit_difficulty = st.selectbox("Difficulty", diff_list, index=diff_idx, key=f"edit_lc_diff_{suffix}")
                    
                    try:
                        date_obj = datetime.strptime(selected_lc["date_solved"], '%Y-%m-%d').date()
                    except Exception:
                        date_obj = datetime.today().date()
                    edit_date_solved = st.date_input("Date Solved", date_obj, key=f"edit_lc_date_{suffix}")
                    
                edit_needs_rev = st.checkbox("Mark for revision later?", value=(int(selected_lc["needs_revision"]) == 1), key=f"edit_lc_rev_{suffix}")
                
                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    save_changes_lc = st.form_submit_button("Save Changes", use_container_width=True)
                with btn_col2:
                    delete_rec_lc = st.form_submit_button("Delete Record", use_container_width=True)
                    
                if save_changes_lc:
                    if edit_prob_name:
                        formatted_date = edit_date_solved.strftime('%Y-%m-%d')
                        rev_val = 1 if edit_needs_rev else 0
                        updated_fields = {
                            "problem_name": edit_prob_name,
                            "topic": edit_topic,
                            "difficulty": edit_difficulty,
                            "date_solved": formatted_date,
                            "needs_revision": rev_val
                        }
                        if crm_engine.update_record("leetcode", int(selected_lc["id"]), updated_fields):
                            st.success(f"Successfully updated Leetcode problem: {edit_prob_name}! Cloud syncing in background...")
                            threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["leetcode"]}).start()
                            st.rerun()
                        else:
                            st.error("Failed to update record in local database.")
                    else:
                        st.error("Problem Name is required!")
                        
                if delete_rec_lc:
                    if crm_engine.delete_record("leetcode", int(selected_lc["id"])):
                        st.success(f"Successfully deleted Leetcode problem: {selected_lc['problem_name']}! Cloud syncing in background...")
                        threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["leetcode"]}).start()
                        st.rerun()
                    else:
                        st.error("Failed to delete record from local database.")

def render_outreach_edit_delete(df_outreach, suffix="top"):
    panel_label = f"Edit or Delete Outreach Record ({suffix.title()} Panel)"
    with st.expander(panel_label, expanded=False):
        outreach_options = {f"ID {row['id']} - {row['contact_name']} at {row['company']}": row for _, row in df_outreach.iterrows()}
        selected_outreach_label = st.selectbox(
            "Select Outreach Record to Manage", 
            options=list(outreach_options.keys()), 
            key=f"select_outreach_to_edit_{suffix}"
        )
        
        if selected_outreach_label:
            selected_outreach = outreach_options[selected_outreach_label]
            
            with st.form(f"edit_outreach_form_{suffix}", clear_on_submit=False):
                col1, col2 = st.columns(2)
                with col1:
                    edit_contact_name = st.text_input("Contact Name *", value=selected_outreach["contact_name"], key=f"edit_out_name_{suffix}")
                    edit_outreach_company = st.text_input("Company *", value=selected_outreach["company"], key=f"edit_out_company_{suffix}")
                with col2:
                    edit_linkedin_url = st.text_input("LinkedIn Profile URL", value=selected_outreach["linkedin_url"] or "", key=f"edit_out_li_{suffix}")
                    status_list_outreach = ["Sent", "Replied", "Referral Secured", "Ghosted"]
                    try:
                        status_idx = status_list_outreach.index(selected_outreach["status"])
                    except ValueError:
                        status_idx = 0
                    edit_outreach_status = st.selectbox("Outreach Status", status_list_outreach, index=status_idx, key=f"edit_out_status_{suffix}")
                    
                    try:
                        date_obj = datetime.strptime(selected_outreach["date_contacted"], '%Y-%m-%d').date()
                    except Exception:
                        date_obj = datetime.today().date()
                    edit_date_contacted = st.date_input("Date Contacted", date_obj, key=f"edit_out_date_{suffix}")
                    
                edit_outreach_notes = st.text_area("Conversation Context / Referral Link / Follow Up Date", value=selected_outreach["notes"] or "", key=f"edit_out_notes_{suffix}")
                
                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    save_changes_outreach = st.form_submit_button("Save Changes", use_container_width=True)
                with btn_col2:
                    delete_rec_outreach = st.form_submit_button("Delete Record", use_container_width=True)
                    
                if save_changes_outreach:
                    if edit_contact_name and edit_outreach_company:
                        formatted_date = edit_date_contacted.strftime('%Y-%m-%d')
                        updated_fields = {
                            "contact_name": edit_contact_name,
                            "company": edit_outreach_company,
                            "linkedin_url": edit_linkedin_url,
                            "date_contacted": formatted_date,
                            "status": edit_outreach_status,
                            "notes": edit_outreach_notes
                        }
                        if crm_engine.update_record("outreach", int(selected_outreach["id"]), updated_fields):
                            st.success(f"Successfully updated outreach to {edit_contact_name}! Cloud syncing in background...")
                            threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["outreach"]}).start()
                            st.rerun()
                        else:
                            st.error("Failed to update record in local database.")
                    else:
                        st.error("Contact Name and Company are required!")
                        
                if delete_rec_outreach:
                    if crm_engine.delete_record("outreach", int(selected_outreach["id"])):
                        st.success(f"Successfully deleted outreach to {selected_outreach['contact_name']}! Cloud syncing in background...")
                        threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["outreach"]}).start()
                        st.rerun()
                    else:
                        st.error("Failed to delete record from local database.")


# =====================================================================
# PAGE 1: DASHBOARD OVERVIEW
# =====================================================================
if menu == "Dashboard Overview":
    st.markdown("<h1 class='main-header'>Your Career Progress</h1>", unsafe_allow_html=True)
    st.write("Welcome, Ruturaj! Here is a high-level summary of your 30-day preparation and job search metrics.")
    
    # Metics Layout (Upgrade to custom Claude container cards)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card applications">
                <div class="metric-label">Total Applications</div>
                <div class="metric-value">{len(df_jobs)}</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        interviewing = len(df_jobs[df_jobs['status'] == 'Interviewing']) if not df_jobs.empty else 0
        st.markdown(f"""
            <div class="metric-card interviews">
                <div class="metric-label">Active Interviews</div>
                <div class="metric-value">{interviewing}</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class="metric-card leetcode">
                <div class="metric-label">Leetcode Solved</div>
                <div class="metric-value">{len(df_leetcode)}</div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
            <div class="metric-card outreach">
                <div class="metric-label">Outreach Made</div>
                <div class="metric-value">{len(df_outreach)}</div>
            </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # visual breakdown (full width)
    st.markdown("### Recent Job Applications")
    if not df_jobs.empty:
        st_df = df_jobs[["company", "role", "status", "applied_date"]].head(5)
        styler = apply_style_map(st_df.style, style_job_status, subset=['status'])
        st.dataframe(styler, width="stretch")
    else:
        st.info("No applications logged yet. Go to 'Job Pipeline' to log your first job!")
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("### Leetcode Topic Distribution")
    if not df_leetcode.empty:
        topic_counts = df_leetcode['topic'].value_counts()
        st.bar_chart(topic_counts, color = "#c39797")
    else:
        st.info("No problems logged yet. Go to 'Leetcode Log' to log your practice!")


# =====================================================================
# PAGE 2: JOB PIPELINE
# =====================================================================
elif menu == "Job Pipeline":
    st.markdown("<h1 class='main-header'>Job Application Pipeline</h1>", unsafe_allow_html=True)
    
    # Form to insert new job
    with st.expander("Log New Job Application", expanded=False):
        with st.form("new_job_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                company = st.text_input("Company Name *")
                role = st.text_input("Role Title *", value="SDE-1")
                salary = st.text_input("Salary / Package Range", value="N/A")
            with col2:
                status = st.selectbox("Application Status", ["Applied", "Interviewing", "Offered", "Rejected"])
                referral = st.selectbox("Referral Status", ["None", "Requested", "Referred"])
                applied_date = st.date_input("Date Applied", datetime.today())
                
            notes = st.text_area("Interview Notes / Job Link")
            submit_job = st.form_submit_button("Log Job")
            
            if submit_job:
                if company and role:
                    formatted_date = applied_date.strftime('%Y-%m-%d')
                    crm_engine.add_job(company, role, status, formatted_date, salary, referral, notes)
                    st.success(f"Successfully logged application for {role} at {company}! Cloud syncing in background...")
                    # Automatically sync to Sheets in background asynchronously
                    threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["jobs"]}).start()
                    st.rerun()
                else:
                    st.error("Company and Role are required fields!")

    if not df_jobs.empty:
        # Render Edit & Delete Panel at the top of the table
        render_job_edit_delete(df_jobs, suffix="top")

    st.markdown("### Active Applications")
    if not df_jobs.empty:
        st_df = df_jobs[["id", "company", "role", "status", "applied_date", "salary", "referral_status", "notes"]]
        styler = apply_style_map(st_df.style, style_job_status, subset=['status'])
        styler = apply_style_map(styler, style_referral_status, subset=['referral_status'])
        st.dataframe(styler, width="stretch")
        # Render Edit & Delete Panel at the bottom of the table too
        render_job_edit_delete(df_jobs, suffix="bottom")
    else:
        st.info("No applications logged yet.")


# =====================================================================
# PAGE 3: LEETCODE LOG
# =====================================================================
elif menu == "Leetcode Log":
    st.markdown("<h1 class='main-header'>Leetcode Solved Log</h1>", unsafe_allow_html=True)
    
    with st.expander("Log Solved Leetcode Problem", expanded=False):
        with st.form("new_leetcode_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                prob_name = st.text_input("Problem Name * (e.g. 'Three Sum')")
                topic = st.selectbox("Topic Category", [
                    "Arrays & Matrices",
                    "Strings",
                    "Linked Lists",
                    "Trees & Tries",
                    "Graphs",
                    "DP",
                    "Greedy",
                    "Recursion & Backtracking",
                    "Searching & Sorting",
                    "Math & Bit Manipulation",
                    "Hash Tables",
                    "Sliding Window / Two Pointers",
                    "Heaps & Priority Queues",
                    "Stacks & Queues",
                    "Other"
                ])
            with col2:
                difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
                date_solved = st.date_input("Date Solved", datetime.today())
                
            needs_rev = st.checkbox("Mark for revision later?")
            submit_lc = st.form_submit_button("Log Problem")
            
            if submit_lc:
                if prob_name:
                    formatted_date = date_solved.strftime('%Y-%m-%d')
                    rev_val = 1 if needs_rev else 0
                    result = crm_engine.add_leetcode(prob_name, topic, difficulty, formatted_date, rev_val)
                    if result:
                        st.success(f"Successfully logged solved problem: {prob_name}! Cloud syncing in background...")
                        threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["leetcode"]}).start()
                        st.rerun()
                else:
                    st.error("Problem Name is required!")

    if not df_leetcode.empty:
        # Render Edit & Delete Panel at the top of the table
        render_leetcode_edit_delete(df_leetcode, suffix="top")

    st.markdown("### Solved Problems Database")
    if not df_leetcode.empty:
        # Display revision warning flags nicely
        df_display = df_leetcode.copy()
        df_display['needs_revision'] = df_display['needs_revision'].apply(lambda x: "Needs Revision" if x == 1 else "Mastered")
        st_df = df_display[["id", "problem_name", "topic", "difficulty", "date_solved", "needs_revision"]]
        styler = apply_style_map(st_df.style, style_difficulty, subset=['difficulty'])
        styler = apply_style_map(styler, style_revision, subset=['needs_revision'])
        st.dataframe(styler, width="stretch")
        # Render Edit & Delete Panel at the bottom of the table too
        render_leetcode_edit_delete(df_leetcode, suffix="bottom")
    else:
        st.info("No Leetcode problems logged yet. Keep pushing, Ruturaj!")


# =====================================================================
# OUTREACH & NETWORKING
# =====================================================================
elif menu == "Outreach CRM":
    st.markdown("<h1 class='main-header'>Outreach & Networking CRM</h1>", unsafe_allow_html=True)
    st.write("Track your LinkedIn/Email networking contacts here. A referral is the fastest way to get an SDE job.")
    
    with st.expander("Log New Contact Outreach", expanded=False):
        with st.form("new_outreach_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                contact_name = st.text_input("Contact Name *")
                company = st.text_input("Company / Organization *")
            with col2:
                linkedin_url = st.text_input("LinkedIn Profile URL")
                status = st.selectbox("Outreach Status", ["Sent", "Replied", "Referral Secured", "Ghosted"])
                
            notes = st.text_area("Conversation Context / Referral Link / Follow Up Date")
            submit_outreach = st.form_submit_button("Log Contact")
            
            if submit_outreach:
                if contact_name and company:
                    date_contacted = datetime.today().strftime('%Y-%m-%d')
                    crm_engine.add_outreach(contact_name, company, linkedin_url, date_contacted, status, notes)
                    st.success(f"Successfully logged outreach to {contact_name} at {company}! Cloud syncing in background...")
                    threading.Thread(target=sheets_sync.sync_local_to_sheets, kwargs={"tables": ["outreach"]}).start()
                    st.rerun()
                else:
                    st.error("Contact Name and Company are required fields!")

    if not df_outreach.empty:
        # Render Edit & Delete Panel at the top of the table
        render_outreach_edit_delete(df_outreach, suffix="top")

    st.markdown("### Networking Pipelines")
    if not df_outreach.empty:
        st_df = df_outreach[["id", "contact_name", "company", "linkedin_url", "date_contacted", "status", "notes"]]
        styler = apply_style_map(st_df.style, style_outreach_status, subset=['status'])
        st.dataframe(styler, width="stretch")
        # Render Edit & Delete Panel at the bottom of the table too
        render_outreach_edit_delete(df_outreach, suffix="bottom")
    else:
        st.info("No networking outreaches logged yet. Remember to reach out to NSUT alumni senior!")

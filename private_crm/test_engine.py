# private_crm/test_engine.py
# Run this script to test your core database operations!
import crm_engine

def run_tests():
    print("--- 🚀 Testing SQLite CRM Engine ---")
    
    # 1. Insert a test job
    job_id = crm_engine.add_job(
        company="Google", 
        role="SDE-1", 
        status="Applied", 
        salary="L4 Equivalent", 
        notes="Referred by NSUT Senior"
    )
    
    # 2. Insert a Leetcode problem
    lc_id = crm_engine.add_leetcode(
        problem_name="Two Sum", 
        topic="Arrays", 
        difficulty="Easy", 
        needs_revision=0
    )
    
    # 3. Insert an outreach record
    outreach_id = crm_engine.add_outreach(
        contact_name="Aman Gupta", 
        company="Microsoft", 
        linkedin_url="https://linkedin.com/in/aman-gupta-nsut", 
        status="Sent", 
        notes="Asked for SDE-1 referral"
    )
    
    print("\n--- 📝 Fetching and Displaying Stored Records ---")
    
    # 4. Fetch all jobs
    jobs = crm_engine.fetch_all("jobs")
    print(f"\nJobs Stored: {len(jobs)}")
    for j in jobs:
        print(f"  [{j['id']}] {j['role']} at {j['company']} - Status: {j['status']}")
        
    # 5. Fetch all Leetcode problems
    problems = crm_engine.fetch_all("leetcode")
    print(f"\nLeetcode Solved: {len(problems)}")
    for p in problems:
        print(f"  [{p['id']}] {p['problem_name']} ({p['difficulty']}) - Topic: {p['topic']}")

if __name__ == "__main__":
    run_tests()

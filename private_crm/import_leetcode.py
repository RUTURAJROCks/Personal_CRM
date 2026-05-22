# private_crm/import_leetcode.py
import os
import re
import sqlite3
from datetime import datetime

# Path setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "leetcode_solve.txt")
DB_PATH = os.path.join(BASE_DIR, "crm.db")

# Month mapping
MONTH_MAP = {
    "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04", "May": "05", "Jun": "06",
    "Jul": "07", "Aug": "08", "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12"
}

def parse_date(date_str):
    date_str = date_str.strip()
    # Format YYYY.MM.DD
    m2 = re.match(r'^(\d{4})\.(\d{2})\.(\d{2})$', date_str)
    if m2:
        return f"{m2.group(1)}-{m2.group(2)}-{m2.group(3)}"
    
    # Format Month Day, e.g. "Mar 26"
    m1 = re.match(r'^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d+)$', date_str)
    if m1:
        mon = MONTH_MAP[m1.group(1)]
        day = int(m1.group(2))
        day_str = f"{day:02d}"
        # Determine year: Jan-May are 2026, rest are 2025
        year = "2026" if m1.group(1) in ["Jan", "Feb", "Mar", "Apr", "May"] else "2025"
        return f"{year}-{mon}-{day_str}"
    
    return None

def guess_topic(name):
    name_lower = name.lower()
    
    # 1. Sliding Window & Two Pointers
    if any(k in name_lower for k in ["window", "sliding", "two pointer", "three sum", "3sum", "4sum", "four sum", "consecutive", "longest substring without repeating", "container with most water", "trap rain", "trapping rain"]):
        return "Sliding Window / Two Pointers"
        
    # 2. Linked Lists
    if any(k in name_lower for k in ["list", "node", "cycle", "linked"]):
        return "Linked Lists"
        
    # 3. Trees & Tries
    if any(k in name_lower for k in ["tree", "bst", "trie", "depth", "inorder", "preorder", "postorder", "ancestor", "path sum", "serialize", "deserialize", "lowest common"]):
        return "Trees & Tries"
        
    # 4. Graphs & Topological Sort
    if any(k in name_lower for k in ["graph", "island", "ladder", "flight", "course", "schedule", "network", "people", "secret", "shortest path", "dijkstra", "bipartite", "clone graph", "mst", "oranges", "water", "flow", "swim", "rooms"]):
        return "Graphs"
        
    # 5. Heaps & Priority Queues
    if any(k in name_lower for k in ["heap", "priority queue", "kth largest", "kth smallest", "top k", "median", "stream", "flood"]):
        return "Heaps & Priority Queues"
        
    # 6. Stacks & Queues
    if any(k in name_lower for k in ["stack", "queue", "parentheses", "monotonic stack", "calculator", "valid parentheses", "eval"]):
        return "Stacks & Queues"
        
    # 7. Dynamic Programming
    if any(k in name_lower for k in ["dp", "subsequence", "profit", "buy", "sell", "stock", "climb", "knapsack", "edit distance", "lcs", "lis", "house robber", "word break", "coin change", "partition equal subset sum", "maximal rectangle", "burst balloons"]):
        return "DP"
        
    # 8. Greedy
    if any(k in name_lower for k in ["greedy", "jump", "interval", "gas station", "candy", "minimize", "maximize", "minimum cost", "teleportation", "boxes"]):
        return "Greedy"
        
    # 9. Recursion & Backtracking
    if any(k in name_lower for k in ["recursive", "fibonacci", "permute", "permutation", "subset", "backtrack", "n-queens", "combination sum", "word search", "sudoku"]):
        return "Recursion & Backtracking"
        
    # 10. Searching & Sorting
    if any(k in name_lower for k in ["sort", "search", "binary search", "pivot", "kth", "find first and last", "search insert", "letter greater", "cows", "spells", "potions", "bananas", "eating"]):
        return "Searching & Sorting"
        
    # 11. Strings
    if any(k in name_lower for k in ["string", "anagram", "prefix", "palindrome", "word", "regex", "compression", "char", "substring", "text", "ip", "path", "pattern", "common prefix", "last word", "note", "code", "validator"]):
        return "Strings"
        
    # 12. Math & Geometry & Bit Manipulation
    if any(k in name_lower for k in ["math", "bit", "bitwise", "power", "divide", "multiply", "number", "integer", "prime", "digits", "roman", "add two", "binary", "square", "rectangle", "area", "point", "coordinate", "line", "circle", "geometry", "scores", "fraction", "factorial", "gcd", "lcm", "pow", "sqrt", "divisor", "divisible", "plus", "zero", "one", "multiples", "multiple", "bottles"]):
        return "Math & Bit Manipulation"
        
    # 13. Hash Tables & Sets
    if any(k in name_lower for k in ["hash", "map", "dict", "set", "duplicate", "frequency", "intersection", "two sum", "2sum", "contains duplicate", "cache", "twitter"]):
        return "Hash Tables"
        
    # 14. Arrays & Matrices
    if any(k in name_lower for k in ["sum", "array", "subarray", "matrix", "matrices", "submatrix", "submatrices", "diagonal", "merge", "partition", "rotate", "product of array", "spiral", "element", "remove", "index", "find", "largest", "smallest", "value", "values", "nums", "max", "min", "difference", "balloon", "balloons", "event", "events", "user", "users", "cells", "grid", "row", "column"]):
        return "Arrays & Matrices"
        
    return "Other"

def import_data():
    if not os.path.exists(FILE_PATH):
        print(f"Error: {FILE_PATH} not found.")
        return
        
    with open(FILE_PATH, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()
        
    # Filter empty lines and general noise
    lines = []
    for line in raw_lines:
        line_clean = line.strip()
        if line_clean and line_clean not in ["Practice History", "Filter"]:
            lines.append(line_clean)
            
    problems = []
    i = 0
    n = len(lines)
    
    while i < n:
        # We search for a valid date line to start a block
        date_val = parse_date(lines[i])
        if date_val and (i + 3 < n):
            prob_line = lines[i+1]
            diff_line = lines[i+2]
            status_line = lines[i+3]
            
            # Match problem pattern
            m_prob = re.match(r'^\d+\.\s+(.+)$', prob_line)
            if m_prob and status_line == "Accepted":
                problem_name = m_prob.group(1)
                
                # Standardize difficulty
                diff = diff_line
                if "Med" in diff:
                    diff = "Medium"
                elif "Easy" in diff:
                    diff = "Easy"
                elif "Hard" in diff:
                    diff = "Hard"
                else:
                    diff = "Medium" # fallback
                    
                topic = guess_topic(problem_name)
                
                problems.append({
                    "name": problem_name,
                    "topic": topic,
                    "difficulty": diff,
                    "date": date_val
                })
                i += 4
                continue
        i += 1
        
    print(f"Parsed {len(problems)} Leetcode problems from file!")
    
    # Save to SQLite crm.db
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    inserted_count = 0
    duplicate_count = 0
    
    for p in problems:
        try:
            cursor.execute("""
                INSERT INTO leetcode (problem_name, topic, difficulty, date_solved, needs_revision)
                VALUES (?, ?, ?, ?, 0)
            """, (p["name"], p["topic"], p["difficulty"], p["date"]))
            inserted_count += 1
        except sqlite3.IntegrityError:
            duplicate_count += 1
            
    conn.commit()
    print(f"Successfully inserted {inserted_count} new problems into database!")
    print(f"Skipped {duplicate_count} duplicate problems already in database.")
    
    # Clean/Migrate all existing database records to new topic categories
    print("Migrating and cleaning all existing database records to new topic categories...")
    cursor.execute("SELECT id, problem_name FROM leetcode")
    all_rows = cursor.fetchall()
    migrated_count = 0
    for row in all_rows:
        rid, name = row
        new_topic = guess_topic(name)
        cursor.execute("UPDATE leetcode SET topic = ? WHERE id = ?", (new_topic, rid))
        migrated_count += 1
    conn.commit()
    print(f"Successfully migrated {migrated_count} records to the new topic taxonomy!")
    
    conn.close()
    
    # Trigger sheets sync in background/foreground
    try:
        import sheets_sync
        print("Starting cloud sync with Google Sheets...")
        sheets_sync.sync_local_to_sheets()
        print("Google Sheets Sync complete! 🎉")
    except Exception as e:
        print(f"Warning: Sheets cloud sync failed, but local database is fully populated: {e}")

if __name__ == "__main__":
    import_data()

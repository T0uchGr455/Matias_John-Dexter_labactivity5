import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "campus_access.db")

def init_db():
    """Initializes the database schema and log table."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS access_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            entry_time TEXT NOT NULL,
            exit_time TEXT,
            status TEXT NOT NULL DEFAULT 'INSIDE'
        )
    """)
    conn.commit()
    conn.close()

def clear_logs():
    """Clears all records to ensure a fresh test state."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM access_logs")
    conn.commit()
    conn.close()

def record_entry(student_id: str, student_name: str) -> bool:
    """Logs student entry if not already marked as INSIDE."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT log_id FROM access_logs 
        WHERE student_id = ? AND status = 'INSIDE'
    """, (student_id,))
    active_record = cursor.fetchone()

    if active_record:
        print(f"[REJECTED] Student {student_name} (ID: {student_id}) has already entered and has not signed out yet.")
        conn.close()
        return False

    entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO access_logs (student_id, student_name, entry_time, status)
        VALUES (?, ?, ?, 'INSIDE')
    """, (student_id, student_name, entry_time))
    
    conn.commit()
    conn.close()
    print(f"[SUCCESS] Entry recorded for {student_name} (ID: {student_id}) at {entry_time}.")
    return True

def record_exit(student_id: str) -> bool:
    """Logs student exit if an active INSIDE entry exists."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT log_id, student_name FROM access_logs 
        WHERE student_id = ? AND status = 'INSIDE'
    """, (student_id,))
    active_record = cursor.fetchone()

    if not active_record:
        print(f"[REJECTED] Student ID {student_id} has not signed in yet.")
        conn.close()
        return False

    log_id, student_name = active_record
    exit_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Pass BOTH exit_time and log_id to match the 2 placeholders (?)
    cursor.execute("""
        UPDATE access_logs 
        SET exit_time = ?, status = 'COMPLETED'
        WHERE log_id = ?
    """, (exit_time, log_id))

    conn.commit()
    conn.close()
    print(f"[SUCCESS] Exit recorded for {student_name} (ID: {student_id}) at {exit_time}.")
    return True

def display_logs():
    """Prints current database records."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT log_id, student_id, student_name, entry_time, exit_time, status FROM access_logs")
    rows = cursor.fetchall()
    conn.close()

    print("\nDATABASE LOG TABLE:")
    print("-" * 88)
    print(f"{'LOG ID':<8} | {'STUDENT ID':<12} | {'NAME':<15} | {'ENTRY TIME':<20} | {'EXIT TIME':<20} | {'STATUS'}")
    print("-" * 88)
    if not rows:
        print("No log records in database.")
    else:
        for r in rows:
            ex_time = r[4] if r[4] else "N/A"
            print(f"{r[0]:<8} | {r[1]:<12} | {r[2]:<15} | {r[3]:<20} | {ex_time:<20} | {r[5]}")
    print("-" * 88 + "\n")

def EntryExitLogger():
    init_db()

    # --- EXAMPLE 1 ---
    print("=" * 88 +"\n")
    clear_logs()
    record_entry("2026-101", "Alex Mercer")
    record_exit("2026-101")
    display_logs()

    # --- EXAMPLE 2 ---
    print("=" * 88 +"\n")
    clear_logs()
    record_entry("2026-102", "Maria Santos")
    record_entry("2026-102", "Maria Santos")  # Should fail
    display_logs()

    # --- EXAMPLE 3 ---
    print("=" * 88 +"\n")
    clear_logs()
    record_exit("2026-103")  # Should fail
    display_logs()

if __name__ == "__main__":
    EntryExitLogger()
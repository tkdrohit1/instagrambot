import sqlite3

def main():
    conn = sqlite3.connect("bot_database.sqlite")
    cursor = conn.cursor()
    
    # Delete all rows from today (May 27th) to bypass cooldown
    cursor.execute("DELETE FROM processed_content WHERE processed_at >= '2026-05-27 00:00:00'")
    conn.commit()
    print(f"Deleted rows from today: {cursor.rowcount}")
    
    cursor.execute("SELECT id, title, processed_at FROM processed_content ORDER BY processed_at DESC LIMIT 5")
    rows = cursor.fetchall()
    print("After complete cleanup of today, last 5 posts:")
    for r in rows:
        print(r)
        
    conn.close()

if __name__ == '__main__':
    main()

import csv
import os
import shutil

def reorder():
    csv_file = "content_calendar.csv"
    if not os.path.exists(csv_file):
        print("Calendar not found.")
        return
        
    headers = [
        "post_id", "category", "mode", "topic", "title", "subtitle", 
        "badge", "ingredients", "steps", "caption", "image_paths", 
        "status", "scheduled_date"
    ]
    
    posted_rows = []
    bridal_rows = []
    other_pending_rows = []
    
    with open(csv_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            post_id = row.get("post_id", "")
            status = row.get("status", "")
            
            if status == "posted":
                posted_rows.append(row)
            elif post_id.startswith("bridal_diaries_"):
                # Sort them in a specific order: emergency_kit first, then glow_facial, then sixty_sec_ctm
                bridal_rows.append(row)
            else:
                other_pending_rows.append(row)
                
    # Sort bridal rows to ensure correct series progression:
    # 1. emergency_kit
    # 2. glow_facial
    # 3. sixty_sec_ctm
    order_map = {
        "bridal_diaries_emergency_kit": 1,
        "bridal_diaries_glow_facial": 2,
        "bridal_diaries_sixty_sec_ctm": 3
    }
    bridal_rows.sort(key=lambda r: order_map.get(r.get("post_id"), 99))
    
    reordered_rows = posted_rows + bridal_rows + other_pending_rows
    
    # Write back to CSV
    temp_path = csv_file + ".tmp"
    with open(temp_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(reordered_rows)
        
    shutil.move(temp_path, csv_file)
    print(f"Successfully reordered {len(reordered_rows)} rows! Bridal Diaries series is now at the head of the queue.")

if __name__ == "__main__":
    reorder()

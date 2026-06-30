import random
import time
import database

# Curated Aesthetic Topic Bank
TOPICS = [
    "Skincare",
    "Haircare",
    "Daily Habits",
    "Makeup",
    "Nails",
    "Hairstyle",
    "Aesthetic Look",
    "Bodycare",
    "Fragrance Layering",
    "Mindful Wellness",
    "Self-Care Rituals"
]

def get_next_topic_job(mode="carousel"):
    """
    Selects the next best aesthetic topic and format based on the posting history in the database.
    Guarantees active variety and prevents repetitive topics.
    
    Modes:
      - 'carousel': mapped to 'Routines' or 'Goal Steps'
      - 'infographic': mapped to 'Benefits' or 'Healthy Habits'
    """
    database.init_db()
    
    # 1. Fetch recent topics from DB to avoid repetition
    recent_topics = database.get_recent_topics(limit=5)
    print(f"Recently posted topics: {recent_topics}")
    
    # 2. Filter available topics
    available_topics = [t for t in TOPICS if t not in recent_topics]
    if not available_topics:
        # Fallback to all topics if everything has been posted recently
        available_topics = TOPICS
        
    selected_topic = random.choice(available_topics)
    
    # 3. Determine specific format based on mode
    if mode == "carousel":
        selected_format = random.choice([
            "Routines", 
            "Steps to achieve this goal", 
            "This or That", 
            "Myth vs Fact", 
            "Sunday Reset Checklist"
        ])
    else: # infographic
        selected_format = random.choice([
            "List of benefits", 
            "List of healthy habits",
            "DIY Beauty Recipe"
        ])
        
    print(f"Dynamic Variety Selector: Selected Topic = '{selected_topic}', Format = '{selected_format}'")
    
    # Generate unique ID and metadata for processing
    timestamp_str = time.strftime("%Y%m%d_%H%M%S")
    unique_id = f"job_{selected_topic.lower().replace(' ', '_')}_{selected_format.lower().replace(' ', '_')}_{timestamp_str}"
    
    title = f"{selected_topic} - {selected_format}"
    
    return {
        "id": unique_id,
        "title": title,
        "topic": selected_topic,
        "format": selected_format,
        "mode": mode,
        "source": "Category Variety Engine"
    }

def get_trending_post():
    """
    Legacy wrapper for main.py compatibility.
    """
    return get_next_topic_job(mode="carousel")

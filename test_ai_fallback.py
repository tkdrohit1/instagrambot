import sys
import ai_engine

def test():
    print("Testing process_content_for_carousel...")
    job_data = {
        "id": "test_id",
        "title": "Haircare - List of benefits",
        "topic": "Haircare",
        "format": "List of benefits"
    }
    res = ai_engine.process_content_for_carousel(job_data, mode="infographic")
    print(f"Result returned: {res is not None}")

if __name__ == '__main__':
    test()

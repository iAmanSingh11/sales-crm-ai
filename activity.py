import json
import os
from datetime import datetime

ACTIVITY_FILE = "activity.json"

def log_activity(action, lead_name, company):
    activities = load_activities()
    activities.insert(0, {  # insert at top so newest is first
        "action": action,
        "lead": lead_name,
        "company": company,
        "time": datetime.now().strftime("%d %b %Y, %I:%M %p")
    })
    activities = activities[:50]  # keep only last 50 logs
    with open(ACTIVITY_FILE, "w") as f:
        json.dump(activities, f, indent=2)

def load_activities():
    if not os.path.exists(ACTIVITY_FILE):
        return []
    with open(ACTIVITY_FILE, "r") as f:
        return json.load(f)
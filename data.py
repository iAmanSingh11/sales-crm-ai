# data.py
import json
import os

LEADS_FILE = "leads.json"

def load_leads():
    if not os.path.exists(LEADS_FILE):
        return []
    with open(LEADS_FILE, "r") as f:
        return json.load(f)

def save_leads(leads):
    with open(LEADS_FILE, "w") as f:
        json.dump(leads, f, indent=2)

def add_lead(name, company, email, phone, notes, stage, tag):
    leads = load_leads()
    from datetime import datetime
    new_lead = {
        "id": len(leads) + 1,
        "name": name,
        "company": company,
        "email": email,
        "phone": phone,
        "notes": notes,
        "stage": stage,
        "tag": tag,
        "created_at": datetime.now().strftime("%d %b %Y, %I:%M %p")
    }
    leads.append(new_lead)
    save_leads(leads)
    return new_lead

def delete_lead(lead_id):
    leads = load_leads()
    leads = [l for l in leads if l["id"] != lead_id]
    save_leads(leads)
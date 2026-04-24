# ai_helper.py
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask_ai(prompt):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def get_lead_insight(name, company, stage, notes):
    prompt = f"""
    You are a CRM AI assistant. Analyse this sales lead.

    Name: {name}
    Company: {company}
    Stage: {stage}
    Notes: {notes}

    Give a response in this exact format:
    SUMMARY: (2 sentences about the lead situation)
    NEXT ACTION: (one specific thing the salesperson should do next)
    SENTIMENT: (one word only: Interested / Neutral / Unlikely)
    REASON: (one sentence explaining the sentiment)
    """
    return ask_ai(prompt)

def get_lead_score(name, company, stage, notes):
    prompt = f"""
    You are a CRM AI assistant. Score this sales lead from 1 to 10.

    Name: {name}
    Company: {company}
    Stage: {stage}
    Notes: {notes}

    Return ONLY this format, nothing else:
    SCORE: (number 1-10)
    REASON: (one sentence explaining the score)
    """
    return ask_ai(prompt)

def generate_followup_email(name, company, notes):
    prompt = f"""
    Write a short, professional, warm sales follow-up email.

    Lead name: {name}
    Company: {company}
    Context: {notes}

    Include:
    - Subject line
    - Greeting
    - 2-3 short paragraphs
    - Sign-off (from: Sales Team)

    Keep it genuine, not robotic.
    """
    return ask_ai(prompt)
import fitz
import spacy
import re
import requests
import os
from dotenv import load_dotenv

load_dotenv()
nlp = spacy.load("en_core_web_sm")

SKILLS_DB = [
    "python", "java", "javascript", "sql", "mysql",
    "mongodb", "react", "nodejs", "html", "css", "machine learning",
    "tensorflow", "scikit-learn", "pandas", "numpy", "power bi",
    "excel", "git", "docker", "aws", "azure", "linux", "django", "flask",
    "data analysis", "nlp", "streamlit", "r", "hadoop"
]

def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extract_skills(text):
    text_lower = text.lower()
    found_skills = [skill for skill in SKILLS_DB if skill in text_lower]
    return list(set(found_skills))

def calculate_ats_score(text, skills_found):
    score = 0
    score += min(len(skills_found) * 4, 40)
    sections = ["experience", "education", "projects", "skills", "objective", "summary"]
    for section in sections:
        if section in text.lower():
            score += 5
    if re.search(r'\b[\w.-]+@[\w.-]+\.\w+\b', text):
        score += 10
    if re.search(r'\b\d{10}\b', text):
        score += 10
    word_count = len(text.split())
    if 300 <= word_count <= 800:
        score += 10
    elif word_count > 200:
        score += 5
    return min(score, 100)

def get_ai_feedback(resume_text, skills_found, ats_score):
    try:
        key = os.getenv("OPENROUTER_API_KEY")
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "google/gemma-4-31b-it:free",
            "messages": [{"role": "user", "content": f"Analyze resume. ATS: {ats_score}. Skills: {skills_found}. Text: {resume_text[:1000]}"}]
        }
        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"ATS Score: {ats_score}/100. Skills found: {', '.join(skills_found)}"

def analyze_resume(pdf_path):
    text = extract_text_from_pdf(pdf_path)
    skills_found = extract_skills(text)
    ats_score = calculate_ats_score(text, skills_found)
    feedback = get_ai_feedback(text, skills_found, ats_score)
    return {"text": text, "skills_found": skills_found, "ats_score": ats_score, "feedback": feedback}

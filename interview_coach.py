import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_KEY}",
    "Content-Type": "application/json"
}
MODEL = "google/gemma-4-31b-it:free"

def call_ai(prompt):
    try:
        payload = {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}]
        }
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=HEADERS,
            json=payload
        )
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return None

def generate_interview_questions(job_role, difficulty="Medium", num_questions=5):
    prompt = f"""Generate {num_questions} interview questions for: {job_role}
Difficulty: {difficulty}

Return ONLY a JSON array like this (no extra text, no markdown):
[
    {{
        "id": 1,
        "question": "question here",
        "type": "Technical/HR/Behavioral",
        "expected_keywords": ["keyword1", "keyword2"]
    }}
]"""
    
    text = call_ai(prompt)
    try:
        if "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
            if text.startswith("json"):
                text = text[4:].strip()
        return json.loads(text)
    except:
        return [
            {"id": 1, "question": f"Tell me about yourself and why you want to be a {job_role}?", "type": "HR", "expected_keywords": []},
            {"id": 2, "question": f"What are your key technical skills relevant to {job_role}?", "type": "Technical", "expected_keywords": []},
            {"id": 3, "question": "Describe a challenging project you worked on.", "type": "Behavioral", "expected_keywords": []},
            {"id": 4, "question": "Where do you see yourself in 5 years?", "type": "HR", "expected_keywords": []},
            {"id": 5, "question": "What are your strengths and weaknesses?", "type": "HR", "expected_keywords": []}
        ][:num_questions]

def evaluate_answer(question, answer, job_role):
    prompt = f"""Job Role: {job_role}
Question: {question}
Candidate's Answer: {answer}

Evaluate and return ONLY JSON (no extra text, no markdown):
{{
    "score": <number 1-10>,
    "strengths": ["point1", "point2"],
    "improvements": ["point1", "point2"],
    "ideal_answer_hints": "brief hint",
    "verdict": "Excellent/Good/Average/Poor"
}}"""
    
    text = call_ai(prompt)
    try:
        if "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
            if text.startswith("json"):
                text = text[4:].strip()
        return json.loads(text)
    except:
        return {
            "score": 5,
            "strengths": ["Answer provided"],
            "improvements": ["Be more specific", "Use examples"],
            "ideal_answer_hints": "Include specific examples and metrics",
            "verdict": "Average"
        }

def generate_final_feedback(job_role, all_evaluations):
    avg_score = sum(e["score"] for e in all_evaluations) / len(all_evaluations)
    prompt = f"""Candidate appeared for: {job_role} interview
Average Score: {avg_score:.1f}/10
Individual scores: {[e['score'] for e in all_evaluations]}

Give final interview performance summary:

**Overall Performance:** (1 line)

**Key Strengths:**
- (2-3 points)

**Areas to Improve:**
- (2-3 points)

**Interview Readiness:** Ready/Almost Ready/Needs More Preparation

**Next Steps:**
- (2 actionable steps)"""
    
    feedback = call_ai(prompt)
    if not feedback:
        feedback = "Interview complete! Keep practicing to improve your scores."
    return feedback, round(avg_score * 10)
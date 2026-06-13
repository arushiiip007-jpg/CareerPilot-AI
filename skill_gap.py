import requests
import os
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
        return "AI temporarily unavailable. Please try again."

JOB_ROLES = {
    "Data Scientist": [
        "python", "machine learning", "deep learning", "pandas", "numpy",
        "scikit-learn", "tensorflow", "sql", "statistics", "data analysis",
        "matplotlib", "tableau", "r", "nlp"
    ],
    "Web Developer": [
        "html", "css", "javascript", "react", "nodejs", "git",
        "mongodb", "sql", "docker", "rest api", "typescript"
    ],
    "Android Developer": [
        "java", "kotlin", "android studio", "xml", "firebase",
        "rest api", "git", "sqlite", "mvvm"
    ],
    "DevOps Engineer": [
        "linux", "docker", "kubernetes", "aws", "azure", "git",
        "jenkins", "ansible", "terraform", "python", "bash"
    ],
    "Machine Learning Engineer": [
        "python", "machine learning", "deep learning", "tensorflow", "pytorch",
        "scikit-learn", "pandas", "numpy", "mlops", "docker", "sql", "nlp"
    ],
    "Backend Developer": [
        "python", "java", "sql", "postgresql", "mongodb", "docker",
        "rest api", "django", "flask", "git", "redis"
    ],
    "Data Analyst": [
        "sql", "excel", "python", "pandas", "power bi", "tableau",
        "data analysis", "statistics", "numpy", "matplotlib"
    ],
    "Cloud Engineer": [
        "aws", "azure", "docker", "kubernetes", "linux", "python",
        "terraform", "networking", "git", "bash"
    ]
}

def get_skill_gap(user_skills, job_role):
    required_skills = JOB_ROLES.get(job_role, [])
    user_skills_lower = [s.lower() for s in user_skills]
    matched = [s for s in required_skills if s in user_skills_lower]
    missing = [s for s in required_skills if s not in user_skills_lower]
    match_percent = round((len(matched) / len(required_skills)) * 100) if required_skills else 0
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_percent": match_percent,
        "required_skills": required_skills
    }

def get_learning_roadmap(job_role, missing_skills):
    prompt = f"""Create a learning roadmap for someone targeting: {job_role}
Skills they need to learn: {', '.join(missing_skills[:8])}

Give a week-by-week plan in this format:

**Week 1-2: Foundation**
- Skill: Resource/Course name (free preferred)

**Week 3-4: Core Skills**
- Skill: Resource/Course name

**Week 5-6: Advanced + Projects**
- Skill: Resource/Course name

**Recommended Projects:**
- (2-3 project ideas)

Keep it practical and beginner friendly."""
    return call_ai(prompt)

def get_all_job_roles():
    return list(JOB_ROLES.keys())
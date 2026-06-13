import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pickle
import os

def create_training_data():
    """Synthetic training data for placement readiness prediction"""
    np.random.seed(42)
    n = 500
    
    data = {
        "ats_score": np.random.randint(20, 100, n),
        "skills_count": np.random.randint(1, 20, n),
        "projects_count": np.random.randint(0, 8, n),
        "internships": np.random.randint(0, 3, n),
        "cgpa": np.round(np.random.uniform(5.0, 10.0, n), 1),
        "certifications": np.random.randint(0, 6, n),
        "github_projects": np.random.randint(0, 10, n),
        "communication_score": np.random.randint(1, 10, n),
    }
    
    df = pd.DataFrame(data)
    
    # Label: 1 = Ready, 0 = Not Ready
    df["placement_ready"] = (
        (df["ats_score"] >= 60) &
        (df["skills_count"] >= 6) &
        (df["cgpa"] >= 6.5) &
        (df["projects_count"] >= 2)
    ).astype(int)
    
    return df

def train_model():
    df = create_training_data()
    
    features = ["ats_score", "skills_count", "projects_count", 
                "internships", "cgpa", "certifications", 
                "github_projects", "communication_score"]
    
    X = df[features]
    y = df["placement_ready"]
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    with open("placement_model.pkl", "wb") as f:
        pickle.dump(model, f)
    
    return model

def load_model():
    if os.path.exists("placement_model.pkl"):
        with open("placement_model.pkl", "rb") as f:
            return pickle.load(f)
    else:
        return train_model()

def predict_placement_readiness(ats_score, skills_count, projects_count,
                                 internships, cgpa, certifications,
                                 github_projects, communication_score):
    model = load_model()
    
    features = np.array([[ats_score, skills_count, projects_count,
                          internships, cgpa, certifications,
                          github_projects, communication_score]])
    
    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]
    
    readiness_score = round(probability[1] * 100, 1)
    
    # Risk analysis
    risks = []
    suggestions = []
    
    if ats_score < 60:
        risks.append("Low ATS Score")
        suggestions.append("Improve your resume with more keywords and proper formatting")
    if skills_count < 6:
        risks.append("Limited Technical Skills")
        suggestions.append("Learn at least 6-8 relevant technical skills for your target role")
    if projects_count < 2:
        risks.append("Insufficient Projects")
        suggestions.append("Build 2-3 strong projects and upload them on GitHub")
    if cgpa < 6.5:
        risks.append("Low CGPA")
        suggestions.append("Focus on academics and aim for CGPA above 6.5")
    if internships == 0:
        risks.append("No Internship Experience")
        suggestions.append("Apply for internships on Internshala or LinkedIn")
    if certifications == 0:
        risks.append("No Certifications")
        suggestions.append("Complete free certifications on Coursera, Google, or Microsoft")
    
    return {
        "prediction": "Ready" if prediction == 1 else "Not Ready",
        "readiness_score": readiness_score,
        "risks": risks,
        "suggestions": suggestions,
        "probability": probability
    }
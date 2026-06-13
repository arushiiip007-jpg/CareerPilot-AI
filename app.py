import streamlit as st
import os
import json
import tempfile
from dotenv import load_dotenv
from database import create_tables, register_user, login_user, save_resume_analysis, get_user_analyses, save_interview_session, get_interview_history
from resume_analyzer import analyze_resume
from skill_gap import get_skill_gap, get_learning_roadmap, get_all_job_roles
from predictor import predict_placement_readiness
from interview_coach import generate_interview_questions, evaluate_answer, generate_final_feedback
from utils import create_ats_gauge, create_skills_chart, create_readiness_bar, create_interview_score_chart, get_score_color, format_skills_display
from voice_assistant import show_voice_assistant
from report_generator import generate_career_report
load_dotenv()
create_tables()

# ─── Page Config ───────────────────────────────────────────
st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a1a2e, #16213e, #0f3460);
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: #e94560;
        font-size: 3rem;
        margin: 0;
    }
    .main-header p {
        color: #a8b2d8;
        font-size: 1.1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #e94560;
        margin: 0.5rem 0;
    }
    .stButton>button {
        background: linear-gradient(135deg, #e94560, #0f3460);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        width: 100%;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #0f3460, #e94560);
        transform: translateY(-2px);
    }
    .skill-tag {
        background: #0f3460;
        color: #e94560;
        padding: 4px 12px;
        border-radius: 20px;
        margin: 3px;
        display: inline-block;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# ─── Session State ─────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "interview_questions" not in st.session_state:
    st.session_state.interview_questions = []
if "current_question" not in st.session_state:
    st.session_state.current_question = 0
if "evaluations" not in st.session_state:
    st.session_state.evaluations = []
if "interview_complete" not in st.session_state:
    st.session_state.interview_complete = False

# ─── Auth Pages ────────────────────────────────────────────
def show_auth():
    st.markdown("""
    <div class="main-header">
        <h1>🚀 CareerPilot AI</h1>
        <p>Your Intelligent Placement Readiness & Career Guidance Platform</p>
    </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])
    
    with tab1:
        st.subheader("Welcome Back!")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            if email and password:
                user = login_user(email, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.success(f"Welcome back, {user[1]}! 🎉")
                    st.rerun()
                else:
                    st.error("Invalid credentials!")
            else:
                st.warning("Please fill all fields!")
    
    with tab2:
        st.subheader("Create Account")
        name = st.text_input("Full Name", key="reg_name")
        email = st.text_input("Email", key="reg_email")
        password = st.text_input("Password", type="password", key="reg_pass")
        confirm = st.text_input("Confirm Password", type="password", key="reg_confirm")
        if st.button("Register"):
            if name and email and password and confirm:
                if password != confirm:
                    st.error("Passwords don't match!")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters!")
                else:
                    if register_user(name, email, password):
                        st.success("Account created! Please login. ✅")
                    else:
                        st.error("Email already exists!")
            else:
                st.warning("Please fill all fields!")

# ─── Resume Analyzer ───────────────────────────────────────
def show_resume_analyzer():
    st.header("📄 AI Resume Analyzer")
    st.write("Upload your resume and get instant ATS score + AI feedback!")
    
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    
    if uploaded_file:
        if st.button("🔍 Analyze Resume"):
            with st.spinner("Analyzing your resume with AI..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name
                
                result = analyze_resume(tmp_path)
                os.unlink(tmp_path)
                
                save_resume_analysis(
                    st.session_state.user[0],
                    uploaded_file.name,
                    result["ats_score"],
                    result["feedback"],
                    ", ".join(result["skills_found"])
                )
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.plotly_chart(create_ats_gauge(result["ats_score"]), use_container_width=True)
                
                score = result["ats_score"]
                color = get_score_color(score)
                if score >= 80:
                    st.success(f"{color} Excellent! Your resume is ATS optimized.")
                elif score >= 60:
                    st.warning(f"{color} Good, but can be improved.")
                else:
                    st.error(f"{color} Needs significant improvement.")
            
            with col2:
                st.subheader("🛠️ Skills Detected")
                if result["skills_found"]:
                    skills_html = "".join([f'<span class="skill-tag">{s}</span>' for s in result["skills_found"]])
                    st.markdown(skills_html, unsafe_allow_html=True)
                else:
                    st.warning("No technical skills detected!")
            
            st.subheader("🤖 AI Feedback")
            st.markdown(result["feedback"])

# ─── Skill Gap Analyzer ────────────────────────────────────
def show_skill_gap():
    st.header("🎯 Skill Gap Analyzer")
    
    col1, col2 = st.columns(2)
    
    with col1:
        job_role = st.selectbox("Select Target Job Role", get_all_job_roles())
    
    with col2:
        user_skills_input = st.text_area(
            "Enter Your Skills (comma separated)",
            placeholder="python, machine learning, sql, pandas..."
        )
    
    if st.button("🔍 Analyze Skill Gap"):
        if user_skills_input:
            user_skills = [s.strip() for s in user_skills_input.split(",")]
            
            with st.spinner("Analyzing skill gap..."):
                result = get_skill_gap(user_skills, job_role)
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Match %", f"{result['match_percent']}%")
            col2.metric("Matched Skills", len(result['matched_skills']))
            col3.metric("Missing Skills", len(result['missing_skills']))
            
            st.plotly_chart(create_skills_chart(result['matched_skills'], result['missing_skills']), use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("✅ Skills You Have")
                if result['matched_skills']:
                    for s in result['matched_skills']:
                        st.success(f"✓ {s}")
                else:
                    st.warning("No matching skills found!")
            
            with col2:
                st.subheader("❌ Skills to Learn")
                if result['missing_skills']:
                    for s in result['missing_skills']:
                        st.error(f"✗ {s}")
            
            if result['missing_skills']:
                st.subheader("🗺️ Personalized Learning Roadmap")
                with st.spinner("Generating roadmap with AI..."):
                    roadmap = get_learning_roadmap(job_role, result['missing_skills'])
                st.markdown(roadmap)
        else:
            st.warning("Please enter your skills!")

# ─── Placement Predictor ───────────────────────────────────
def show_predictor():
    st.header("📊 Placement Readiness Predictor")
    st.write("Fill in your details to predict your placement readiness!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        ats_score = st.slider("ATS Score (from Resume Analyzer)", 0, 100, 60)
        skills_count = st.number_input("Number of Technical Skills", 0, 30, 5)
        projects_count = st.number_input("Number of Projects", 0, 20, 2)
        cgpa = st.number_input("CGPA", 0.0, 10.0, 7.0, step=0.1)
    
    with col2:
        internships = st.number_input("Internships Done", 0, 10, 0)
        certifications = st.number_input("Certifications", 0, 20, 1)
        github_projects = st.number_input("GitHub Projects", 0, 50, 3)
        communication_score = st.slider("Communication Skills (1-10)", 1, 10, 6)
    
    if st.button("🎯 Predict Placement Readiness"):
        with st.spinner("Predicting..."):
            result = predict_placement_readiness(
                ats_score, skills_count, projects_count,
                internships, cgpa, certifications,
                github_projects, communication_score
            )
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(create_readiness_bar(result['readiness_score']), use_container_width=True)
            
            if result['prediction'] == "Ready":
                st.success(f"🎉 You are PLACEMENT READY! Score: {result['readiness_score']}%")
            else:
                st.error(f"⚠️ Not Ready Yet. Score: {result['readiness_score']}%")
        
        with col2:
            if result['risks']:
                st.subheader("⚠️ Risk Factors")
                for risk in result['risks']:
                    st.error(f"• {risk}")
            
            if result['suggestions']:
                st.subheader("💡 Suggestions")
                for suggestion in result['suggestions']:
                    st.info(f"• {suggestion}")

# ─── Interview Coach ───────────────────────────────────────
def show_interview_coach():
    st.header("🎤 AI Interview Coach")
    
    if not st.session_state.interview_questions:
        col1, col2, col3 = st.columns(3)
        with col1:
            job_role = st.selectbox("Job Role", get_all_job_roles())
        with col2:
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
        with col3:
            num_questions = st.selectbox("Questions", [3, 5, 7, 10])
        
        if st.button("🚀 Start Interview"):
            with st.spinner("Generating questions..."):
                questions = generate_interview_questions(job_role, difficulty, num_questions)
                st.session_state.interview_questions = questions
                st.session_state.current_question = 0
                st.session_state.evaluations = []
                st.session_state.interview_complete = False
                st.session_state.interview_role = job_role
                st.rerun()
    
    elif not st.session_state.interview_complete:
        questions = st.session_state.interview_questions
        current = st.session_state.current_question
        
        st.progress((current) / len(questions))
        st.write(f"Question {current + 1} of {len(questions)}")
        
        q = questions[current]
        st.subheader(f"❓ {q['question']}")
        st.caption(f"Type: {q['type']}")
        
        answer = st.text_area("Your Answer", height=150, key=f"answer_{current}")
        
        if st.button("Submit Answer ➡️"):
            if answer.strip():
                with st.spinner("Evaluating your answer..."):
                    evaluation = evaluate_answer(q['question'], answer, st.session_state.interview_role)
                    st.session_state.evaluations.append(evaluation)
                
                verdict_color = {
                    "Excellent": "success",
                    "Good": "success", 
                    "Average": "warning",
                    "Poor": "error"
                }
                
                getattr(st, verdict_color.get(evaluation['verdict'], 'info'))(
                    f"Score: {evaluation['score']}/10 — {evaluation['verdict']}"
                )
                
                if current + 1 >= len(questions):
                    st.session_state.interview_complete = True
                else:
                    st.session_state.current_question += 1
                st.rerun()
            else:
                st.warning("Please write an answer!")
    
    else:
        st.success("🎉 Interview Complete!")
        
        scores = [e['score'] for e in st.session_state.evaluations]
        st.plotly_chart(create_interview_score_chart(scores), use_container_width=True)
        
        with st.spinner("Generating final feedback..."):
            feedback, final_score = generate_final_feedback(
                st.session_state.interview_role,
                st.session_state.evaluations
            )
        
        st.metric("Final Interview Score", f"{final_score}/100")
        st.markdown(feedback)
        
        save_interview_session(
            st.session_state.user[0],
            st.session_state.interview_role,
            str([q['question'] for q in st.session_state.interview_questions]),
            str([]),
            feedback,
            final_score
        )
        
        if st.button("🔄 Start New Interview"):
            st.session_state.interview_questions = []
            st.session_state.interview_complete = False
            st.rerun()

# ─── Dashboard ─────────────────────────────────────────────
def show_dashboard():
    st.header("📈 Analytics Dashboard")
    
    user_id = st.session_state.user[0]
    analyses = get_user_analyses(user_id)
    interviews = get_interview_history(user_id)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Resumes Analyzed", len(analyses))
    col2.metric("Interviews Taken", len(interviews))
    col3.metric("Welcome!", st.session_state.user[1])
    
    if analyses:
        st.subheader("📄 Resume Analysis History")
        for a in analyses[:5]:
            with st.expander(f"📁 {a[2]} — ATS Score: {a[3]}"):
                st.write(f"**Skills Found:** {a[5]}")
                st.write(f"**Analyzed:** {a[6]}")
    
    if interviews:
        st.subheader("🎤 Interview History")
        for i in interviews[:5]:
            with st.expander(f"💼 {i[2]} — Score: {i[6]}/100"):
                st.write(f"**Date:** {i[7]}")

# ─── Main App ──────────────────────────────────────────────
def main():
    if not st.session_state.logged_in:
        show_auth()
    else:
        with st.sidebar:
            st.markdown(f"### 👋 Hello, {st.session_state.user[1]}!")
            st.markdown("---")
            
            page = st.radio("Navigate", [
                "🏠 Dashboard",
                "📄 Resume Analyzer",
                "🎯 Skill Gap Analyzer",
                "📊 Placement Predictor",
                "🎤 Interview Coach",
                "🔊 Voice Assistant"
            ])
            
            st.markdown("---")
            if st.button("🚪 Logout"):
                st.session_state.logged_in = False
                st.session_state.user = None
                st.rerun()
        
        if page == "🏠 Dashboard":
            show_dashboard()
        elif page == "📄 Resume Analyzer":
            show_resume_analyzer()
        elif page == "🎯 Skill Gap Analyzer":
            show_skill_gap()
        elif page == "📊 Placement Predictor":
            show_predictor()
        elif page == "🎤 Interview Coach":
            show_interview_coach()
        elif page == "🔊 Voice Assistant":
            show_voice_assistant(
                st.session_state.user[1]
            )
    

if __name__ == "__main__":
    main()
import sqlite3
import hashlib
import os

DB_PATH = "careerpilot.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_tables():
    conn = get_connection()
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS resume_analysis (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        filename TEXT,
        ats_score INTEGER,
        feedback TEXT,
        skills_found TEXT,
        analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS interview_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        job_role TEXT,
        questions TEXT,
        answers TEXT,
        feedback TEXT,
        score INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS learning_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        skill TEXT,
        status TEXT DEFAULT 'pending',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()

def register_user(name, email, password):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                  (name, email, hash_password(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(email, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email=? AND password=?",
              (email, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user

def save_resume_analysis(user_id, filename, ats_score, feedback, skills_found):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO resume_analysis (user_id, filename, ats_score, feedback, skills_found)
                 VALUES (?, ?, ?, ?, ?)''',
              (user_id, filename, ats_score, feedback, skills_found))
    conn.commit()
    conn.close()

def get_user_analyses(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM resume_analysis WHERE user_id=? ORDER BY analyzed_at DESC", (user_id,))
    data = c.fetchall()
    conn.close()
    return data

def save_interview_session(user_id, job_role, questions, answers, feedback, score):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''INSERT INTO interview_sessions (user_id, job_role, questions, answers, feedback, score)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (user_id, job_role, questions, answers, feedback, score))
    conn.commit()
    conn.close()

def get_interview_history(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM interview_sessions WHERE user_id=? ORDER BY created_at DESC", (user_id,))
    data = c.fetchall()
    conn.close()
    return data
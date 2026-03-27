import sqlite3
from datetime import datetime

DB_FILE = "fitness.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Users
    c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        age INTEGER,
        gender TEXT,
        height REAL,
        weight REAL,
        activity_level TEXT,
        experience_level TEXT,
        goal TEXT,
        target_weight REAL,
        gym_access TEXT,
        equipment TEXT,
        created_at TEXT
    )
    ''')
    
    # Nutrition Plans
    c.execute('''
    CREATE TABLE IF NOT EXISTS nutrition_plans (
        user_id INTEGER,
        date TEXT,
        calorie_target INTEGER,
        protein_target INTEGER,
        carbs_target INTEGER,
        fat_target INTEGER,
        PRIMARY KEY (user_id, date)
    )
    ''')
    
    # Meals
    c.execute('''
    CREATE TABLE IF NOT EXISTS meals (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        date TEXT,
        description TEXT,
        image_path TEXT,
        calories INTEGER,
        protein INTEGER,
        carbs INTEGER,
        fat INTEGER
    )
    ''')
    
    # Workout Plans – WICHTIG: mit 'date' Spalte
    c.execute('''
    CREATE TABLE IF NOT EXISTS workout_plans (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        day TEXT,
        date TEXT,
        exercises TEXT,
        completed INTEGER DEFAULT 0,
        UNIQUE(user_id, date)
    )
    ''')
    
    # Check-ins für ML
    c.execute('''
    CREATE TABLE IF NOT EXISTS checkins (
        id INTEGER PRIMARY KEY,
        user_id INTEGER,
        date TEXT,
        weight REAL,
        adherence INTEGER,
        feedback TEXT
    )
    ''')
    
    conn.commit()
    conn.close()

init_db()   # Direkt initialisieren
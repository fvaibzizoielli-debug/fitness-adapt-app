import streamlit as st
from datetime import datetime
from database import get_db_connection

# ========================
# PROFILE PAGE
# ========================
st.title("👤 Dein Profil & Ziele")

st.markdown("Fülle deine Daten aus. Die App erstellt dann automatisch deinen Ernährungs- und Trainingsplan.")

# Form for user data
with st.form("profile_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        age = st.number_input("Alter", min_value=14, max_value=80, value=25)
        gender = st.selectbox("Geschlecht", ["Männlich", "Weiblich", "Divers"])
        height = st.number_input("Größe (cm)", min_value=140, max_value=220, value=175)
        weight = st.number_input("Aktuelles Gewicht (kg)", min_value=40, max_value=200, value=75)
    
    with col2:
        activity_level = st.selectbox(
            "Aktivitätslevel",
            ["Sedentär (wenig Bewegung)", "Leicht aktiv", "Moderat aktiv", "Sehr aktiv"]
        )
        experience_level = st.selectbox(
            "Trainingserfahrung",
            ["Anfänger", "Fortgeschritten", "Experte"]
        )
        goal = st.selectbox(
            "Hauptziel",
            ["Fett verlieren", "Muskeln aufbauen", "Gewicht halten"]
        )
        target_weight = st.number_input("Zielgewicht (kg, optional)", min_value=40, max_value=200, value=70)
    
    gym_access = st.selectbox("Hast du Zugang zu einem Gym?", ["Ja", "Nein"])
    equipment = st.selectbox(
        "Verfügbare Ausrüstung",
        ["Keine (nur Körpergewicht)", "Basis (Hanteln, Matte)", "Voll ausgestattet (Gym)"]
    )
    
    submitted = st.form_submit_button("💾 Daten speichern & Pläne generieren")

if submitted:
    conn = get_db_connection()
    c = conn.cursor()
    
    # Save / update user profile
    c.execute('''
        INSERT OR REPLACE INTO users 
        (id, age, gender, height, weight, activity_level, experience_level, goal, target_weight, gym_access, equipment, created_at)
        VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (age, gender, height, weight, activity_level, experience_level, goal, target_weight, gym_access, equipment, datetime.now().strftime("%Y-%m-%d")))
    
    conn.commit()
    conn.close()
    
    st.success("✅ Profil gespeichert! Deine Pläne werden jetzt generiert.")
    st.balloons()
    
    # TODO: We will add plan generation here in the next step
    st.info("Nächster Schritt: Gehe zur Dashboard oder Nutrition Seite.")

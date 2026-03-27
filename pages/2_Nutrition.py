import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import get_db_connection
import os
from ml_adaptation import get_current_weight

st.title("🍽️ Ernährung Tracking")

# User laden
conn = get_db_connection()
user = conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
conn.close()

if not user:
    st.warning("Bitte zuerst dein Profil auf Seite 4 ausfüllen!")
    st.stop()

def calculate_targets():
    current_weight = get_current_weight()
    
    conn = get_db_connection()
    user_data = conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
    conn.close()

    if not user_data:
        return 2000, 150, 200, 60

    # BMR
    if user_data['gender'].lower() in ["männlich", "male"]:
        bmr = 88.362 + (13.397 * current_weight) + (4.799 * user_data['height']) - (5.677 * user_data['age'])
    else:
        bmr = 447.593 + (9.247 * current_weight) + (3.098 * user_data['height']) - (4.330 * user_data['age'])

    activity_map = {
        "Sedentär (wenig Bewegung)": 1.2,
        "Leicht aktiv": 1.375,
        "Moderat aktiv": 1.55,
        "Sehr aktiv": 1.725
    }
    tdee = bmr * activity_map.get(user_data['activity_level'], 1.55)

    goal = user_data['goal']
    if goal == "Fett verlieren":
        cal_target = int(tdee * 0.85)
    elif goal == "Muskeln aufbauen":
        cal_target = int(tdee * 1.1)
    else:
        cal_target = int(tdee)

    protein_target = int(current_weight * 2.0)
    carbs_target = int(cal_target * 0.45 / 4)
    fat_target = int(cal_target * 0.3 / 9)

    return cal_target, protein_target, carbs_target, fat_target

cal_target, prot_target, carb_target, fat_target = calculate_targets()

st.subheader(f"🎯 Heutiges Ziel: **{cal_target} kcal** | Protein: {prot_target}g | KH: {carb_target}g | Fett: {fat_target}g")

# Neue Mahlzeit
st.subheader("Neue Mahlzeit eintragen")
col1, col2 = st.columns([3, 1])

with col1:
    description = st.text_input("Beschreibung der Mahlzeit", placeholder="z.B. Hähnchen mit Reis")
    calories = st.number_input("Kalorien (kcal)", min_value=0, value=500)
    protein = st.number_input("Protein (g)", min_value=0, value=30)
    carbs = st.number_input("Kohlenhydrate (g)", min_value=0, value=50)
    fat = st.number_input("Fett (g)", min_value=0, value=15)

with col2:
    uploaded_file = st.file_uploader("Foto hochladen (optional)", type=["jpg", "jpeg", "png"])
    if uploaded_file:
        os.makedirs("meals", exist_ok=True)
        save_path = f"meals/{uploaded_file.name}"
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.image(uploaded_file, width=250)

if st.button("✅ Mahlzeit speichern", type="primary"):
    if description:
        today = date.today().isoformat()
        image_path = f"meals/{uploaded_file.name}" if uploaded_file else None
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''
            INSERT INTO meals (user_id, date, description, image_path, calories, protein, carbs, fat)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?)
        ''', (today, description, image_path, calories, protein, carbs, fat))
        conn.commit()
        conn.close()
        st.success(f"Mahlzeit '{description}' gespeichert!")
        st.rerun()
    else:
        st.error("Bitte eine Beschreibung eingeben.")

# Heutige Mahlzeiten
st.subheader("Heutige Mahlzeiten")
today_str = date.today().isoformat()
conn = get_db_connection()
meals_today = pd.read_sql_query("""
    SELECT description, calories, protein, carbs, fat, image_path 
    FROM meals WHERE user_id = 1 AND date = ? ORDER BY id DESC
""", conn, params=(today_str,))
conn.close()

if not meals_today.empty:
    st.dataframe(meals_today.drop(columns=['image_path']), use_container_width=True)
    totals = meals_today[['calories','protein','carbs','fat']].sum()
    
    st.write(f"**Gesamt heute:** {totals['calories']} kcal | Protein: {totals['protein']}g | "
             f"KH: {totals['carbs']}g | Fett: {totals['fat']}g")
    
    st.progress(min(totals['calories'] / cal_target, 1.0), text=f"Kalorien: {totals['calories']}/{cal_target}")
    st.progress(min(totals['protein'] / prot_target, 1.0), text=f"Protein: {totals['protein']}/{prot_target}g")
    st.progress(min(totals['carbs'] / carb_target, 1.0), text=f"Kohlenhydrate: {totals['carbs']}/{carb_target}g")
    st.progress(min(totals['fat'] / fat_target, 1.0), text=f"Fett: {totals['fat']}/{fat_target}g")
    
    for _, row in meals_today.iterrows():
        if row['image_path'] and os.path.exists(row['image_path']):
            st.image(row['image_path'], width=300, caption=row['description'])
else:
    st.info("Noch keine Mahlzeiten für heute.")

# Makro-Verlauf
st.subheader("📈 Makro-Verlauf")
period_days = st.selectbox("Zeitraum", [7, 14, 21, 28], format_func=lambda x: f"{x} Tage ({x//7} Wochen)")
start_date = (date.today() - timedelta(days=period_days)).isoformat()

conn = get_db_connection()
history = pd.read_sql_query("""
    SELECT date, SUM(calories) as calories, SUM(protein) as protein,
           SUM(carbs) as carbs, SUM(fat) as fat
    FROM meals WHERE user_id = 1 AND date >= ? GROUP BY date ORDER BY date
""", conn, params=(start_date,))
conn.close()

if not history.empty:
    import plotly.express as px
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(px.bar(history, x="date", y="calories", title="Kalorien pro Tag", color_discrete_sequence=['#00cc66']), use_container_width=True)
        st.plotly_chart(px.bar(history, x="date", y="protein", title="Protein pro Tag", color_discrete_sequence=['#ff9900']), use_container_width=True)
    with col2:
        st.plotly_chart(px.bar(history, x="date", y="carbs", title="Kohlenhydrate pro Tag", color_discrete_sequence=['#3399ff']), use_container_width=True)
        st.plotly_chart(px.bar(history, x="date", y="fat", title="Fett pro Tag", color_discrete_sequence=['#cc33ff']), use_container_width=True)
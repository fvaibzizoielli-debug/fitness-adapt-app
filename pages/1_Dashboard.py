import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_db_connection

st.title("📊 Dashboard - Dein Fortschritt")

conn = get_db_connection()
user = conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
conn.close()

if not user:
    st.warning("Bitte zuerst dein Profil ausfüllen (Seite 4).")
    st.stop()

st.subheader(f"Willkommen zurück! Ziel: {user['goal']}")

# ======================== AKTUELLES GEWICHT (direkt hier berechnet) ========================
conn = get_db_connection()
checkin = conn.execute("""
    SELECT weight FROM checkins 
    WHERE user_id = 1 
    ORDER BY date DESC LIMIT 1
""").fetchone()

if checkin and checkin['weight'] is not None:
    current_weight = float(checkin['weight'])
else:
    current_weight = float(user['weight'])

# ======================== BMR + MAKROS ========================
def calculate_bmr(weight, height, age, gender):
    if gender.lower() in ["männlich", "male"]:
        return 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
    else:
        return 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)

bmr = calculate_bmr(current_weight, user['height'], user['age'], user['gender'])
tdee = bmr * 1.55

if user['goal'] == "Fett verlieren":
    cal_target = int(tdee * 0.85)
elif user['goal'] == "Muskeln aufbauen":
    cal_target = int(tdee * 1.1)
else:
    cal_target = int(tdee)

protein_target = int(current_weight * 2)
carbs_target = int(cal_target * 0.45 / 4)
fat_target = int(cal_target * 0.3 / 9)

st.markdown("### Deine aktuellen Ziele")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Kalorien Ziel", f"{cal_target} kcal")
col2.metric("Protein", f"{protein_target} g")
col3.metric("Kohlenhydrate", f"{carbs_target} g")
col4.metric("Fett", f"{fat_target} g")

# ======================== MASCHINELLES LERNEN ========================
st.subheader("🤖 Maschinelles Lernen - Adaptation Engine")

from ml_adaptation import predict_weight_and_adapt, save_checkin

result, error = predict_weight_and_adapt()

if error:
    st.info(error)
else:
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Aktuelles Gewicht", f"{result['current_weight']} kg")
        st.metric("Vorhergesagt in 4 Wochen", f"{result['predicted_weight_4weeks']} kg")
    with col_b:
        st.metric("Durchschnittliche Adhärenz", f"{result['avg_adherence']}%")
        delta = "negative" if result['weekly_change'] < 0 else None
        st.metric("Wöchentliche Veränderung", f"{result['weekly_change']} kg", delta=delta)

    st.success("**Empfehlungen der Adaptation Engine:**")
    for sug in result.get('suggestions', []):
        st.write(f"→ {sug}")

    if result.get('calorie_adjust', 0) != 0:
        direction = "reduzieren" if result['calorie_adjust'] < 0 else "erhöhen"
        st.info(f"**Kalorienziel automatisch angepasst um {abs(result['calorie_adjust'])} kcal** ({direction})")

    if result.get('intensity') == "harder":
        st.info("**Trainingsplan wurde auf 'Intensiver' gestellt**")
    elif result.get('intensity') == "easier":
        st.info("**Trainingsplan wurde auf 'Leichter' gestellt**")

# ======================== CHECK-IN ========================
st.subheader("📅 Wöchentliches Check-in")
with st.form("checkin_form"):
    weight = st.number_input("Aktuelles Gewicht (kg)", min_value=40.0, max_value=200.0, value=current_weight)
    adherence = st.slider("Adhärenz diese Woche (0-100 %)", 0, 100, 80)
    feedback = st.text_area("Feedback / Kommentar (optional)", placeholder="z.B. Plan zu schwer, alles gut...")
    
    submitted = st.form_submit_button("Check-in speichern")
    
    if submitted:
        from ml_adaptation import save_checkin
        save_checkin(weight, adherence, feedback)
        st.success("✅ Check-in gespeichert!")
        st.rerun()

# Gewichtsverlauf
conn = get_db_connection()
checkins = pd.read_sql_query("SELECT date, weight FROM checkins WHERE user_id=1 ORDER BY date", conn)
conn.close()

if not checkins.empty:
    fig = px.line(checkins, x="date", y="weight", title="Gewichtsverlauf", markers=True)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Noch keine Check-ins vorhanden.")

st.info("Makros werden jetzt direkt mit dem aktuellsten Gewicht berechnet (kein Import mehr für Gewicht).")
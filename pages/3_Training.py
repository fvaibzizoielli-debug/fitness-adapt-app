import streamlit as st
from datetime import date
from database import get_db_connection
from ml_adaptation import get_current_weight

st.title("🏋️ Training")

conn = get_db_connection()
user = conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
conn.close()

if not user:
    st.warning("Bitte zuerst dein Profil ausfüllen (Seite 4).")
    st.stop()

st.subheader(f"Dein Trainingsplan – Ziel: {user['goal']}")

def generate_workout_plan(goal, equipment, gym_access, intensity="normal"):
    if goal == "Fett verlieren":
        focus = "Fettverbrennung & Ausdauer"
    elif goal == "Muskeln aufbauen":
        focus = "Hypertrophie-Training"
    else:
        focus = "Allgemeine Fitness"

    multiplier = 1
    if intensity == "harder":
        multiplier = 1.2
    elif intensity == "easier":
        multiplier = 0.8

    if gym_access == "Nein" or equipment == "Keine (nur Körpergewicht)":
        plan = {
            "Montag": [f"Liegestütze 3x{int(12*multiplier)}", f"Kniebeugen 4x{int(15*multiplier)}", "Plank 3x45s", "Ausfallschritte 3x12 pro Bein"],
            "Dienstag": ["Pause oder leichter Spaziergang"],
            "Mittwoch": ["Rudern mit Handtuch 3x12", "Dips an Stuhl 3x10", "Mountain Climbers 3x30s", "Superman 3x15"],
            "Donnerstag": ["Pause"],
            "Freitag": [f"Liegestütze 3x{int(12*multiplier)}", f"Kniebeugen 4x{int(15*multiplier)}", "Plank 3x60s"],
            "Samstag": ["Aktive Erholung"],
            "Sonntag": ["Ruhetag"]
        }
    else:
        plan = {
            "Montag": ["Bankdrücken 4x8-10", "Schulterdrücken 3x10", "Rudern sitzend 4x10", "Trizeps Extensions 3x12"],
            "Dienstag": ["Kniebeugen 4x8-10", "Rumänisches Kreuzheben 3x10", "Wadenheben 4x15", "Beinbeuger 3x12"],
            "Mittwoch": ["Pause oder leichte Mobility"],
            "Donnerstag": ["Lat-Pull oder Klimmzüge 4x8-10", "Face Pulls 3x12", "Bizeps Curls 3x12"],
            "Freitag": ["Bankdrücken 4x8", "Kniebeugen 4x8", "Rudern 4x10"],
            "Samstag": ["Optional: Cardio"],
            "Sonntag": ["Ruhetag"]
        }
    return plan, focus

# Intensity aus ML holen
conn = get_db_connection()
checkins = conn.execute("SELECT COUNT(*) as cnt FROM checkins WHERE user_id = 1").fetchone()['cnt']
conn.close()

intensity = "normal"
if checkins >= 3:
    from ml_adaptation import predict_weight_and_adapt
    result, _ = predict_weight_and_adapt()
    if result:
        intensity = result.get("intensity", "normal")

workout_plan, focus = generate_workout_plan(user['goal'], user['equipment'], user['gym_access'], intensity)

st.write(f"**Fokus diese Woche:** {focus} (Intensität: **{intensity.capitalize()}**)")

# Heutiger Tag
eng_to_de = {"Monday":"Montag", "Tuesday":"Dienstag", "Wednesday":"Mittwoch", "Thursday":"Donnerstag",
             "Friday":"Freitag", "Saturday":"Samstag", "Sunday":"Sonntag"}
current_day = eng_to_de.get(date.today().strftime("%A"), date.today().strftime("%A"))

st.subheader(f"Heutiger Tag: **{current_day}**")

if current_day in workout_plan and workout_plan[current_day]:
    exercises = workout_plan[current_day]
    if exercises and "Pause" not in exercises[0]:
        st.write("**Heutiges Training:**")
        completed = []
        for i, ex in enumerate(exercises):
            if st.checkbox(ex, key=f"ex_{i}"):
                completed.append(ex)
        
        if st.button("✅ Training als erledigt markieren", type="primary"):
            if completed:
                today_str = date.today().isoformat()
                conn = get_db_connection()
                c = conn.cursor()
                c.execute("""
                    INSERT OR REPLACE INTO workout_plans 
                    (user_id, day, date, exercises, completed) 
                    VALUES (1, ?, ?, ?, 1)
                """, (current_day, today_str, str(exercises)))
                conn.commit()
                conn.close()
                st.success(f"{len(completed)} Übungen als erledigt markiert!")
                st.balloons()
                st.rerun()
    else:
        st.info("Heute ist Ruhetag oder Erholungstag.")

# Wöchentlicher Plan
st.subheader("Wöchentlicher Trainingsplan")
for day, ex_list in workout_plan.items():
    with st.expander(f"📅 {day}", expanded=(day == current_day)):
        if ex_list and "Pause" not in ex_list[0]:
            for ex in ex_list:
                st.write(f"• {ex}")
        else:
            st.write("Ruhetag / Erholung")

st.info("💡 Tipp: Die Intensität des Trainingsplans wird automatisch durch die Adaptation Engine angepasst.")

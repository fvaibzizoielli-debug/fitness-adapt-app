import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime
from database import get_db_connection

def get_checkin_data():
    conn = get_db_connection()
    df = pd.read_sql_query("""
        SELECT date, weight, adherence 
        FROM checkins 
        WHERE user_id = 1 
        ORDER BY date
    """, conn)
    conn.close()
    return df

def get_current_weight():
    """Gibt das aktuellste Gewicht zurück (Check-ins haben Vorrang)"""
    conn = get_db_connection()
    
    checkin = conn.execute("""
        SELECT weight FROM checkins 
        WHERE user_id = 1 
        ORDER BY date DESC LIMIT 1
    """).fetchone()
    
    if checkin:
        conn.close()
        return float(checkin['weight'])
    
    # Fallback: Gewicht aus Profil
    user = conn.execute("SELECT weight FROM users WHERE id = 1").fetchone()
    conn.close()
    
    return float(user['weight']) if user else 75.0

def adapt_plan_and_nutrition(user_goal, current_weight, predicted_weight_4w, avg_adherence):
    suggestions = []
    intensity = "normal"
    calorie_adjust = 0

    weekly_change = (predicted_weight_4w - current_weight) / 4

    if user_goal == "Fett verlieren":
        if weekly_change > 0.2:
            if avg_adherence > 75:
                suggestions.append("Hohe Adhärenz, aber kein Fortschritt → Kalorien reduzieren")
                calorie_adjust = -200
            else:
                suggestions.append("Adhärenz verbessern")
                intensity = "easier"
        elif weekly_change < -0.5:
            suggestions.append("Sehr guter Fortschritt! Training kann intensiviert werden")
            intensity = "harder"
            calorie_adjust = -100

    elif user_goal == "Muskeln aufbauen":
        if weekly_change < -0.3:
            suggestions.append("Zu starker Gewichtsverlust → Kalorien erhöhen")
            calorie_adjust = +250
            intensity = "easier"
        elif weekly_change > 0.4 and avg_adherence > 80:
            suggestions.append("Guter Muskelaufbau → Training kann schwerer werden")
            intensity = "harder"

    if avg_adherence < 60:
        suggestions.append("Niedrige Adhärenz → Trainingsplan vereinfachen")
        intensity = "easier"

    return {
        "intensity": intensity,
        "calorie_adjust": calorie_adjust,
        "suggestions": suggestions
    }

def predict_weight_and_adapt():
    df = get_checkin_data()
    
    if len(df) < 3:
        return None, "Noch nicht genug Check-ins (mindestens 3 benötigt)."

    df['date_num'] = pd.to_datetime(df['date']).map(pd.Timestamp.timestamp).astype(int)

    X = df[['date_num']].to_numpy()
    y = df['weight'].to_numpy()

    model = LinearRegression()
    model.fit(X, y)

    last_timestamp = df['date_num'].max()
    future_timestamps = np.array([last_timestamp + i*7*86400 for i in range(1, 5)])
    future_timestamps = future_timestamps.reshape(-1, 1)

    future_weights = model.predict(future_timestamps)

    predicted_4w = round(future_weights[-1], 1)
    current_weight = round(df['weight'].iloc[-1], 1)
    weekly_change = round((predicted_4w - current_weight) / 4, 2)
    adherence_avg = round(df['adherence'].mean(), 1)

    conn = get_db_connection()
    user = conn.execute("SELECT goal FROM users WHERE id = 1").fetchone()
    conn.close()
    user_goal = user['goal'] if user else "Fett verlieren"

    adaptation = adapt_plan_and_nutrition(user_goal, current_weight, predicted_4w, adherence_avg)

    result = {
        "current_weight": current_weight,
        "predicted_weight_4weeks": predicted_4w,
        "weekly_change": weekly_change,
        "avg_adherence": adherence_avg,
        "intensity": adaptation["intensity"],
        "calorie_adjust": adaptation["calorie_adjust"],
        "suggestions": adaptation["suggestions"]
    }
    
    return result, None

def save_checkin(weight, adherence, feedback):
    conn = get_db_connection()
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    
    c.execute("""
        INSERT OR REPLACE INTO checkins (user_id, date, weight, adherence, feedback)
        VALUES (1, ?, ?, ?, ?)
    """, (today, float(weight), int(adherence), str(feedback)))
    conn.commit()
    conn.close()
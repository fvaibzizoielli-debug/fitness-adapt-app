import streamlit as st
from database import init_db

# App looks nice
st.set_page_config(
    page_title="Fitness Adapt - Dein persönlicher Fitness Coach",
    page_icon="💪",
    layout="wide"
)

# Create database on first run
if 'db_initialized' not in st.session_state:
    init_db()
    st.session_state.db_initialized = True
    st.session_state.user_id = 1

st.sidebar.title("💪 Fitness Adapt")
st.sidebar.markdown("**Dein adaptiver Fitness & Ernährungs-Coach**")

st.title("Willkommen bei Fitness Adapt! 🧠")

st.markdown("""
### Das Problem, das diese App löst (Kriterium 1):
Vielbeschäftigte Menschen wollen **abnehmen** oder **Muskeln aufbauen**, haben aber keine Zeit für einen Personal Trainer.

Diese App gibt dir einen **persönlichen, sich automatisch anpassenden** Plan mit Ernährung und Training.

**Was die App kann:**
- Persönliche Daten eingeben (Profile)
- Ernährung tracken (mit Foto hochladen)
- Training abhaken
- Wöchentliches Check-in
- Schöne Diagramme zeigen
- **Eigenes Maschinelles Lernen** (Lineare Regression), das deinen Gewichtsfortschritt vorhersagt und den Plan anpasst

**Nächster Schritt:** Gehe links in der Sidebar oder oben zu **Profile** und fülle deine Daten aus.
""")

st.success("✅ Die Datenbank ist bereit. Die App läuft!")
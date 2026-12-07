import streamlit as st

import data
from Resume_1 import afficher_onglet1
from Analyse_titres import afficher_onglet2
from ui import entete

# --- Configuration générale ---
st.set_page_config(
    page_title="Marché BRVM",
    page_icon=":material/monitoring:",
    layout="wide",
)

# --- En-tête ---
entete("Marché BRVM", "Performance et liquidité des actions cotées", data.date_dernier_cours())

# --- Paramètres ---
with st.sidebar:
    st.markdown("### Paramètres marché")
    mois = st.select_slider("Période d'analyse", options=[1, 3, 6, 12, 24, 36], value=12,
                            format_func=lambda m: f"{m} mois")
    top_n = st.number_input("Nombre de titres par palmarès", min_value=3, max_value=30, value=10, step=1)

# --- Onglets ---
tab_general, tab_analyse = st.tabs(["Vue d'ensemble", "Analyse d'un titre"])

with tab_general:
    afficher_onglet1(mois=mois, top_n=top_n)

with tab_analyse:
    afficher_onglet2(mois=mois)

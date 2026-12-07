from pathlib import Path

import streamlit as st

# --- Configuration générale de la page ---
st.set_page_config(
    page_title="UCAMWAL",
    page_icon=":material/account_balance:",
    layout="wide"
)

# --- Logo dans la sidebar (fichier local : s'affiche même hors connexion) ---
st.logo(str(Path(__file__).parent / "assets" / "logo.png"), size="large")

# Navigation
page_0 = st.Page("App.py", title="Marché BRVM", icon=":material/monitoring:")
page_1 = st.Page("Saphirpage.py", title="FCP Sapphire", icon=":material/account_balance:")
page_3 = st.Page("DIAMONDpage.py", title="FCP Diamond", icon=":material/account_balance:")

pg = st.navigation({"Marché": [page_0], "Fonds": [page_1, page_3]})
pg.run()
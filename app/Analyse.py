import streamlit as st

from ui import NOM_APPLI, NOMS_FONDS, marque_sidebar, style_global

# --- Configuration générale de la page ---
st.set_page_config(
    page_title=NOM_APPLI,
    page_icon=":material/insights:",
    layout="wide",
)

style_global()
marque_sidebar()

# --- Navigation ---
page_0 = st.Page("App.py", title="Marché BRVM", icon=":material/monitoring:")
page_1 = st.Page("Saphirpage.py", title=NOMS_FONDS["saphir"], icon=":material/account_balance:")
page_3 = st.Page("DIAMONDpage.py", title=NOMS_FONDS["diamond"], icon=":material/account_balance:")

pg = st.navigation({"Marché": [page_0], "Fonds": [page_1, page_3]})
pg.run()

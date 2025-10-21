import streamlit as st
from Resume_1 import afficher_onglet1
from Analyse_titres import afficher_onglet2

# --- Configuration générale ---
st.set_page_config(
    page_title="Analyse des Titres BRVM",
    page_icon="📈",
    layout="wide",
)

# --- En-tête de page ---
st.title("📊 Analyse des Titres BRVM")

st.markdown(
    """
    
    <div style='color: #555; font-size:15px; margin-bottom:1.5rem;'>
        Tableau de bord interactif pour explorer la performance et les indicateurs clés des titres cotés à la <b>BRVM</b>.
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Structure des onglets ---
tab_general, tab_analyse = st.tabs(["🏠 Vue Générale", "📈 Analyse des Titres"])

with tab_general:
    st.subheader("Vue d’ensemble du marché")
    st.divider()
    afficher_onglet1()

with tab_analyse:
    st.subheader("Analyse détaillée des titres")
    st.divider()
    afficher_onglet2()

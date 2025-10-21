import streamlit as st
from Diamond import resume_Oblig_Diamond
from Resume_Diamond import resume_Diamond


# --- Configuration générale de la page ---
st.set_page_config(
    page_title="FCP UNITED CAPITAL DIAMOND",
    page_icon="💎",
    layout="wide",
)

# --- En-tête de la page ---
st.title("💎 FCP UNITED CAPITAL DIAMOND – Gestion de Fonds")
st.markdown(
    """
    <div style='color: #555; font-size: 15px; margin-bottom: 1.5rem;'>
        Tableau de bord interactif pour le suivi et l'analyse du fonds <b>Diamond</b>.<br>
        Consultez la valorisation globale, la performance des actions et des obligations du Fonds.
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Section principale ---
tab_Diamond, tab_obligation = st.tabs(["📈Général", "📈 Obligations"])

with tab_Diamond:
    st.subheader("Vue d'ensemble du fonds Diamond")
    st.divider()
    resume_Diamond()

# --- Section Secondaire  ---
with tab_obligation:
    st.subheader("Analyse du portefeuille obligations")
    st.divider()
    resume_Oblig_Diamond()


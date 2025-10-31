import streamlit as st
from Saphir import resume_saphir
from Sapphir_Action import resume_Action
from Sapphir_Obligation import resume_Obligation
from Simulation import resume_simulation

# --- Configuration générale de la page ---
st.set_page_config(
    page_title="FCP UNITED CAPITAL SAPPHIRE",
    page_icon="💎",
    layout="wide",
)

# --- En-tête ---
st.title("💎 FCP UNITED CAPITAL SAPPHIRE – Gestion de Fonds")

st.markdown(
    """
    <div style='color: #555; font-size: 15px; margin-bottom: 1.5rem;'>
        Tableau de bord interactif pour le suivi et l'analyse du fonds <b>SAPPHIRE</b>.<br>
        Consultez la valorisation globale, la performance des actions et des obligations du Fonds.
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Tabs principaux ---
tab_general, tab_action, tab_obligation, tab_simulation = st.tabs(["📊 Général", "📈 Actions", "💰 Obligations", "🔍 Simulation"])

with tab_general:
    st.subheader("Vue d’ensemble du fonds SAPPHIRE")
    st.divider()
    resume_saphir()

with tab_action:
    st.subheader("Analyse du portefeuille Actions")
    st.divider()
    resume_Action()

with tab_obligation:
    st.subheader("Analyse du portefeuille Obligations")
    st.divider()
    resume_Obligation()


with tab_simulation:
    st.subheader("Simulation du portefeuille Actions")
    st.divider()
    resume_simulation()

import streamlit as st
from Saphir import resume_saphir, parametres_saphir, date_derniers_cours
from Sapphir_Action import resume_Action, load_data
from performance import afficher_performance
from Sapphir_Obligation import resume_Obligation
from Simulation import resume_simulation
from ui import entete

# --- Configuration générale de la page ---
st.set_page_config(
    page_title="FCP United Capital Sapphire",
    page_icon=":material/diamond:",
    layout="wide",
)

# --- En-tête ---
entete(
    "FCP United Capital Sapphire",
    "Suivi de la valorisation et de la performance du fonds",
    date_derniers_cours(),
)

dateC, allocation_cible, tolerance, niveau_confiance = parametres_saphir()

# --- Onglets ---
tab_general, tab_perf, tab_action, tab_obligation, tab_simulation = st.tabs(
    ["Vue générale", "Performance", "Actions", "Obligations", "Simulation"]
)

with tab_general:
    resume_saphir(dateC, allocation_cible, tolerance)

with tab_perf:
    action, secteur, _ = load_data()
    positions = action.merge(secteur[['SYMBOLE', 'SYMBOLES']], on='SYMBOLE', how='left')
    afficher_performance(positions)

with tab_action:
    resume_Action(dateC, niveau_confiance)

with tab_obligation:
    resume_Obligation(dateC)

with tab_simulation:
    st.subheader("Simulation du portefeuille Actions")
    resume_simulation()

import streamlit as st
from Saphir import resume_saphir, parametres_saphir, date_derniers_cours, composition_fonds, FICHIER_SAPHIR
from Sapphir_Action import resume_Action, load_data
from Sapphir_Obligation import resume_Obligation
from performance import afficher_performance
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
fonds = composition_fonds(FICHIER_SAPHIR, dateC)

# --- Onglets ---
tab_general, tab_action, tab_obligation, tab_perf, tab_simulation = st.tabs(
    ["Vue générale", "Actions", "Obligations", "Performance", "Simulation"]
)

with tab_general:
    resume_saphir(dateC, allocation_cible, tolerance)

with tab_action:
    resume_Action(dateC, niveau_confiance, fonds=fonds, cible_actions_pct=allocation_cible["Action"],
                  tolerance=tolerance, cle_fonds="saphir")

with tab_obligation:
    resume_Obligation(dateC, fonds=fonds, cible_oblig_pct=allocation_cible["Obligation"], tolerance=tolerance)

with tab_perf:
    action, secteur, _ = load_data()
    positions = action.merge(secteur[['SYMBOLE', 'SYMBOLES']], on='SYMBOLE', how='left')
    afficher_performance(positions)

with tab_simulation:
    st.subheader("Simulation du portefeuille Actions")
    resume_simulation()

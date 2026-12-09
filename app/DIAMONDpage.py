from pathlib import Path

import streamlit as st
from Saphir import resume_fonds, parametres_fonds, date_derniers_cours, composition_fonds
from Sapphir_Obligation import afficher_obligations
from ui import entete, NOMS_FONDS

NOM = NOMS_FONDS["diamond"]
DATA = Path(__file__).parent / "data"  # chemins indépendants du dossier de lancement

FICHIER_DIAMOND = str(DATA / "Portefeuille DIAMOND 26092025.xlsx")

# --- Configuration générale de la page ---
st.set_page_config(
    page_title=NOM,
    page_icon=":material/account_balance:",
    layout="wide",
)

# --- En-tête ---
entete(
    NOM,
    "Suivi de la valorisation et de la performance du fonds",
    date_derniers_cours(),
)

dateC, allocation_cible, tolerance, _ = parametres_fonds("du fonds", (0.0, 98.0, 2.0), avec_var=False)

# --- Onglets ---
tab_general, tab_obligation = st.tabs(["Vue générale", "Obligations"])

with tab_general:
    resume_fonds(FICHIER_DIAMOND, dateC, allocation_cible, tolerance)

with tab_obligation:
    afficher_obligations(FICHIER_DIAMOND, dateC, cle="diamond", fonds=composition_fonds(FICHIER_DIAMOND, dateC),
                         cible_oblig_pct=allocation_cible["Obligation"], tolerance=tolerance)

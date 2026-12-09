import numpy as np
import pandas as pd
import streamlit as st

from data_saphir import (
    recap_par_secteur, recap_par_secteur_Action, saphir_Action,
    get_Sapphir_poids, get_Sapphir_metrics,
)
from Metrics import stat, VaR_historique, volatilite_portefeuille
from ui import fcfa, millions, pct, en_nombre, barres_h, courbe, titre_section
from conformite import plan_actions

from pathlib import Path

DATA = Path(__file__).parent / "data"  # chemins indépendants du dossier de lancement

JOURS_BOURSE = 252


@st.cache_data(show_spinner="Chargement des données…")
def load_data():
    all_data = pd.read_excel(str(DATA / "Classeur1.xlsx"), sheet_name=None)
    secteur = pd.read_csv(str(DATA / "Actions _BRVM.csv"), sep=';', encoding='latin1')
    cours = pd.read_csv(str(DATA / "data_Action.csv"), sep=';', decimal=',', encoding='latin1')
    return all_data['Action'], secteur, cours


def _risque(titres: pd.DataFrame, cours: pd.DataFrame, niveau_confiance: float):
    """VaR 1 jour (fraction) et volatilité quotidienne d'un ensemble de titres."""
    poids = get_Sapphir_poids(titres)
    rendements = get_Sapphir_metrics(titres, cours)
    return VaR_historique(rendements, poids, niveau_confiance), volatilite_portefeuille(rendements, poids)


def _numerique(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in ['Valorisation', 'Montant initial']:
        df[c] = en_nombre(df[c])
    return df


def _cartes_kpi(valorisation, rendement, var, vol, niveau_confiance, libelle_val="Valorisation"):
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(libelle_val, millions(valorisation), border=True, help=f"Montant exact : {fcfa(valorisation)}")
    k2.metric("Rendement depuis l'achat", pct(rendement * 100, signe=True), border=True)
    k3.metric(f"VaR 1 jour ({niveau_confiance * 100:g} %)", fcfa(valorisation * var), border=True,
              help="Perte maximale sur une journée, dans "
                   f"{niveau_confiance * 100:g} % des cas (méthode historique).")
    k4.metric("Volatilité annualisée", pct(vol * np.sqrt(JOURS_BOURSE) * 100), border=True,
              help=f"Volatilité quotidienne : {pct(vol * 100)}")


def resume_Action(dateC, niveau_confiance=0.95, fonds=None, cible_actions_pct=None, tolerance=1.0,
                  cle_fonds="saphir"):
    action, secteur, cours = load_data()

    titre_action = saphir_Action(cours, secteur, action, dateC)

    # --- Plan d'ajustement par secteur (découle de la vue générale) ---
    if fonds is not None and cible_actions_pct is not None:
        plan_actions(cle_fonds, fonds["actions"], fonds["secteurs_ref"],
                     fonds["actif"] * cible_actions_pct / 100, tolerance)
        st.divider()
        titre_section("Analyse du portefeuille actions")
    secteur_df = _numerique(recap_par_secteur(titre_action))

    # --- Portefeuille actions global ---
    var, vol = _risque(titre_action, cours, niveau_confiance)
    valorisation_totale = titre_action['Valorisation'].astype(float).sum()
    rendement_action = valorisation_totale / titre_action['Montant'].astype(float).sum() - 1

    _cartes_kpi(valorisation_totale, rendement_action, var, vol, niveau_confiance)

    g, d = st.columns(2, gap="large")
    with g:
        titre_section("Allocation par secteur")
        st.plotly_chart(barres_h(secteur_df, 'SECTEUR', 'Allocation (%)', couleur_par_signe=False),
                        width="stretch", key="alloc_secteur")
    with d:
        titre_section("Rendement par secteur depuis l'achat")
        st.plotly_chart(barres_h(secteur_df, 'SECTEUR', 'Rendement (%)'), width="stretch", key="rdt_secteur")

    st.divider()

    # --- Zoom sur un secteur ---
    secteurs = secteur_df.sort_values('Allocation (%)', ascending=False)['SECTEUR'].tolist()
    choix = st.selectbox("Secteur analysé", secteurs, key="secteur_action")
    action_secteur = titre_action[titre_action['SECTEUR'] == choix]

    var_s, vol_s = _risque(action_secteur, cours, niveau_confiance)
    valorisation_secteur = action_secteur['Valorisation'].astype(float).sum()
    rendement_secteur = valorisation_secteur / action_secteur['Montant'].astype(float).sum() - 1
    _cartes_kpi(valorisation_secteur, rendement_secteur, var_s, vol_s, niveau_confiance,
                libelle_val=f"Valorisation {choix}")

    recap = _numerique(recap_par_secteur_Action(action_secteur))
    recap[['Valorisation', 'Montant initial']] = recap[['Valorisation', 'Montant initial']].round(0)

    g, d = st.columns(2, gap="large")
    with g:
        titre_section(f"Rendement par titre – {choix}")
        st.plotly_chart(barres_h(recap, 'Titre', 'Rendement (%)'), width="stretch", key="rdt_titre")
    with d:
        titre_section(f"Poids dans le secteur – {choix}")
        st.plotly_chart(barres_h(recap, 'Titre', 'Allocation (%)', couleur_par_signe=False),
                        width="stretch", key="alloc_titre")

    titre_section("Détail des positions")
    st.dataframe(
        recap.sort_values('Allocation (%)', ascending=False),
        hide_index=True, width="stretch",
        column_config={
            'Valorisation': st.column_config.NumberColumn("Valorisation (FCFA)", format="localized"),
            'Montant initial': st.column_config.NumberColumn("Coût d'acquisition (FCFA)", format="localized"),
            'Allocation (%)': st.column_config.ProgressColumn("Poids", format="%.2f %%", min_value=0, max_value=100),
            'Rendement (%)': st.column_config.NumberColumn("Rendement", format="%+.2f %%"),
        },
    )

    st.divider()

    # --- Analyse d'un titre ---
    titre_section("Analyse d'un titre")
    titres = action_secteur['SYMBOLES'].unique()
    c1, c2, c3, c4, c5 = st.columns([2, 1.2, 1.2, 1, 1])
    titre_choisi = c1.selectbox("Titre", titres, key="titre_action")
    date_debut = c2.date_input("Du", value=pd.Timestamp(2025, 1, 1), format="DD/MM/YYYY", key="debut_titre")
    date_fin = c3.date_input("Au", value=pd.Timestamp(dateC), format="DD/MM/YYYY", key="fin_titre")
    rf = c4.number_input("Taux sans risque", 0.0, 1.0, value=0.065, step=0.005, format="%.3f",
                         key="taux_sans_risque_action")
    seuil = c5.number_input("Seuil journalier", 0.0, 1.0, value=0.05, step=0.005, format="%.3f")

    cours_titre = cours[cours['symbole'] == titre_choisi].copy()
    cours_titre['date'] = pd.to_datetime(cours_titre['date'], dayfirst=True)
    cours_titre = cours_titre.query("@date_debut <= date <= @date_fin").sort_values('date')
    cols = [c for c in cours_titre.columns if c not in ['date', 'symbole']]
    cours_titre[cols] = cours_titre[cols].apply(pd.to_numeric, errors='coerce')

    if len(cours_titre) < 2:
        st.info("Pas assez de cotations sur la période choisie.")
        return

    _, rdt_periode, vol_j, sharpe_j, proba, _ = stat(cours_titre, rf, seuil)

    g, d = st.columns([4, 1], gap="large")
    with g:
        st.plotly_chart(courbe(cours_titre, 'date', 'cloture', titre_choisi), width="stretch", key="cours_titre")
    with d:
        st.metric("Rendement période", pct(rdt_periode * 100, signe=True))
        st.metric("Volatilité annualisée", pct(vol_j * np.sqrt(JOURS_BOURSE) * 100),
                  help=f"Volatilité quotidienne : {pct(vol_j * 100)}")
        st.metric("Ratio de Sharpe annualisé", f"{sharpe_j * np.sqrt(JOURS_BOURSE):.2f}".replace(".", ","),
                  help=f"Sharpe quotidien : {sharpe_j:.3f}".replace(".", ","))
        st.metric(f"Jours > {seuil * 100:g} %", pct(proba * 100),
                  help="Part des séances où la hausse du titre a dépassé le seuil.")

import streamlit as st
import pandas as pd
from datetime import date

from data_saphir import (
    get_allocation,
    recap_par_secteur,
    saphir_Banque,
    saphir_obligation,
    saphir_Action,
    get_actif_sous_gestion
)
from ui import fcfa, millions, pct, en_nombre, donut_allocation
from conformite import decision, phrase_decision

from pathlib import Path

DATA = Path(__file__).parent / "data"  # chemins indépendants du dossier de lancement


FICHIER_SAPHIR = str(DATA / "Classeur1.xlsx")


@st.cache_data(show_spinner="Chargement des données…")
def charger_donnees(fichier: str = FICHIER_SAPHIR):
    """Lit les fichiers une seule fois (mis en cache)."""
    all_data = pd.read_excel(fichier, sheet_name=None)
    secteur = pd.read_csv(str(DATA / "Actions _BRVM.csv"), sep=';', encoding='latin1')
    cours = pd.read_csv(str(DATA / "data_Action.csv"), sep=';', encoding='latin1')
    return all_data, secteur, cours


def date_derniers_cours():
    _, _, cours = charger_donnees()
    return pd.to_datetime(cours['date'], dayfirst=True, errors='coerce').max()


def parametres_fonds(nom: str, cibles=(40.0, 58.0, 2.0), avec_var: bool = True):
    """Paramètres du fonds dans la barre latérale."""
    with st.sidebar:
        st.markdown(f"### Paramètres {nom}")
        dateC = st.date_input("Date d'évaluation", value=date.today(), format="DD/MM/YYYY")
        st.caption("Allocation cible (%)")
        ActionPoids = st.number_input("Actions", min_value=0.0, max_value=100.0, value=cibles[0], step=0.5, format="%.1f")
        obligationPoids = st.number_input("Obligations", min_value=0.0, max_value=100.0, value=cibles[1], step=0.5, format="%.1f")
        liquiditePoids = st.number_input("Liquidités", min_value=0.0, max_value=100.0, value=cibles[2], step=0.5, format="%.1f")

        total = ActionPoids + obligationPoids + liquiditePoids
        if abs(total - 100) > 1e-6:
            st.warning(f"La somme des allocations cibles fait {total:.1f} % au lieu de 100 %.")

        tolerance = st.number_input(
            "Tolérance de conformité (± points)", min_value=0.0, max_value=20.0, value=1.0, step=0.5,
            format="%.1f", help="Écart maximal toléré entre l'allocation actuelle et la cible.",
        )

        niveau_confiance = 0.95
        if avec_var:
            st.caption("Risque")
            niveau_confiance = st.select_slider(
                "Niveau de confiance VaR", options=[0.90, 0.95, 0.975, 0.99], value=0.95,
                format_func=lambda v: f"{v * 100:g} %",
            )

    allocation_cible = {"Action": ActionPoids, "Obligation": obligationPoids, "Liquidité": liquiditePoids}
    return dateC, allocation_cible, tolerance, niveau_confiance


def composition_fonds(fichier, dateC) -> dict:
    """Lignes valorisées et actif total du fonds, pour les plans d'ajustement des onglets."""
    all_data, secteur, cours = charger_donnees(fichier)
    titres = saphir_Action(cours, secteur, all_data['Action'], dateC)
    liquidite = saphir_Banque(all_data['Banque'])
    oblig, _ = saphir_obligation(all_data['Obligations'].fillna(0), dateC)
    return {
        "actions": titres,
        "obligations": oblig,
        "actif": get_actif_sous_gestion(titres, liquidite, oblig),
        "secteurs_ref": secteur['SECTEUR'].dropna().unique().tolist(),
    }


def parametres_saphir():
    return parametres_fonds("du fonds", (40.0, 58.0, 2.0))


def resume_saphir(dateC, allocation_cible, tolerance=1.0):
    resume_fonds(FICHIER_SAPHIR, dateC, allocation_cible, tolerance)


def resume_fonds(fichier, dateC, allocation_cible, tolerance=1.0):
    all_data, secteur, cours = charger_donnees(fichier)
    Action = all_data['Action']
    Banque = all_data['Banque']
    obligation = all_data['Obligations'].fillna(0)

    # --- Calcul des allocations ---
    Titre_Action = saphir_Action(cours, secteur, Action, dateC)
    liquidite = saphir_Banque(Banque)
    Titre_Obligation, df_resume = saphir_obligation(obligation, dateC)

    titres_data = get_allocation(Titre_Action, liquidite, Titre_Obligation, allocation_cible)
    actifs_sous_gestion = get_actif_sous_gestion(Titre_Action, liquidite, Titre_Obligation)

    # --- Performance Action ---
    Secteur = recap_par_secteur(Titre_Action)
    valorisation = en_nombre(Secteur['Valorisation'])
    montant_init = en_nombre(Secteur['Montant initial'])
    performance_action = (valorisation.sum() / montant_init.sum() - 1) * 100 if montant_init.sum() else 0.0
    plus_ou_moins_Action = valorisation.sum() - montant_init.sum()

    # --- Performance Obligation ---
    plus_ou_moins_Obligation = df_resume['Plus_Moins_Value_totale'].values[0]
    performance_obligation = df_resume['Performance_Total_%'].values[0]

    # --- Performance Liquidité ---
    performance_liquidite = 0.0

    # --- Performance globale du fonds ---
    performance_fond = (
        performance_action * (titres_data['Allocation %'][0] / 100) +
        performance_obligation * (titres_data['Allocation %'][1] / 100) +
        performance_liquidite * (titres_data['Allocation %'][2] / 100)
    )
    plus_ou_moins_fond = plus_ou_moins_Action + plus_ou_moins_Obligation

    # --- Indicateurs clés ---
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Actifs sous gestion", millions(actifs_sous_gestion), border=True,
              help=f"Montant exact : {fcfa(actifs_sous_gestion)}")
    k2.metric("Performance du fonds", pct(performance_fond, signe=True),
              delta=fcfa(plus_ou_moins_fond), border=True)
    if valorisation.sum() > 0:
        k3.metric("Performance Actions", pct(performance_action, signe=True),
                  delta=fcfa(plus_ou_moins_Action), border=True)
    else:  # fonds sans actions : on montre la trésorerie à la place
        montant_liq = liquidite['Solde'].sum()
        k3.metric("Liquidités", millions(montant_liq), border=True,
                  help=f"Montant exact : {fcfa(montant_liq)}")
    k4.metric("Performance Obligations", pct(performance_obligation, signe=True),
              delta=fcfa(plus_ou_moins_Obligation), border=True)

    st.write("")

    # --- Allocation ---
    tableau = titres_data.copy()
    tableau['Montant FCAF'] = en_nombre(tableau['Montant FCAF'])
    tableau['Allocation cible %'] = tableau['Actifs'].map(allocation_cible)
    tableau['Écart %'] = tableau['Allocation %'] - tableau['Allocation cible %']
    tableau['Ajustement'] = (actifs_sous_gestion * tableau['Allocation cible %'] / 100
                             - tableau['Montant FCAF']).round(0)
    tableau['Statut'] = [decision(m, e, tolerance, c)
                         for m, e, c in zip(tableau['Ajustement'], tableau['Écart %'], tableau['Actifs'])]
    phrases = [phrase_decision(c, m, e, tolerance)
               for c, m, e in zip(tableau['Actifs'], tableau['Ajustement'], tableau['Écart %'])]
    tableau = tableau.rename(columns={'Actifs': 'Classe', 'Montant FCAF': 'Montant (FCFA)',
                                      'Allocation %': 'Allocation actuelle'})
    colonnes = ['Classe', 'Allocation actuelle', 'Allocation cible %', 'Statut', 'Ajustement']

    g, d = st.columns([2, 3], gap="large")
    with g:
        st.markdown("##### Répartition par classe d'actifs")
        st.plotly_chart(
            donut_allocation(titres_data, 'Actifs', 'Allocation %'),
            width="stretch",
        )
    with d:
        st.markdown("##### Allocation actuelle vs cible")
        st.dataframe(
            tableau[colonnes],
            hide_index=True,
            width="stretch",
            column_config={
                'Allocation actuelle': st.column_config.ProgressColumn(
                    "Actuelle", format="%.2f %%", min_value=0, max_value=100),
                'Allocation cible %': st.column_config.NumberColumn("Cible", format="%.2f %%"),
                'Statut': st.column_config.TextColumn("Décision"),
                'Ajustement': st.column_config.NumberColumn(
                    "Montant (FCFA)", format="localized", help="+ : à acheter / augmenter ; − : à vendre / réduire"),
            },
        )
        st.markdown("  \n".join(f"• {p}" for p in phrases))
        st.caption("Le détail par secteur est dans l'onglet **Actions**, celui des obligations dans **Obligations**.")

import pandas as pd
import streamlit as st

from data_saphir import saphir_obligation
from ui import fcfa, millions, pct, barres_h, titre_section
from conformite import plan_obligations

from pathlib import Path

DATA = Path(__file__).parent / "data"  # chemins indépendants du dossier de lancement


@st.cache_data(show_spinner="Chargement des données…")
def charger_obligations(fichier: str) -> pd.DataFrame:
    all_data = pd.read_excel(fichier, sheet_name=None)
    return all_data.get("Obligations", pd.DataFrame()).dropna(how="all")


def afficher_obligations(fichier: str, dateC, cle: str, fonds=None, cible_oblig_pct=None, tolerance=1.0):
    """Onglet Obligations, commun à tous les fonds."""
    try:
        obligations = charger_obligations(fichier)
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {e}")
        return
    if obligations.empty:
        st.warning("Aucune donnée d'obligation disponible dans le fichier.")
        return

    oblig, df_resume = saphir_obligation(obligations, dateC)
    if oblig.empty:
        st.info("Aucune obligation en portefeuille à cette date (toutes échues).")
        return

    # --- Plan d'ajustement (découle de la vue générale) ---
    if fonds is not None and cible_oblig_pct is not None:
        plan_obligations(oblig, fonds["actif"] * cible_oblig_pct / 100, fonds["actif"], tolerance, cle)
        st.divider()
        titre_section("Analyse du portefeuille obligataire")

    date_eval = pd.to_datetime(dateC)
    oblig = oblig.copy()
    oblig['Maturité résiduelle'] = (oblig['date_echeance'] - date_eval).dt.days / 365.25
    poids = oblig['Valorisation'] / oblig['Valorisation'].sum()
    maturite_moy = (oblig['Maturité résiduelle'] * poids).sum()
    taux_moy = (oblig['Taux'] * poids).sum() * 100

    valo = df_resume['Valorisation_totale'].sum()
    pmv = df_resume['Plus_Moins_Value_totale'].sum()
    perf = df_resume['Performance_Total_%'].iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Valorisation", millions(valo), border=True,
              help=f"Montant exact : {fcfa(valo)} (coupons courus inclus)")
    k2.metric("Performance", pct(perf, signe=True), delta=fcfa(pmv), border=True)
    k3.metric("Coupon moyen pondéré", pct(taux_moy), border=True)
    k4.metric("Maturité résiduelle moyenne", f"{maturite_moy:.1f} ans".replace(".", ","), border=True)

    titre_section("Poids par ligne")
    repartition = (oblig.groupby('Titre', as_index=False)['Valorisation'].sum())
    repartition['Poids (%)'] = repartition['Valorisation'] / repartition['Valorisation'].sum() * 100
    st.plotly_chart(barres_h(repartition, 'Titre', 'Poids (%)', couleur_par_signe=False),
                    width="stretch", key=f"poids_oblig_{cle}")

    titre_section("Détail des positions")
    tableau = oblig[['Titre', 'Quantité', 'CMP', 'Cours', 'Taux', 'date_echeance', 'Maturité résiduelle',
                     'interets_courus', 'Valorisation', 'Plus_Moins_Value', 'Performance_%']].copy()
    tableau['Taux'] = tableau['Taux'] * 100
    for c in ['interets_courus', 'Valorisation', 'Plus_Moins_Value']:
        tableau[c] = tableau[c].round(0)
    st.dataframe(
        tableau, hide_index=True, width="stretch",
        column_config={
            'Quantité': st.column_config.NumberColumn(format="localized"),
            'CMP': st.column_config.NumberColumn("Prix moyen d'achat", format="localized"),
            'Cours': st.column_config.NumberColumn(format="localized"),
            'Taux': st.column_config.NumberColumn("Coupon", format="%.2f %%"),
            'date_echeance': st.column_config.DateColumn("Échéance", format="DD/MM/YYYY"),
            'Maturité résiduelle': st.column_config.NumberColumn("Maturité (ans)", format="%.1f"),
            'interets_courus': st.column_config.NumberColumn("Coupons courus (FCFA)", format="localized"),
            'Valorisation': st.column_config.NumberColumn("Valorisation (FCFA)", format="localized"),
            'Plus_Moins_Value': st.column_config.NumberColumn("Plus/moins-value (FCFA)", format="localized"),
            'Performance_%': st.column_config.NumberColumn("Performance", format="%+.2f %%"),
        },
    )


def resume_Obligation(dateC, fonds=None, cible_oblig_pct=None, tolerance=1.0):
    afficher_obligations(str(DATA / "Classeur1.xlsx"), dateC, cle="saphir", fonds=fonds,
                         cible_oblig_pct=cible_oblig_pct, tolerance=tolerance)

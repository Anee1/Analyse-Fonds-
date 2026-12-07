import pandas as pd
import streamlit as st

import data
from ui import barres_h, fcfa, pct, millions, titre_section


def _synthese_titres(mois: int) -> pd.DataFrame:
    """Une ligne par titre : dernier cours, variation du jour, performance et liquidité sur la période."""
    df = data.get_data_total(mois=mois)
    lignes = []
    for titre, d in df.groupby('symbole'):
        d = d.sort_values('date').dropna(subset=['cloture'])
        if len(d) < 2:
            continue
        lignes.append({
            'Titre': titre,
            'Dernier cours': d['cloture'].iloc[-1],
            'Date': d['date'].iloc[-1],
            'Variation jour (%)': (d['cloture'].iloc[-1] / d['cloture'].iloc[-2] - 1) * 100,
            'Performance période (%)': (d['cloture'].iloc[-1] / d['cloture'].iloc[0] - 1) * 100,
            'Volume échangé': d['volume'].sum(),
            'Valeur échangée (FCFA)': (d['cloture'] * d['volume']).sum(),
        })
    return pd.DataFrame(lignes)


def afficher_onglet1(mois: int = 12, top_n: int = 10):
    synthese = _synthese_titres(mois)
    if synthese.empty:
        st.info("Pas de données sur la période choisie.")
        return

    derniere_date = synthese['Date'].max()
    du_jour = synthese[synthese['Date'] == derniere_date]
    hausses = (du_jour['Variation jour (%)'] > 0).sum()
    baisses = (du_jour['Variation jour (%)'] < 0).sum()
    meilleur = du_jour.loc[du_jour['Variation jour (%)'].idxmax()]
    pire = du_jour.loc[du_jour['Variation jour (%)'].idxmin()]

    # --- Indicateurs de la dernière séance ---
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(f"Séance du {derniere_date:%d/%m/%Y}", f"{hausses} ↑  ·  {baisses} ↓", border=True,
              help="Nombre de titres en hausse et en baisse sur la dernière séance.")
    k2.metric("Plus forte hausse", meilleur['Titre'],
              delta=pct(meilleur['Variation jour (%)'], signe=True), border=True)
    k3.metric("Plus forte baisse", pire['Titre'],
              delta=pct(pire['Variation jour (%)'], signe=True), border=True)
    valeur_totale = synthese['Valeur échangée (FCFA)'].sum()
    k4.metric(f"Valeur échangée ({mois} mois)", millions(valeur_totale).replace(" FCFA", ""), border=True,
              help=f"En FCFA. Montant exact : {fcfa(valeur_totale)}")

    # --- Palmarès de la période ---
    g, d = st.columns(2, gap="large")
    with g:
        titre_section(f"Meilleures performances – {mois} mois")
        st.plotly_chart(barres_h(synthese.nlargest(top_n, 'Performance période (%)'),
                                 'Titre', 'Performance période (%)'), width="stretch", key="top_perf")
    with d:
        titre_section(f"Plus fortes baisses – {mois} mois")
        en_baisse = synthese[synthese['Performance période (%)'] < 0]
        if en_baisse.empty:
            st.info("Aucun titre en baisse sur la période.")
        else:
            st.plotly_chart(barres_h(en_baisse.nsmallest(top_n, 'Performance période (%)'),
                                     'Titre', 'Performance période (%)'), width="stretch", key="flop_perf")

    titre_section(f"Titres les plus échangés – {mois} mois (en millions de FCFA)")
    liquides = synthese.nlargest(top_n, 'Valeur échangée (FCFA)').copy()
    liquides['Valeur (M FCFA)'] = liquides['Valeur échangée (FCFA)'] / 1e6
    st.plotly_chart(barres_h(liquides, 'Titre', 'Valeur (M FCFA)', suffixe=" M", couleur_par_signe=False),
                    width="stretch", key="top_liquide")

    # --- Tableau complet ---
    titre_section("Tous les titres")
    st.dataframe(
        synthese.sort_values('Performance période (%)', ascending=False),
        hide_index=True, width="stretch",
        column_config={
            'Dernier cours': st.column_config.NumberColumn(format="localized"),
            'Date': st.column_config.DateColumn("Dernière cotation", format="DD/MM/YYYY"),
            'Variation jour (%)': st.column_config.NumberColumn("Variation jour", format="%+.2f %%"),
            'Performance période (%)': st.column_config.NumberColumn(f"Perf. {mois} mois", format="%+.2f %%"),
            'Volume échangé': st.column_config.NumberColumn("Titres échangés", format="localized"),
            'Valeur échangée (FCFA)': st.column_config.NumberColumn(format="localized"),
        },
    )

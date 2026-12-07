import numpy as np
import plotly.graph_objects as go
import streamlit as st

import data
import Metrics
from ui import NAVY, courbe, fcfa, millions, pct, titre_section

JOURS_BOURSE = 252


def _graphe_volume(df):
    fig = go.Figure(go.Bar(x=df['date'], y=df['volume'], marker_color=NAVY,
                           hovertemplate="%{x|%d/%m/%Y}<br>%{y:,.0f} titres<extra></extra>"))
    fig.update_layout(height=260, margin=dict(t=10, b=10, l=10, r=10), separators=", ",
                      plot_bgcolor="white", paper_bgcolor="white",
                      yaxis=dict(gridcolor="#E5E7EB", tickformat=",.0f"), xaxis=dict(showgrid=False),
                      font=dict(family="sans-serif", color="#1A1F36", size=12))
    return fig


def afficher_onglet2(mois: int = 12):
    symboles = data.get_symbols()
    c1, c2, c3 = st.columns([2, 1, 1])
    titre = c1.selectbox("Titre", symboles, key="titre_marche")
    rf = c2.number_input("Taux sans risque annuel", min_value=0.0, max_value=1.0, value=0.035, step=0.005,
                         format="%.3f")
    seuil = c3.number_input("Seuil de hausse journalière", min_value=0.0, max_value=1.0, value=0.01,
                            step=0.005, format="%.3f")

    df = data.get_data(titre, mois=mois).dropna(subset=['cloture'])
    if len(df) < 2:
        st.info("Pas assez de cotations sur la période choisie.")
        return

    rendements, rdt_periode, vol_j, sharpe_j, proba, _ = Metrics.stat(df, rf, seuil)
    nombre, montant, _ = Metrics.get_stat_transaction(df)
    fourchette = Metrics.Low_hight(df) * 100          # fraction -> %
    spread = Metrics.corwin_schultz(df)               # déjà en %

    # --- Performance et risque ---
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Dernier cours", f"{df['cloture'].iloc[-1]:,.0f}".replace(",", " ") + " FCFA",
              delta=pct((df['cloture'].iloc[-1] / df['cloture'].iloc[-2] - 1) * 100, signe=True),
              border=True, help=f"Au {df['date'].iloc[-1]:%d/%m/%Y}, variation sur la dernière séance")
    k2.metric(f"Performance {mois} mois", pct(rdt_periode * 100, signe=True), border=True)
    k3.metric("Volatilité annualisée", pct(vol_j * np.sqrt(JOURS_BOURSE) * 100), border=True,
              help=f"Volatilité quotidienne : {pct(vol_j * 100)}")
    k4.metric("Ratio de Sharpe annualisé", f"{sharpe_j * np.sqrt(JOURS_BOURSE):.2f}".replace(".", ","),
              border=True, help=f"Part des séances au-dessus de {seuil * 100:g} % : {pct(proba * 100)}")

    titre_section(f"Cours de clôture – {titre}")
    st.plotly_chart(courbe(df, 'date', 'cloture', titre), width="stretch", key="cours_marche")

    st.divider()

    # --- Liquidité ---
    titre_section("Liquidité")
    g, d = st.columns([1, 3], gap="large")
    with g:
        st.metric("Titres échangés", f"{nombre:,.0f}".replace(",", " "))
        st.metric("Valeur échangée", millions(montant), help=f"Montant exact : {fcfa(montant)}")
        st.metric("Amplitude moyenne (haut-bas)", pct(fourchette),
                  help="Écart moyen entre plus haut et plus bas de la séance, rapporté au plus haut.")
        st.metric("Spread estimé (Corwin-Schultz)", pct(spread),
                  help="Estimation de l'écart achat-vente à partir des plus hauts et plus bas.")
    with d:
        st.plotly_chart(_graphe_volume(df), width="stretch", key="volume_marche")

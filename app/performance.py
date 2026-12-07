"""Historique de performance du portefeuille actions et comparaison à un indice de marché."""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data
from ui import NAVY, GRIS, pct, titre_section

JOURS_BOURSE = 252
FICHIER_INDICE = Path(__file__).parent / "data" / "indice_BRVM.csv"
OR = "#C9A227"


# ---------------------------------------------------------------- séries
@st.cache_data(show_spinner=False)
def _matrice_cours() -> pd.DataFrame:
    """Cours de clôture : une colonne par titre, une ligne par séance (dernier cours connu reporté)."""
    c = data._lire_cours()
    m = c.pivot_table(index='date', columns='symbole', values='cloture', aggfunc='last').sort_index()
    return m.ffill()


def serie_portefeuille(positions: pd.DataFrame, couverture_min: float = 0.8) -> pd.Series:
    """
    Indice (base 100) du portefeuille actions À COMPOSITION CONSTANTE : poids = valeur actuelle de chaque ligne.
    Un titre pas encore coté à une date donnée est exclu ce jour-là et son poids est réparti sur les autres
    (rendements chaînés). La série démarre quand les titres cotés représentent au moins `couverture_min`
    du portefeuille actuel.
    positions : colonnes 'SYMBOLES' et 'Quantité'.
    """
    m = _matrice_cours()
    q = positions.groupby('SYMBOLES')['Quantité'].sum()
    q = q[q.index.isin(m.columns)]
    if q.empty:
        return pd.Series(dtype=float, name="Portefeuille")
    prix = m[q.index]
    poids = q * prix.iloc[-1]
    poids = poids / poids.sum()

    rdt = prix.pct_change(fill_method=None)
    dispo = rdt.notna()
    couverture = dispo.mul(poids).sum(axis=1)
    rdt_port = rdt.fillna(0).mul(poids).sum(axis=1) / couverture.replace(0, np.nan)

    debut = couverture[couverture >= couverture_min].index.min()
    rdt_port = rdt_port[rdt_port.index >= debut].fillna(0)
    rdt_port.iloc[0] = 0.0
    return (1 + rdt_port).cumprod().mul(100).rename("Portefeuille")


def indice_officiel_disponible() -> bool:
    return FICHIER_INDICE.exists()


@st.cache_data(show_spinner=False)
def serie_indice() -> pd.Series:
    """Indice officiel si data/indice_BRVM.csv existe (colonnes date;valeur), sinon indice équipondéré calculé."""
    if FICHIER_INDICE.exists():
        i = pd.read_csv(FICHIER_INDICE, sep=';', decimal=',')
        i['date'] = pd.to_datetime(i['date'], dayfirst=True)
        return i.set_index('date')['valeur'].astype(float).sort_index().rename("Indice")
    m = _matrice_cours()
    rdt = m.pct_change(fill_method=None).clip(-0.5, 0.5)   # bornage des valeurs aberrantes
    return (1 + rdt.mean(axis=1, skipna=True).fillna(0)).cumprod().mul(100).rename("Indice")


# ---------------------------------------------------------------- indicateurs
def perf_sur_periode(s: pd.Series, debut: pd.Timestamp) -> float:
    s = s.dropna()
    avant = s[s.index <= debut]
    if avant.empty:
        return np.nan
    return (s.iloc[-1] / avant.iloc[-1] - 1) * 100


def tableau_periodes(port: pd.Series, ind: pd.Series) -> pd.DataFrame:
    fin = port.index.max()
    periodes = {
        "1 mois": fin - pd.DateOffset(months=1),
        "3 mois": fin - pd.DateOffset(months=3),
        "6 mois": fin - pd.DateOffset(months=6),
        "Depuis le 1er janvier": pd.Timestamp(fin.year - 1, 12, 31),
        "1 an": fin - pd.DateOffset(years=1),
        "3 ans": fin - pd.DateOffset(years=3),
    }
    lignes = []
    for nom, debut in periodes.items():
        p, i = perf_sur_periode(port, debut), perf_sur_periode(ind, debut)
        lignes.append({"Période": nom, "Portefeuille": p, "Indice": i, "Écart": p - i})
    return pd.DataFrame(lignes)


def indicateurs_risque(port: pd.Series, ind: pd.Series) -> dict:
    df = pd.concat([port, ind], axis=1, join='inner').dropna()
    r = df.pct_change().dropna()
    rp, rm = r.iloc[:, 0], r.iloc[:, 1]
    cumul = df.iloc[:, 0] / df.iloc[:, 0].cummax() - 1
    return {
        "vol": rp.std() * np.sqrt(JOURS_BOURSE) * 100,
        "max_dd": cumul.min() * 100,
        "date_dd": cumul.idxmin(),
        "beta": rp.cov(rm) / rm.var() if rm.var() else np.nan,
        "correl": rp.corr(rm),
        "te": (rp - rm).std() * np.sqrt(JOURS_BOURSE) * 100,
    }


# ---------------------------------------------------------------- graphiques
def _style(fig, hauteur=380):
    fig.update_layout(height=hauteur, margin=dict(t=10, b=10, l=10, r=10), separators=", ",
                      plot_bgcolor="white", paper_bgcolor="white", hovermode="x unified",
                      legend=dict(orientation="h", y=1.08, x=0),
                      xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#E5E7EB"),
                      font=dict(family="sans-serif", color="#1F2937", size=12))
    return fig


def graphe_base100(port: pd.Series, ind: pd.Series, nom_indice: str):
    fig = go.Figure()
    fig.add_scatter(x=port.index, y=port / port.iloc[0] * 100, name="Portefeuille actions",
                    line=dict(color=NAVY, width=2.2), hovertemplate="%{y:.1f}")
    fig.add_scatter(x=ind.index, y=ind / ind.iloc[0] * 100, name=nom_indice,
                    line=dict(color=OR, width=1.8), hovertemplate="%{y:.1f}")
    fig.add_hline(y=100, line=dict(color=GRIS, width=1, dash="dot"))
    return _style(fig)


def graphe_drawdown(port: pd.Series):
    dd = (port / port.cummax() - 1) * 100
    fig = go.Figure(go.Scatter(x=dd.index, y=dd, fill="tozeroy", line=dict(color="#C62828", width=1),
                               fillcolor="rgba(198,40,40,0.15)", hovertemplate="%{y:.2f} %<extra></extra>"))
    fig.update_yaxes(ticksuffix=" %")
    return _style(fig, 220)


# ---------------------------------------------------------------- page
def afficher_performance(positions: pd.DataFrame):
    port_complet = serie_portefeuille(positions)
    if port_complet.empty:
        st.info("Pas de portefeuille actions à analyser.")
        return
    ind_complet = serie_indice()
    officiel = indice_officiel_disponible()
    nom_indice = "Indice BRVM" if officiel else "Marché BRVM (indice équipondéré calculé)"

    if not officiel:
        st.caption(
            "ℹ️ **Méthode** : historique reconstitué avec les **positions actuelles** valorisées aux cours passés "
            "(composition constante, sans achats/ventes ni frais ; un titre pas encore coté est exclu et son "
            "poids réparti sur les autres). L'indice de comparaison est la **moyenne "
            "équipondérée des actions du fichier**, et non l'indice officiel : déposez-le dans "
            "`data/indice_BRVM.csv` (colonnes `date;valeur`) pour l'utiliser."
        )

    horizons = {"6 mois": 6, "1 an": 12, "3 ans": 36, "5 ans": 60, "Tout": None}
    choix = st.segmented_control("Horizon", list(horizons), default="1 an", key="horizon_perf")
    mois = horizons.get(choix or "1 an")
    fin = port_complet.index.max()
    debut = port_complet.index.min()
    if mois is not None:
        # même convention que le tableau : base = dernière séance à la date de départ ou avant
        avant = port_complet.index[port_complet.index <= fin - pd.DateOffset(months=mois)]
        if len(avant):
            debut = avant.max()
    port = port_complet[port_complet.index >= debut]
    ind = ind_complet[(ind_complet.index >= debut) & (ind_complet.index <= fin)]

    risque = indicateurs_risque(port, ind)
    perf_p = (port.iloc[-1] / port.iloc[0] - 1) * 100
    perf_i = (ind.iloc[-1] / ind.iloc[0] - 1) * 100

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Performance portefeuille", pct(perf_p, signe=True),
              delta=f"{perf_p - perf_i:+.2f} pts vs indice".replace(".", ","), border=True)
    k2.metric("Performance indice", pct(perf_i, signe=True), border=True)
    k3.metric("Perte max. (drawdown)", pct(risque["max_dd"]), border=True,
              help=f"Plus forte baisse depuis un plus haut, atteinte le {risque['date_dd']:%d/%m/%Y}.")
    k4.metric("Bêta", f"{risque['beta']:.2f}".replace(".", ","), border=True,
              help="Sensibilité au marché : 1 = bouge comme l'indice, < 1 = plus défensif.")
    k5.metric("Tracking error", pct(risque["te"]), border=True,
              help=f"Écart-type annualisé de l'écart de rendement avec l'indice. "
                   f"Volatilité du portefeuille : {pct(risque['vol'])} ; corrélation : "
                   f"{risque['correl']:.2f}".replace(".", ","))

    titre_section("Évolution comparée (base 100)")
    st.plotly_chart(graphe_base100(port, ind, nom_indice), width="stretch", key="base100")

    g, d = st.columns([3, 2], gap="large")
    with g:
        titre_section("Baisse depuis le plus haut (drawdown)")
        st.plotly_chart(graphe_drawdown(port), width="stretch", key="drawdown")
    with d:
        titre_section("Performances par période")
        st.dataframe(
            tableau_periodes(port_complet, ind_complet), hide_index=True, width="stretch",
            column_config={c: st.column_config.NumberColumn(format="%+.2f %%")
                           for c in ["Portefeuille", "Indice"]} |
                          {"Écart": st.column_config.NumberColumn("Écart (pts)", format="%+.2f")},
        )

"""Éléments d'affichage communs : palette, formats et composants."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# --- Palette ---
NAVY = "#1B3A6B"
PALETTE_CLASSES = {
    "Action": "#1B3A6B",
    "Obligation": "#3A7CA5",
    "Liquidité": "#C9A227",
}
GRIS = "#6B7280"


# --- Formats ---
def fcfa(x: float) -> str:
    """12345678.9 -> '12 345 679 FCFA'"""
    return f"{x:,.0f}".replace(",", " ") + " FCFA"


def millions(x: float) -> str:
    """117386564 -> '117,39 M FCFA' ; au-delà du milliard -> '252,33 Md FCFA'"""
    if abs(x) >= 1e9:
        return f"{x / 1e9:,.2f}".replace(",", " ").replace(".", ",") + " Md FCFA"
    return f"{x / 1e6:,.2f}".replace(",", " ").replace(".", ",") + " M FCFA"


def pct(x: float, signe: bool = False) -> str:
    """1.23456 -> '1,23 %' (ou '+1,23 %')"""
    s = f"{x:+.2f}" if signe else f"{x:.2f}"
    return s.replace(".", ",") + " %"


def en_nombre(serie: pd.Series) -> pd.Series:
    """Convertit une colonne formatée '1 234 567' en nombres."""
    return pd.to_numeric(serie.astype(str).str.replace(r"\s", "", regex=True), errors="coerce")


# --- Composants ---
def entete(titre: str, sous_titre: str, date_donnees) -> None:
    """Bandeau d'en-tête avec la date des données."""
    date_txt = pd.to_datetime(date_donnees).strftime("%d/%m/%Y")
    st.markdown(
        f"""
        <div style="border-left: 5px solid {NAVY}; padding: 0.4rem 0 0.4rem 1rem; margin-bottom: 1.2rem;">
            <div style="font-size: 1.9rem; font-weight: 700; color: {NAVY}; line-height: 1.2;">{titre}</div>
            <div style="color: {GRIS}; font-size: 0.95rem; margin-top: 0.2rem;">
                {sous_titre} &nbsp;·&nbsp; Cours au <b>{date_txt}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def donut_allocation(df: pd.DataFrame, noms: str, valeurs: str, titre: str = "") -> go.Figure:
    df = df[df[valeurs] > 0.005]  # pas de part vide (ex. 0 % d'actions)
    couleurs = [PALETTE_CLASSES.get(n, GRIS) for n in df[noms]]
    fig = go.Figure(
        go.Pie(
            labels=df[noms],
            values=df[valeurs],
            hole=0.6,
            marker=dict(colors=couleurs, line=dict(color="white", width=2)),
            textinfo="percent",
            hovertemplate="%{label}<br>%{value:.2f} %<extra></extra>",
            sort=False,
        )
    )
    fig.update_layout(
        margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center"),
        height=360,
        font=dict(family="sans-serif", color="#1F2937"),
    )
    if titre:
        fig.update_layout(title=dict(text=titre, font=dict(size=15, color=NAVY)), margin=dict(t=50))
    return fig


VERT = "#2E7D32"
ROUGE = "#C62828"


def barres_h(df: pd.DataFrame, libelle: str, valeur: str, suffixe: str = " %",
             couleur_par_signe: bool = True, hauteur_ligne: int = 30) -> go.Figure:
    """Barres horizontales triées, valeur écrite à côté de chaque barre (lisible même si une valeur écrase les autres)."""
    d = df[[libelle, valeur]].dropna().sort_values(valeur)
    if couleur_par_signe:
        couleurs = [VERT if v >= 0 else ROUGE for v in d[valeur]]
    else:
        couleurs = NAVY
    def _fmt(v):
        s = f"{v:+,.2f}" if couleur_par_signe else f"{v:,.2f}"
        return s.replace(",", " ").replace(".", ",") + suffixe
    textes = [_fmt(v) for v in d[valeur]]
    fig = go.Figure(go.Bar(
        x=d[valeur], y=d[libelle], orientation="h",
        marker_color=couleurs, text=textes, textposition="outside", cliponaxis=False,
        hovertemplate="%{y}<br>%{x:.2f}" + suffixe + "<extra></extra>",
    ))
    # Laisser de la place aux étiquettes, à gauche (valeurs négatives) comme à droite
    lo, hi = min(0.0, d[valeur].min()), max(0.0, d[valeur].max())
    pad = (hi - lo) * 0.2 or 1.0
    plage = [lo - (hi - lo) * 0.35 if lo < 0 else 0, hi + pad]
    fig.update_traces(width=0.7 if len(d) > 1 else 0.4)
    fig.update_layout(
        height=max(130, hauteur_ligne * len(d) + 70),
        margin=dict(t=10, b=10, l=10, r=10),
        xaxis=dict(showgrid=True, gridcolor="#E5E7EB", zeroline=True, zerolinecolor="#9CA3AF",
                   ticksuffix=suffixe.strip(), range=plage),
        yaxis=dict(automargin=True),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(family="sans-serif", color="#1F2937", size=12),
    )
    return fig


def courbe(df: pd.DataFrame, x: str, y: str, nom: str = "") -> go.Figure:
    fig = go.Figure(go.Scatter(x=df[x], y=df[y], mode="lines", line=dict(color=NAVY, width=2),
                               fill="tozeroy", fillcolor="rgba(27,58,107,0.06)", name=nom,
                               hovertemplate="%{x|%d/%m/%Y}<br>%{y:,.0f}<extra></extra>"))
    ymin, ymax = df[y].min(), df[y].max()
    marge = (ymax - ymin) * 0.1 or ymax * 0.05
    fig.update_layout(
        height=380, margin=dict(t=10, b=10, l=10, r=10),
        yaxis=dict(range=[ymin - marge, ymax + marge], gridcolor="#E5E7EB", tickformat=",.0f"),
        xaxis=dict(showgrid=False),
        plot_bgcolor="white", paper_bgcolor="white", separators=", ",
        font=dict(family="sans-serif", color="#1F2937", size=12),
    )
    return fig


def titre_section(texte: str) -> None:
    st.markdown(f"<div style='font-size:1.05rem;font-weight:600;color:{NAVY};"
                f"margin:0.8rem 0 0.4rem 0;'>{texte}</div>", unsafe_allow_html=True)

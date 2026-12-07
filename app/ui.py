"""Éléments d'affichage communs : palette, formats et composants."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# --- Palette (inspirée des couleurs de la BRVM : bleu nuit et or) ---
NAVY = "#161E58"        # bleu nuit
NAVY_CLAIR = "#2B3A8C"
OR = "#F9B526"          # or
OR_FONCE = "#C98A00"
GRIS = "#6B7280"
TEXTE = "#1A1F36"
FOND_DOUX = "#F5F6FB"
PALETTE_CLASSES = {
    "Action": NAVY,
    "Obligation": "#5B6BC0",
    "Liquidité": OR,
}

# --- Noms affichés (modifiables ici uniquement) ---
NOM_APPLI = "Analyse Fonds UEMOA"
NOMS_FONDS = {
    "saphir": "FCP Baobab Équilibre",
    "diamond": "FCP Acacia Obligataire",
}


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
def style_global() -> None:
    """Feuille de style commune à toutes les pages (cartes, onglets, tableaux, barre latérale)."""
    st.html(f"""
    <style>
      /* Largeur de lecture confortable */
      .block-container {{ padding-top: 4rem; max-width: 1400px; }}
      [data-testid="stSidebarHeader"] img {{ height: 3.2rem !important; max-width: 100%; }}

      /* Cartes d'indicateurs : liseré or, libellé discret, chiffre en bleu nuit */
      [data-testid="stMetric"] {{
          background: #FFFFFF; border: 1px solid #E6E8F2 !important; border-top: 4px solid {OR} !important;
          border-radius: 12px; padding: 1rem 1.2rem !important;
          box-shadow: 0 1px 3px rgba(22,30,88,0.06); min-height: 168px;
      }}
      [data-testid="stMetricLabel"] p {{
          text-transform: uppercase; letter-spacing: .04em; font-size: .75rem !important;
          color: {GRIS} !important; font-weight: 600;
      }}
      [data-testid="stMetricValue"] {{ color: {NAVY}; font-weight: 700; font-size: 1.85rem !important; }}

      /* Onglets : plus grands, soulignement or */
      .stTabs [data-baseweb="tab-list"] {{ gap: 1.6rem; border-bottom: 1px solid #E6E8F2; }}
      .stTabs [data-baseweb="tab"] p {{ font-size: 1rem; font-weight: 600; color: {GRIS}; }}
      .stTabs [aria-selected="true"] p {{ color: {NAVY}; }}
      .stTabs [data-baseweb="tab-highlight"] {{ background-color: {OR}; height: 3px; }}

      /* Tableaux et graphiques : cadre arrondi */
      [data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {{ border-radius: 10px; }}

      /* Barre latérale bleu nuit */
      [data-testid="stSidebar"] h3 {{ color: {OR} !important; font-size: 1rem; text-transform: uppercase;
                                     letter-spacing: .05em; }}
      [data-testid="stSidebarNav"] a[aria-current="page"] {{ border-left: 3px solid {OR}; }}

      /* Masquer le bouton « Deploy » */
      [data-testid="stAppDeployButton"] {{ display: none; }}
    </style>
    """)


def marque_sidebar() -> None:
    """Nom de l'application en haut de la barre latérale (à la place d'un logo d'entreprise)."""
    from pathlib import Path
    st.logo(str(Path(__file__).parent / "assets" / "marque.svg"), size="large")


def entete(titre: str, sous_titre: str, date_donnees) -> None:
    """Bandeau d'en-tête bleu nuit avec liseré or et date des données."""
    date_txt = pd.to_datetime(date_donnees).strftime("%d/%m/%Y")
    st.html(f"""
    <div style="background:linear-gradient(120deg,{NAVY} 0%,{NAVY_CLAIR} 100%);border-radius:14px;
                padding:1.4rem 1.8rem;margin-bottom:1.4rem;border-bottom:4px solid {OR};
                display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:.8rem;">
      <div>
        <div style="font-size:1.9rem;font-weight:800;color:#FFFFFF;line-height:1.15;">{titre}</div>
        <div style="color:#D4D8F0;font-size:.95rem;margin-top:.35rem;">{sous_titre}</div>
      </div>
      <div style="background:rgba(249,181,38,.15);border:1px solid {OR};color:{OR};border-radius:999px;
                  padding:.35rem .9rem;font-size:.85rem;font-weight:600;white-space:nowrap;">
        Cours au {date_txt}</div>
    </div>
    """)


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
        font=dict(family="sans-serif", color=TEXTE),
    )
    if titre:
        fig.update_layout(title=dict(text=titre, font=dict(size=15, color=NAVY)), margin=dict(t=50))
    return fig


VERT = "#1E8E5A"
ROUGE = "#D64545"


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
        font=dict(family="sans-serif", color=TEXTE, size=12),
    )
    return fig


def courbe(df: pd.DataFrame, x: str, y: str, nom: str = "") -> go.Figure:
    fig = go.Figure(go.Scatter(x=df[x], y=df[y], mode="lines", line=dict(color=NAVY, width=2),
                               fill="tozeroy", fillcolor="rgba(22,30,88,0.07)", name=nom,
                               hovertemplate="%{x|%d/%m/%Y}<br>%{y:,.0f}<extra></extra>"))
    ymin, ymax = df[y].min(), df[y].max()
    marge = (ymax - ymin) * 0.1 or ymax * 0.05
    fig.update_layout(
        height=380, margin=dict(t=10, b=10, l=10, r=10),
        yaxis=dict(range=[ymin - marge, ymax + marge], gridcolor="#E5E7EB", tickformat=",.0f"),
        xaxis=dict(showgrid=False),
        plot_bgcolor="white", paper_bgcolor="white", separators=", ",
        font=dict(family="sans-serif", color=TEXTE, size=12),
    )
    return fig


def titre_section(texte: str) -> None:
    st.markdown(f"<div style='font-size:1.08rem;font-weight:700;color:{NAVY};margin:1rem 0 .5rem 0;"
                f"padding-left:.6rem;border-left:4px solid {OR};'>{texte}</div>", unsafe_allow_html=True)

"""Conformité de l'allocation sectorielle du portefeuille actions."""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_saphir import saphir_Action, saphir_Banque, saphir_obligation, get_actif_sous_gestion
from ui import NAVY, fcfa, millions, pct, titre_section

DOSSIER_DATA = Path(__file__).parent / "data"
OR = "#C9A227"


# ---------------------------------------------------------------- cibles (fichier)
def _fichier_cibles(cle_fonds: str) -> Path:
    return DOSSIER_DATA / f"cibles_secteurs_{cle_fonds}.csv"


def charger_cibles(cle_fonds: str, secteurs: list, poids_actuels: pd.Series) -> pd.DataFrame:
    """Cibles enregistrées ; à défaut, on part des poids actuels (arrondis) comme point de départ."""
    f = _fichier_cibles(cle_fonds)
    if f.exists():
        enregistrees = pd.read_csv(f, sep=';', encoding='utf-8').set_index('Secteur')['Cible (%)']
        cibles = pd.Series({s: float(enregistrees.get(s, 0.0)) for s in secteurs})
    else:
        cibles = poids_actuels.reindex(secteurs).fillna(0).round(1)
        if cibles.sum() > 0:  # l'arrondi ne doit pas empêcher d'arriver pile à 100 %
            cibles[cibles.idxmax()] += round(100 - cibles.sum(), 1)
    return pd.DataFrame({'Secteur': secteurs, 'Cible (%)': cibles.values})


def enregistrer_cibles(cle_fonds: str, cibles: pd.DataFrame) -> None:
    cibles[['Secteur', 'Cible (%)']].to_csv(_fichier_cibles(cle_fonds), sep=';', index=False, encoding='utf-8')


# ---------------------------------------------------------------- calculs
def tableau_conformite(valo_secteur: pd.Series, cibles: pd.DataFrame, base: float,
                       tolerance: float) -> pd.DataFrame:
    """
    valo_secteur : valorisation actuelle par secteur (FCFA)
    base         : montant total visé pour les actions (FCFA)
    tolerance    : écart toléré, en points de pourcentage de la base
    """
    t = cibles.copy()
    total_actuel = valo_secteur.sum()
    t['Valeur actuelle'] = t['Secteur'].map(valo_secteur).fillna(0.0)
    t['Poids actuel (%)'] = t['Valeur actuelle'] / total_actuel * 100 if total_actuel else 0.0
    t['Valeur cible'] = base * t['Cible (%)'] / 100
    t['Montant'] = t['Valeur cible'] - t['Valeur actuelle']          # > 0 : à investir ; < 0 : à céder
    t['Écart (pts)'] = (t['Valeur actuelle'] - t['Valeur cible']) / base * 100 if base else 0.0

    def statut(r):
        if abs(r['Écart (pts)']) <= tolerance:
            return "✅ Conforme"
        return "🔺 À renforcer" if r['Montant'] > 0 else "🔻 À alléger"

    t['Statut'] = t.apply(statut, axis=1)
    return t


def _graphe_actuel_vs_cible(t: pd.DataFrame, base_label: str):
    d = t.sort_values('Cible (%)')
    poids_base = d['Valeur actuelle'] / d['Valeur cible'].sum() * 100 if d['Valeur cible'].sum() else d['Poids actuel (%)']
    fig = go.Figure()
    fig.add_bar(y=d['Secteur'], x=poids_base, orientation='h', name=f"Actuel (en % de {base_label})",
                marker_color=NAVY, hovertemplate="%{x:.2f} %<extra></extra>")
    fig.add_bar(y=d['Secteur'], x=d['Cible (%)'], orientation='h', name="Cible",
                marker_color=OR, hovertemplate="%{x:.2f} %<extra></extra>")
    fig.update_layout(barmode='group', height=60 * len(d) + 80, margin=dict(t=10, b=10, l=10, r=10),
                      legend=dict(orientation="h", y=1.08, x=0), plot_bgcolor="white", paper_bgcolor="white",
                      xaxis=dict(gridcolor="#E5E7EB", ticksuffix=" %"), yaxis=dict(automargin=True),
                      font=dict(family="sans-serif", color="#1F2937", size=12), separators=", ")
    return fig


# ---------------------------------------------------------------- page
def afficher_conformite_sectorielle(cle_fonds: str, fichier_fonds: str, donnees, dateC,
                                    cible_actions_pct: float, tolerance: float):
    all_data, secteur_ref, cours = donnees
    titres = saphir_Action(cours, secteur_ref, all_data['Action'], dateC)
    if 'SECTEUR' not in titres.columns or titres['Valorisation'].sum() == 0:
        st.info("Ce fonds ne détient pas d'actions : pas de conformité sectorielle à suivre.")
        return

    liquidite = saphir_Banque(all_data['Banque'])
    oblig, _ = saphir_obligation(all_data['Obligations'].fillna(0), dateC)
    aum = get_actif_sous_gestion(titres, liquidite, oblig)

    valo_secteur = titres.groupby('SECTEUR')['Valorisation'].sum()
    total_actions = valo_secteur.sum()
    secteurs = sorted(set(secteur_ref['SECTEUR'].dropna()) | set(valo_secteur.index))
    poids_actuels = valo_secteur / total_actions * 100

    # --- Base de calcul ---
    titre_section("Base de calcul")
    mode = st.radio(
        "Base de calcul", horizontal=True, label_visibility="collapsed", key=f"base_conf_{cle_fonds}",
        options=["fonds", "actions"],
        format_func=lambda m: {
            "fonds": f"Enveloppe cible du fonds (actif × {cible_actions_pct:g} % d'actions)",
            "actions": "Portefeuille actions actuel (rééquilibrage sans changer le total)",
        }[m],
    )
    base = aum * cible_actions_pct / 100 if mode == "fonds" else total_actions
    base_label = "l'enveloppe cible" if mode == "fonds" else "le portefeuille actions"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Actions détenues", millions(total_actions), border=True,
              help=f"{fcfa(total_actions)} — soit {pct(total_actions / aum * 100)} de l'actif du fonds")
    k2.metric("Montant actions visé", millions(base), border=True, help=fcfa(base))
    ecart_global = base - total_actions
    k3.metric("À investir" if ecart_global >= 0 else "À céder", millions(abs(ecart_global)), border=True,
              help="Différence entre le montant visé et les actions détenues.")

    # --- Saisie des cibles ---
    titre_section("Allocation cible par secteur (en % du montant actions visé)")
    cibles_init = charger_cibles(cle_fonds, secteurs, poids_actuels)
    g, d = st.columns([2, 3], gap="large")
    with g:
        cibles = st.data_editor(
            cibles_init, hide_index=True, width="stretch", key=f"editeur_cibles_{cle_fonds}",
            disabled=['Secteur'],
            column_config={'Cible (%)': st.column_config.NumberColumn(min_value=0.0, max_value=100.0,
                                                                     step=0.5, format="%.1f %%")},
        )
        somme = cibles['Cible (%)'].sum()
        if abs(somme - 100) > 0.05:
            st.warning(f"La somme des cibles fait {somme:.1f} % au lieu de 100 %.")
        if st.button("Enregistrer les cibles", icon=":material/save:", key=f"save_cibles_{cle_fonds}"):
            enregistrer_cibles(cle_fonds, cibles)
            st.success("Cibles enregistrées.")
        if not _fichier_cibles(cle_fonds).exists():
            st.caption("Aucune cible enregistrée : les valeurs proposées sont les poids actuels.")
    k4.metric("Somme des cibles", pct(somme), border=True)

    t = tableau_conformite(valo_secteur, cibles, base, tolerance)
    with d:
        st.plotly_chart(_graphe_actuel_vs_cible(t, base_label), width="stretch", key=f"graphe_conf_{cle_fonds}")

    # --- Ordres à passer ---
    titre_section("Montants à investir ou à céder par secteur")
    st.caption(f"Tolérance : ± {tolerance:g} point(s) de {base_label} (réglable dans la barre latérale).")
    ordre = t.reindex(t['Montant'].abs().sort_values(ascending=False).index)
    st.dataframe(
        ordre[['Secteur', 'Valeur actuelle', 'Poids actuel (%)', 'Cible (%)', 'Valeur cible', 'Montant',
               'Écart (pts)', 'Statut']].round({'Valeur actuelle': 0, 'Valeur cible': 0, 'Montant': 0}),
        hide_index=True, width="stretch",
        column_config={
            'Valeur actuelle': st.column_config.NumberColumn("Valeur actuelle (FCFA)", format="localized"),
            'Poids actuel (%)': st.column_config.NumberColumn("Poids actuel", format="%.2f %%"),
            'Cible (%)': st.column_config.NumberColumn("Cible", format="%.2f %%"),
            'Valeur cible': st.column_config.NumberColumn("Valeur cible (FCFA)", format="localized"),
            'Montant': st.column_config.NumberColumn("À investir (+) / céder (−) FCFA", format="localized"),
            'Écart (pts)': st.column_config.NumberColumn("Écart", format="%+.2f pts"),
        },
    )
    a_investir = t.loc[t['Montant'] > 0, 'Montant'].sum()
    a_ceder = -t.loc[t['Montant'] < 0, 'Montant'].sum()
    st.markdown(f"**Total à investir : {fcfa(a_investir)}  ·  Total à céder : {fcfa(a_ceder)}  ·  "
                f"Solde net : {fcfa(a_investir - a_ceder)}**")

"""
Plan d'ajustement : que faut-il acheter / vendre pour revenir à l'allocation cible ?

Logique en cascade :
1. Vue générale : pour chaque classe d'actifs, montant cible = actif du fonds x allocation cible.
2. Actions : le montant cible actions est réparti entre secteurs selon les cibles sectorielles.
3. Obligations : le montant cible obligations est comparé au portefeuille obligataire (pas de secteurs).
"""
from pathlib import Path

import pandas as pd
import streamlit as st

from ui import barres_h, fcfa, millions, titre_section

DOSSIER_DATA = Path(__file__).parent / "data"

VERBES = {  # (renforcer, réduire) selon la classe
    "Action": ("Acheter", "Vendre"),
    "Obligation": ("Acheter", "Vendre"),
    "Liquidité": ("Augmenter", "Réduire"),
}


def decision(montant: float, ecart_pts: float, tolerance: float, classe: str = "Action") -> str:
    """montant > 0 : il manque ; < 0 : il y a trop."""
    if abs(ecart_pts) <= tolerance:
        return "✅ Conserver"
    plus, moins = VERBES.get(classe, VERBES["Action"])
    return f"🔺 {plus}" if montant > 0 else f"🔻 {moins}"


def phrase_decision(classe: str, montant: float, ecart_pts: float, tolerance: float) -> str:
    d = decision(montant, ecart_pts, tolerance, classe)
    if d.endswith("Conserver"):
        return f"**{classe}s** : conforme, rien à faire"
    return f"**{classe}s** : {d.split(' ', 1)[1].lower()} **{millions(abs(montant))}**"


# ---------------------------------------------------------------- cibles sectorielles (fichier)
def _fichier_cibles(cle_fonds: str) -> Path:
    return DOSSIER_DATA / f"cibles_secteurs_{cle_fonds}.csv"


def _charger_cibles(cle_fonds: str, secteurs: list, poids_actuels: pd.Series) -> pd.DataFrame:
    """Cibles enregistrées ; à défaut, les poids actuels (arrondis, somme = 100 %)."""
    f = _fichier_cibles(cle_fonds)
    if f.exists():
        enreg = pd.read_csv(f, sep=';', encoding='utf-8').set_index('Secteur')['Cible (%)']
        cibles = pd.Series({s: float(enreg.get(s, 0.0)) for s in secteurs})
    else:
        cibles = poids_actuels.reindex(secteurs).fillna(0).round(1)
        if cibles.sum() > 0:
            cibles[cibles.idxmax()] += round(100 - cibles.sum(), 1)
    return pd.DataFrame({'Secteur': secteurs, 'Cible (%)': cibles.values})


# ---------------------------------------------------------------- Actions : plan par secteur
def plan_actions(cle_fonds: str, titres: pd.DataFrame, secteurs_ref: list, montant_cible: float,
                 tolerance: float):
    """
    titres        : lignes actions avec 'SECTEUR' et 'Valorisation'
    montant_cible : montant actions visé par l'allocation de la vue générale (FCFA)
    """
    valo = titres.groupby('SECTEUR')['Valorisation'].sum()
    total = valo.sum()
    secteurs = sorted(set(secteurs_ref) | set(valo.index))
    poids = valo / total * 100 if total else valo

    ecart_global = montant_cible - total
    titre_section("Ce qu'il faut faire sur les actions")
    st.markdown(
        f"Montant actions visé (vue générale) : **{millions(montant_cible)}** · détenu : **{millions(total)}** → "
        + ("**conforme au global**" if abs(ecart_global) < 1 else
           f"**{'acheter' if ecart_global > 0 else 'vendre'} {millions(abs(ecart_global))}** au total, réparti ci-dessous")
    )

    # Cibles sectorielles (modifiables, repliées par défaut)
    with st.expander("Allocation cible par secteur (en % des actions)", icon=":material/tune:"):
        cibles = st.data_editor(
            _charger_cibles(cle_fonds, secteurs, poids), hide_index=True, width="stretch",
            key=f"cibles_{cle_fonds}", disabled=['Secteur'],
            column_config={'Cible (%)': st.column_config.NumberColumn(min_value=0.0, max_value=100.0,
                                                                     step=0.5, format="%.1f %%")},
        )
        somme = cibles['Cible (%)'].sum()
        c1, c2 = st.columns([1, 3])
        if c1.button("Enregistrer", icon=":material/save:", key=f"save_{cle_fonds}"):
            cibles.to_csv(_fichier_cibles(cle_fonds), sep=';', index=False, encoding='utf-8')
            c2.success("Cibles enregistrées.")
        elif not _fichier_cibles(cle_fonds).exists():
            c2.caption("Aucune cible enregistrée : les valeurs proposées sont les poids actuels.")
    if abs(somme - 100) > 0.05:
        st.warning(f"La somme des cibles sectorielles fait {somme:.1f} % au lieu de 100 %.")

    t = cibles.copy()
    t['Valeur actuelle'] = t['Secteur'].map(valo).fillna(0.0)
    t['Poids actuel'] = t['Secteur'].map(poids).fillna(0.0)
    t['Montant'] = montant_cible * t['Cible (%)'] / 100 - t['Valeur actuelle']
    t['Écart'] = -t['Montant'] / montant_cible * 100 if montant_cible else 0.0
    t['Décision'] = [decision(m, e, tolerance) for m, e in zip(t['Montant'], t['Écart'])]
    t = t.reindex(t['Montant'].abs().sort_values(ascending=False).index)

    g, d = st.columns([3, 2], gap="large")
    with g:
        st.dataframe(
            t[['Secteur', 'Poids actuel', 'Cible (%)', 'Décision', 'Montant']].round({'Montant': 0}),
            hide_index=True, width="stretch",
            column_config={
                'Poids actuel': st.column_config.NumberColumn(format="%.1f %%"),
                'Cible (%)': st.column_config.NumberColumn("Cible", format="%.1f %%"),
                'Montant': st.column_config.NumberColumn("Montant (FCFA)", format="localized",
                                                         help="+ : à acheter ; − : à vendre"),
            },
        )
    with d:
        graphe = t.assign(**{'M FCFA': t['Montant'] / 1e6})
        st.plotly_chart(barres_h(graphe, 'Secteur', 'M FCFA', suffixe=" M"), width="stretch",
                        key=f"plan_secteurs_{cle_fonds}")
    st.caption(f"Vert : à acheter · rouge : à vendre. Tolérance ± {tolerance:g} pt (barre latérale).")


# ---------------------------------------------------------------- Obligations : plan global
def plan_obligations(oblig: pd.DataFrame, montant_cible: float, actif: float, tolerance: float, cle: str):
    """oblig : lignes obligataires avec 'Titre', 'Valorisation', 'Cours'."""
    total = oblig['Valorisation'].sum()
    montant = montant_cible - total
    ecart = -montant / actif * 100 if actif else 0.0
    d = decision(montant, ecart, tolerance, "Obligation")

    titre_section("Ce qu'il faut faire sur les obligations")
    st.markdown(f"Montant obligataire visé (vue générale) : **{millions(montant_cible)}** · détenu : "
                f"**{millions(total)}** → **{d.split(' ', 1)[1].lower()}"
                + ("" if d.endswith("Conserver") else f" {millions(abs(montant))}") + "**")

    if d.endswith("Vendre"):
        # Répartition indicative au prorata des lignes détenues
        r = oblig[['Titre', 'Valorisation', 'Cours']].copy()
        r['Montant à céder'] = abs(montant) * r['Valorisation'] / total
        r['Titres à céder (environ)'] = (r['Montant à céder'] / r['Cours']).round(0)
        st.caption("Répartition indicative au prorata des lignes détenues :")
        st.dataframe(r[['Titre', 'Montant à céder', 'Titres à céder (environ)']].round(0), hide_index=True,
                     width="stretch", key=f"cession_{cle}",
                     column_config={'Montant à céder': st.column_config.NumberColumn("Montant (FCFA)",
                                                                                     format="localized"),
                                    'Titres à céder (environ)': st.column_config.NumberColumn(format="localized")})
    elif d.endswith("Acheter"):
        st.caption(f"Capacité d'investissement obligataire : {fcfa(montant)} — à affecter selon les émissions "
                   "disponibles (pas de cible par émetteur définie).")

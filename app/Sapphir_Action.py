import streamlit as st
import pandas as pd
import plotly.express as px
from data_saphir import (
    recap_par_secteur, recap_par_secteur_Action, saphir_Action,
    get_Sapphir_poids, get_Sapphir_metrics, rendement_periode
)
from Metrics import stat, VaR_historique, volatilite_portefeuille
from datetime import date

aujourd_hui = date.today()

@st.cache_data
def load_data():
    all_data = pd.read_excel('data/Classeur1.xlsx', sheet_name=None)
    secteur = pd.read_csv('data/Actions _BRVM.csv', sep=';', encoding='latin1')
    cours = pd.read_csv('data/data_Action.csv', sep=';',decimal=',', encoding='latin1')
    return all_data['Action'], secteur, cours




def resume_Action():
    action, secteur, cours = load_data()

    with st.expander("⚙️ Configuration des paramètres"):
        col1, col2 = st.columns(2)
        dateC = col1.date_input("Date", value=pd.to_datetime(aujourd_hui, dayfirst=True))

        niveau_confiance = col2.number_input(
            'Niveau de confiance', min_value=0.0, max_value=1.0, value=0.95, step=0.01,
            key="niveau_confiance_action"
        )

    titre_action = saphir_Action(cours, secteur, action, dateC)
    secteur_df = recap_par_secteur(titre_action)
    secteurs = secteur_df['SECTEUR'].unique()

    poids = get_Sapphir_poids(titre_action)
    rendement_portefeuille = get_Sapphir_metrics(titre_action, cours)
    var = VaR_historique(rendement_portefeuille, poids, niveau_confiance)
    vol = volatilite_portefeuille(rendement_portefeuille, poids)

    valorisation_totale = titre_action['Valorisation'].astype(float).sum()
    montant_var = f"{valorisation_totale * var:,.2f}"
    rendement_action = valorisation_totale / titre_action['Montant'].astype(float).sum() - 1


    st.markdown("### ⚙️ Lancer l'analyse")
    if st.button("🚀 Exécuter l'analyse", use_container_width=True, key="run_analysis_A"):

        st.dataframe(secteur_df)
        st.plotly_chart(px.pie(secteur_df, names='SECTEUR', values='Allocation (%)',
                               title="Répartition par Secteur",hole=0.4), use_container_width=True)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Valorisation", f"{valorisation_totale:.2f}")
        col2.metric("Value at Risk", montant_var)
        col3.metric("Volatilité", f"{vol * 100:.2f}%")
        col4.metric("Rendement", f"{rendement_action * 100:.2f}%")

    choix = st.selectbox("Choisir un secteur", secteurs, key="secteur_action")
    action_secteur = titre_action[titre_action['SECTEUR'] == choix]

    poids_secteur = get_Sapphir_poids(action_secteur)
    rendement_secteur_df = get_Sapphir_metrics(action_secteur, cours)
    var_secteur = VaR_historique(rendement_secteur_df, poids_secteur, niveau_confiance)
    vol_secteur = volatilite_portefeuille(rendement_secteur_df, poids_secteur)

    valorisation_secteur = action_secteur['Valorisation'].astype(float).sum()
    montant_var_secteur = f"{valorisation_secteur * var_secteur:,.2f}"
    rendement_secteur = valorisation_secteur / action_secteur['Montant'].astype(float).sum() - 1

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(f"Valorisation {choix} (FCFA)", f"{valorisation_secteur:,.0f}".replace(",", " "))
    col2.metric("Rendement", f"{rendement_secteur * 100:.2f}%")
    col3.metric("Value at Risk Secteur", montant_var_secteur)
    col4.metric("Volatilité du secteur", f"{vol_secteur * 100:.2f}%")

    action_secteur_recap = recap_par_secteur_Action(action_secteur)

    if st.checkbox("Afficher le tableau récapitulatif"):
        st.dataframe(action_secteur_recap, use_container_width=True)

    fig_pie = px.pie(
        action_secteur_recap, names='Titre', values='Allocation (%)',
        title="Allocation par Titre", color='Rendement (%)',
        hole=0.4
    )
    fig_bar = px.bar(
        action_secteur_recap.sort_values('Rendement (%)'),
        y='Titre', x='Rendement (%)',
        title=f"Rendement par Titre ({choix})",
        labels={'Titre': 'Titre', 'Rendement (%)': 'Rendement (%)'},
        color='Rendement (%)', color_continuous_scale='Viridis', orientation='h'
    )
    

    col1, col2 = st.columns(2)
    col1.plotly_chart(fig_bar, use_container_width=True)
    col2.plotly_chart(fig_pie, use_container_width=True)

    st.divider()
    st.title(f"Analyse des titres du secteur {choix}")

    titres = action_secteur['SYMBOLES'].unique()

    with st.expander("Sélectionner un Titre pour voir son évolution"):
        col1, col2, col3 = st.columns(3)
        titre_choisi = col1.selectbox("Choisir un Titre", titres, key="titre_action")
        date_debut = col2.date_input("Date de début", value=pd.to_datetime('01-01-2025', dayfirst=True))
        date_fin = col2.date_input("Date de fin", value=pd.to_datetime('01-10-2025', dayfirst=True))
        rf = col3.number_input("Taux sans risque", 0.0, 1.0, value=0.065, step=0.001, key="taux_sans_risque_action")
        seuil = col3.number_input("Seuil de rendement", 0.0, 1.0, value=0.05, step=0.001)

    cours_titre = cours[cours['symbole'] == titre_choisi].copy()
    cours_titre['date'] = pd.to_datetime(cours_titre['date'], dayfirst=True)
    cours_titre = cours_titre.query("@date_debut <= date <= @date_fin").sort_values('date')

    fig_cours = px.line(cours_titre, x='date', y='cloture', title=f"Cours de {titre_choisi}")

    fig_cours.update_layout(
    template='plotly_white',
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    title_font=dict(size=18, color='#0B1E3F', family='Arial Black'),
)


    cols_to_convert = [c for c in cours_titre.columns if c not in ['date', 'symbole']]
    cours_titre[cols_to_convert] = cours_titre[cols_to_convert].apply(pd.to_numeric, errors='coerce')

    stats = stat(cours_titre, rf, seuil)

    col1, col2 = st.columns([5, 1])
    col1.plotly_chart(fig_cours, use_container_width=True)
    col2.metric("Rendement période", f"{stats[1]*100:.2f}%")
    col2.metric("Volatilité", f"{stats[2]:.2f}")
    col2.metric("Sharpe Ratio", f"{stats[3]:.2f}")
    col2.metric(f"Prob. rendement > {seuil}", f"{stats[4]:.4f}")


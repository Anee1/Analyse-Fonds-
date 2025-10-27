import streamlit as st
import pandas as pd
import plotly.express as px
from data_saphir import (
    get_allocation,
    recap_par_secteur,
    saphir_Banque,
    saphir_obligation,
    saphir_Action,
    get_actif_sous_gestion
)

from datetime import date

def resume_Diamond():
    # --- Chargement des données ---
    all_data = pd.read_excel('data/Portefeuille DIAMOND 26092025.xlsx', sheet_name=None)
    secteur = pd.read_csv('data/Actions _BRVM.csv', sep=';', encoding='latin1')
    cours = pd.read_csv('data/data_Action.csv', sep=';', encoding='latin1')

    Action = all_data['Action']
    Banque = all_data['Banque']
    obligation = all_data['Obligations'].fillna(0)
    aujourd_hui = date.today()

    # --- Configuration des paramètres ---
    with st.expander("⚙️ Configuration des paramètres"):
        col1, col2, col3, col4 = st.columns(4)
        dateC = col1.date_input(
            "Date d'évaluation",

            value=pd.to_datetime(aujourd_hui, dayfirst=True)
        )
        ActionPoids = col2.number_input(
            "Allocation cible Action (%)", min_value=0.0, value=0.0, step=0.1, format="%.2f"
        )
        obligationPoids = col3.number_input(
            "Allocation cible Obligation (%)", min_value=0.0, value=98.0, step=0.1, format="%.2f"
        )
        liquiditePoids = col4.number_input(
            "Allocation cible Liquidité (%)", min_value=0.0, value=2.0, step=0.1, format="%.2f"
        )

    if st.button("🚀 Exécuter l'analyse", use_container_width=True, key="run_analysis_D"):
        allocation_cible = {
            "Action": ActionPoids,
            "Obligation": obligationPoids,
            "Liquidité": liquiditePoids
        }

        # --- Calcul des allocations ---
        Titre_Action = saphir_Action(cours, secteur, Action, dateC)
        liquidite = saphir_Banque(Banque)
        Titre_Obligation, df_resume = saphir_obligation(obligation, dateC)

        titres_data = get_allocation(Titre_Action, liquidite, Titre_Obligation, allocation_cible)

        actifs_sous_gestion = get_actif_sous_gestion(Titre_Action, liquidite, Titre_Obligation)

        # --- Performance Action ---
        Secteur = recap_par_secteur(Titre_Action)
        valorisation = Secteur['Valorisation'].astype(str).str.replace(' ', '').astype(float)
        montant_init = Secteur['Montant initial'].astype(str).str.replace(' ', '').astype(float)

       # Performance (%)

        performance_action = ((valorisation.sum() / montant_init.sum() - 1) * 100
                      if montant_init.sum() != 0 else 0)
        
        plus_ou_moins_Action = valorisation.sum() - montant_init.sum()

        # --- Performance Obligation ---
        plus_ou_moins_Obligation = df_resume['Plus_Moins_Value_totale'].values[0]
        performance_obligation = df_resume['Performance_Total_%'].values[0]




        # --- Performance Liquidité ---
        performance_liquidite = 0.0

        # --- Performance globale du fonds ---
        performance_fond = (
            performance_action * (titres_data['Allocation %'][0]/100) +
            performance_obligation * (titres_data['Allocation %'][1]/100) +
            performance_liquidite * (titres_data['Allocation %'][2]/100)
        )

        # --- Visualisation ---
        fig = px.pie(
            titres_data,
            names='Actifs',
            values='Allocation %',
            hole=0.4,
            title="Répartition de l'allocation par classe d'actifs"
        )

        st.write("### Overview SAPPHIRE")
        col1, col2 = st.columns([4, 1])
        col1.plotly_chart(fig, use_container_width=True)
        col2.metric("Performance Portefeuille (%)", f"{performance_fond:.5f} %")
        col2.metric("Actifs sous gestion (FCFA)", f"{actifs_sous_gestion:,.0f}".replace(",", " "))
        col2.metric("Allocation Action cible (%)", f"{allocation_cible['Action']:.2f} %")
        col2.metric("Allocation Obligation cible (%)", f"{allocation_cible['Obligation']:.2f} %")
        col2.metric("Allocation Liquidité cible (%)", f"{allocation_cible['Liquidité']:.2f} %")

        st.dataframe(titres_data, use_container_width=True)
        st.divider()

        # --- Détails des performances ---
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Performance Action (%)", f"{performance_action:.5f} %")
        col2.metric("Plus ou Moins Action (FCFA)", f"{plus_ou_moins_Action:,.0f}".replace(",", " "))
        col3.metric("Performance Obligation (%)", f"{performance_obligation:.5f} %")
        col4.metric("Plus ou Moins Obligation (FCFA)", f"{plus_ou_moins_Obligation:,.0f}".replace(",", " "))

        st.divider()

    

        # --- Détails des performances ---
        #st.dataframe(obligation)

    

        
      
        
        
        








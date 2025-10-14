import streamlit as st 
import pandas as pd 
from data_saphir import get_allocation, recap_par_secteur , saphir_Banque, saphir_obligation, saphir_Action, get_actif_sous_gestion






def resume_saphir():
    
    all_data = pd.read_excel(r'C:/Users/marce/Desktop/Analyse-Fonds-/Classeur1.xlsx', sheet_name=None)
    secteur = pd.read_csv(r'C:/Users/marce/Desktop/Analyse-Fonds-/Actions _BRVM.csv', sep=';', encoding='latin1')
    Cours = pd.read_csv(r'C:/Users/marce/Desktop/Analyse-Fonds-/data_Action.csv', sep=';', encoding='latin1')

    Action= all_data['Action']
    Banque = all_data['Banque']
    obligation = all_data['Obligations']
    
    """
    Affiche l'onglet 2 de l'application Streamlit pour l'analyse des titres.
    """

    with st.expander("⚙️ Configuration des paramtres"):

        col1, col2, col3 , col4 = st.columns([1, 1, 1, 1])
        dateC = col1.date_input("Date d'évaluation", value=pd.to_datetime('19-09-2025', dayfirst=True))
        ActionPoids = col2.number_input("Allocation cible Action (%)", min_value=0.0, value=40.0, step=0.1, format="%.2f")
        obligationPoids = col3.number_input("Allocation cible Obligation (%)", min_value=0.0, value=58.0, step=0.1, format="%.2f")
        liquiditePoids = col4.number_input("Allocation cible Liquidité (%)", min_value=0.0, value=2.0, step=0.1, format="%.2f")

    if st.button("Lancer l'analyse"):

        allocation_cible = {"Action": ActionPoids, "Obligation": obligationPoids, "Liquidité": liquiditePoids}

 
        Titre_Action = saphir_Action(Cours, secteur, Action, dateC)
        liquidite = saphir_Banque(Banque)
        Titre_Obligation = saphir_obligation(obligation, dateC)
        titres_data = get_allocation(Titre_Action,liquidite,Titre_Obligation, allocation_cible)
        actifs_sous_gestion = get_actif_sous_gestion(Titre_Action,liquidite,Titre_Obligation)

        import plotly.express as px
        fig = px.pie(titres_data, names='Actifs', values='Allocation %',hole=0, title="Répartition de l'allocation par classe d'actifs")

        st.write("### Overview SAPPHIRE")

        col1, col2 = st.columns([4, 1])
        col1.plotly_chart(fig, use_container_width=True)
        col2.metric("Actifs sous gestion (FCFA)", f"{actifs_sous_gestion:,.0f}".replace(",", " "))
        col2.metric("Allocation Action cible (%)", f"{allocation_cible['Action']:.2f} %")
        col2.metric("Allocation Obligation cible (%)", f"{allocation_cible['Obligation']:.2f} %")
        col2.metric("Allocation Liquidité cible (%)", f"{allocation_cible['Liquidité']:.2f} %")
        st.dataframe(titres_data, use_container_width=True)


        st.divider()

        Titre_Action = saphir_Action(Cours, secteur, Action, dateC)        
        Secteur = recap_par_secteur(Titre_Action)
        performance_action = Secteur['Valorisation'].astype(str).str.replace(' ', '').astype(float).sum() / Secteur['Montant initial'].astype(str).str.replace(' ', '').astype(float).sum() -1
        plus_ou_moins_Action = Secteur['Valorisation'].astype(str).str.replace(' ', '').astype(float).sum() - Secteur['Montant initial'].astype(str).str.replace(' ', '').astype(float).sum()
        plus_ou_moins_Obligation = Titre_Obligation['Valorisation'].astype(str).str.replace(' ', '').astype(float).sum() - obligation['Cours'] * obligation['Quantité']
        performance_obligation = Titre_Obligation['Valorisation'].astype(str).str.replace(' ', '').astype(float).sum() / obligation['Cours'] * obligation['Quantité']

        st.divider()  

        st.dataframe(Secteur)
        st.dataframe(obligation)

        st.write("### Détail par classe d'actifs") 

        col1, col2 = st.columns([1, 1])
        col1.metric("Performance Action (%)", f"{performance_action:.2f} %")
        col1.metric("Plus ou Moins Action (FCFA)", f"{plus_ou_moins_Action:,.0f}".replace(",", " "))
        col2.metric("Performance Obligation (%)", f"{performance_obligation:.2f} %")
        col2.metric("Plus ou Moins Obligation (FCFA)", f"{plus_ou_moins_Obligation:,.0f}".replace(",", " "))









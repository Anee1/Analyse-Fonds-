import pandas as pd 
import streamlit as st
from data_saphir import saphir_obligation
from Metrics_Obli import repartission_obligation
import plotly.express as px

def resume_Obligation():
    
    all_data = pd.read_excel(r'C:/Users/marce/Desktop/Analyse-Fonds-/Classeur1.xlsx', sheet_name=None)


    obligation = all_data['Obligations']
    
    
    """
    Affiche l'onglet 2 de l'application Streamlit pour l'analyse des titres.
    """
    
    with st.expander("⚙️ Configuration des paramtres"):

        col1,col2 = st.columns([1,1])
        date_evalution = col1.date_input("Date d'évaluation", value=pd.to_datetime('30-09-2025', dayfirst=True))
        Taux_SR = col2.number_input('Taux sans risque', min_value = 0.0 , max_value= 1.0, value= 0.0650, step= 0.001)
    obligation = obligation.dropna()

    obligation_ = saphir_obligation(obligation,date_evalution)
    obligation_fil = obligation_[['Code','Titre','Quantité','Cours','Valorisation','Taux ','interets_total','periodicite ', 'date_echeance']]


    st.dataframe(obligation_fil , use_container_width=True) 

    col1, col2 = st.columns([1,1]) 
    col1.metric("Valorisation Totale", f"{obligation_fil['Valorisation'].sum():,.0f} FCFA")
    col2.metric("Interets", f"{(obligation_fil['interets_total'].sum()):,.0f} FCFA")

    composition_emetteur = repartission_obligation(obligation_fil)

    fig1 = px.pie(composition_emetteur, names=composition_emetteur.index, values=composition_emetteur.values, title="Répartition par Émetteur")

    st.plotly_chart(fig1)


    #st.dataframe(obligation_, )

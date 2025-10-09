import pandas as pd 
import streamlit as st
from data_saphir import saphir_obligation

def resume_Obligation():
    
    all_data = pd.read_excel(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/Classeur1.xlsx', sheet_name=None)
    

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
    #obligation_fil = obligation_[['Titre','Quantité','Cours','Valorisation','Taux ','interets_total','periodicite', 'date_echeance']]


    st.dataframe(obligation ) 


        
    
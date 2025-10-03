import streamlit as st 
import pandas as pd 
from data_saphir import recap_par_secteur,saphir_Action            
import plotly.express as px


def resume_Action():
    
    all_data = pd.read_excel(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/Classeur1.xlsx', sheet_name=None)
    secteur = pd.read_csv(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/Actions _BRVM.csv', sep=';', encoding='latin1')
    Cours = pd.read_csv(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/data_Action.csv', sep=';', encoding='latin1')


    Action= all_data['Action']
    
    
    """
    Affiche l'onglet 2 de l'application Streamlit pour l'analyse des titres.
    """
    
    with st.expander("⚙️ Configuration des paramtres"):

        #(col1,) = st.columns([1])
        dateC = st.date_input("Date", value=pd.to_datetime('19-09-2025', dayfirst=True))

    Titre_Action = saphir_Action(Cours, secteur, Action, dateC)
    Secteur = recap_par_secteur(Titre_Action )

    if st.button("Lancer"):

        fig1 = px.pie(Secteur, names='SECTEUR', values='Allocation (%)', title="Répartition par Secteur")
        st.dataframe(Secteur)
        st.plotly_chart(fig1, use_container_width=True)
import streamlit as st
import data as data 
import pandas as pd
from Metrics import calcul_rendement_moyen, calcul_volume_transaction, rendement_jours
import plotly.express as px


def afficher_onglet1():

    st.title("📈 Résumé Des Actions BRVM")
    with st.expander("⚙️ Configuration des paramtres",expanded=False):
        col1,col2 = st.columns([1, 1])
        top_n = col2.number_input("Sélectionnez le nombre des tops titres.", min_value=1, max_value=100, value=12, step=1)
        moi = col1.number_input("Periode d'anlyse", min_value=1, max_value=100, value=12, step=1)



    #st.markdown("### ⚙️ Lancer l'analyse")
    if st.button("🚀 Exécuter ", use_container_width=True, key="run_analysis_G"):
        st.write("### Liste des top Titres")
        col1, col2 = st.columns([1.5, 1.5])
        
        rendement = calcul_rendement_moyen(data.get_data_total(mois=moi))
        Volumes = calcul_volume_transaction(data.get_data_total(mois=moi))
        rendement = rendement.sort_values('rendement',ascending= False)


    # Créer le graphique à barres interactif Rendement moyen
        fig = px.bar(
            rendement.head(top_n).sort_values('rendement', ascending=True),
            y='Code_titre',
            x='rendement',
            title=f"Top {top_n} titres par rendement",
            labels={'titre': 'Titre', 'rendement': 'Rendement Periodique'},
            color='rendement',
            color_continuous_scale='Viridis',
            orientation='h',
            text='rendement'
        )
        fig.update_traces(texttemplate='%{text:.2%}', textposition='inside')


    # Créer le graphique à barres interactif Volume moyen
        figV = px.bar(
            Volumes.head(top_n).sort_values('Volume_moyen', ascending=True),
            y='Code_titre',
            x='Volume_moyen',
            title=f"Top {top_n} titres par volume moyen",
            labels={'titre': 'Titre', 'Volume_moyen': 'Volume moyen'},
            color='Volume_moyen',
            color_continuous_scale='Viridis',
             orientation='h',
             text = 'Volume_moyen'
        )

        col1.plotly_chart(fig, use_container_width=True)
        col2.plotly_chart(figV, use_container_width=True)

        st.divider()

        st.write("### rendement du jour par titre")
        rendement = rendement_jours(data.get_data_total(mois=1))
        st.dataframe(rendement)
        
        
    



    
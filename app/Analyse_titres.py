import streamlit as st 
import data as data 
import Metrics as Metrics
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def afficher_onglet2():
    
    """
    Affiche l'onglet 2 de l'application Streamlit pour l'analyse des titres.
    """
    st.title("📈 Analyse des Titres (Actions) BRVM")

    with st.expander("⚙️ Configuration des parametres"):
        col1, col2, col3, col4 = st.columns([1, 1, 1,1])

        titres = col1.selectbox("Selectionné un titre", data.get_symbols())
        rf = col2.number_input("Taux sans risque", min_value=0.0, max_value=1.0, value=0.035, step=0.01)
        seuil = col3.number_input("Seuil de rendement", min_value=0.0, max_value=1.0, value=0.01, step=0.01)
        mois = col4.number_input("Nombre de mois", min_value=1, max_value=100, value=12, step=1)

    st.markdown("### ⚙️ Lancer l'analyse")
    if st.button("🚀 Exécuter l'analyse", use_container_width=True, key="run_analysis"):
        titres_data = Metrics.stat(data.get_data(titres, mois=mois), rf, seuil)

        st.write("### Visualisation des données")

        col1, col2 = st.columns([1, 1])
        fig_cloture= px.line(titres_data[5], title=f"Evolution du prix de l'action {titres}", labels={"value": "Prix de Clôture", "index": "Date"})
        #st.plotly_chart(fig)

        fig_rendement = px.line(titres_data[0], title=f"Évolution du rendement du { titres}", labels={"value": "rendement", "index": "Date"})
        #st.plotly_chart(fig_price)
        col1.plotly_chart( fig_cloture, use_container_width=True)
        col2.plotly_chart(fig_rendement , use_container_width=True)


        st.divider()
        st.write("### Metriques de performance")

        col1, col2, col3, col4= st.columns([1, 1, 1,1])
        col1.metric("Rendement", f"{titres_data[1]:.2%}")
        col2.metric("Volatilité", f"{titres_data[2]:.2%}")
        col3.metric("Sharpe Ratio", f"{titres_data[3]:.2f}")
        col4.metric(f"Probabilité > {seuil}", f"{titres_data[4]:.4%}")
        
        st.divider()
        st.write("### Metriques des liquidités")
        nombre, montant ,Volume = Metrics.get_stat_transaction(data.get_data(titres, mois=mois))

        fig_volume= px.line(Volume , title=f"Evolution du volume de transaction {titres}", labels={"value": "Volume ", "index": "Date"})

        col1, col2 = st.columns([1, 2])
        col1.metric("Nombre de transactions", nombre)
        col1.metric("Montant total des transactions", f"{ montant:.2f} FCFA")
        col1.metric("Liquidité (Fourchette moyenne)", f"{Metrics.Low_hight(data.get_data(titres, mois=mois)):.2%}")
        col1.metric("Estimation du bid-ask spread implicite", f"{Metrics.corwin_schultz(data.get_data(titres, mois=mois)):.2%}")
        col2.plotly_chart( fig_volume, use_container_width=True)

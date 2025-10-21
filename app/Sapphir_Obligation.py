import pandas as pd
import streamlit as st
import plotly.express as px
from data_saphir import saphir_obligation
from Metrics_Obli import repartission_obligation
from datetime import date


def resume_Obligation():
    """Affiche l'onglet d'analyse des obligations dans l'application Streamlit."""
    
    # --- Chargement des données ---
    try:
        all_data = pd.read_excel("data/Classeur1.xlsx", sheet_name=None)
        obligations = all_data.get("Obligations", pd.DataFrame())
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {e}")
        return

    if obligations.empty:
        st.warning("Aucune donnée d'obligation disponible dans le fichier.")
        return
    
    obligations = obligations.dropna(how="all")

    aujourd_hui = date.today()

    # --- Paramètres de configuration ---
    with st.expander("⚙️ Configuration des paramètres"):

        col1, col2 = st.columns(2)
        date_evaluation = col1.date_input("Date d'évaluation", value= aujourd_hui, key="date_eval")

        taux_sr = col2.number_input(
            "Taux sans risque", 
            min_value=0.0, 
            max_value=1.0, 
            value=0.065, 
            step=0.001
        )

    # --- Calculs principaux ---
    obligations_calc, df_resume = saphir_obligation(obligations, date_evaluation)

    # --- Indicateurs synthétiques ---
    col1, col2 = st.columns(2)
    col1.metric("Valorisation Totale", f"{df_resume['Valorisation_totale'].sum():,.0f} FCFA")
    col2.metric("Plus/Moins-Value Totale", f"{df_resume['Plus_Moins_Value_totale'].sum():,.0f} FCFA")

    # --- Répartition par émetteur ---
    composition_emetteur = repartission_obligation(obligations_calc)

    fig_repartition = px.pie(
        composition_emetteur,
        names=composition_emetteur.index,
        values=composition_emetteur.values,
        title="Répartition par Émetteur",
        hole=0.4
    )
    fig_repartition.update_traces(textinfo="percent+label")

    st.plotly_chart(fig_repartition, use_container_width=True)

    '''# --- Détail des résultats ---
    st.subheader("📊 Détail des obligations")
    st.dataframe(df_resume, use_container_width=True)
    '''
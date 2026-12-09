import streamlit as st
import pandas as pd
import plotly.express as px
from Simul import monte_carlo_portefeuille, Data_portefeuille

from datetime import date

from pathlib import Path

DATA = Path(__file__).parent / "data"  # chemins indépendants du dossier de lancement

def resume_simulation():

    # --- Chargement des données ---
  
    all_data = pd.read_excel(str(DATA / "Classeur1.xlsx"), sheet_name=None)
    secteur = pd.read_csv(str(DATA / "Actions _BRVM.csv"), sep=';', encoding='latin1')
    cours = pd.read_csv(str(DATA / "data_Action.csv"), sep=';', encoding='latin1')

    Action = all_data['Action']
    Banque = all_data['Banque']
    obligation = all_data['Obligations'].fillna(0)
    #aujourd_hui = date.today()
    Action_copy = Action.copy()

    Titres_Portefeuille = Action['SYMBOLE']

    #aujourd_hui = date.today()
    # --- Configuration des paramètres ---
    with st.expander("⚙️ Ajuster les titres au portefeuille Action et les paramètres de simulation", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        modif_portefeuille = col1.checkbox('Cocher pour Modifier le portefeuille', key='modif_portefeuille44')
        if modif_portefeuille:
            choix_titres = col1.multiselect("Sélectionner Des Titres", options= Titres_Portefeuille, key="selected_titles44")
            for titre in choix_titres:
                  
                  index_titre = Action.index[Action["SYMBOLE"] == titre].tolist()[0]
                  new_quantite = col1.number_input(f"Nouvelle quantité pour {titre}", value=Action.at[index_titre, 'Quantité'])
                  new_prix_achat = col1.number_input(f"Nouveau prix d'achat pour {titre}", value=Action.at[index_titre, 'CMP'])
                  Action_copy.at[index_titre, 'Quantité'] = new_quantite
                  Action_copy.at[index_titre, 'CMP'] = new_prix_achat
                  Action_copy.at[index_titre, 'Montant'] = new_prix_achat * new_quantite

        N_SIMULATIONS = col2.number_input("Nombre de simulations", min_value=1, value=1000)
        N_DAYS = col2.number_input("Nombre de jours à simuler", min_value=1, value=30)
        USE_LOG_RETURNS = col3.checkbox("Utiliser rendements logarithmiques", value=True)
        USE_GBM_CORRECTION = col3.checkbox("Correction GBM", value=False)
        RANDOM_SEED = col4.number_input("Seed aléatoire", value=0)
        chk = col4.checkbox('Affiché Portefeuille Actuel', value=False, key='current_portfolio440')


        
    

    
    
    if st.button("🚀 Exécuter l'analyse", use_container_width=True, key="run_analysis44"):
        
        # ---- Portefeuille Actuel ----
        


        #st.dataframe(Action)
        #st.dataframe(Action_copy)


        prices_, quantites, montants, cout_Acqui, last_prices = Data_portefeuille(Action_copy,secteur, cours)
        prices_1, quantites_1, montants_1, cout_Acqui_1, last_prices = Data_portefeuille(Action,secteur, cours)

        st.title("📊 Données du Portefeuille Actuel")


        # Affichage des données du portefeuille
        
        if chk:
            st.dataframe(Action)
            st.title("📊 Données du Portefeuille Modifié")
            st.dataframe(Action_copy)

        Valeur_totale_modifiee = (last_prices * quantites_1).sum()
     



        # --- Simulation de Monte Carlo ---
        trajectoires, stats = monte_carlo_portefeuille(Action_copy,secteur, cours ,N_SIMULATIONS=N_SIMULATIONS, N_DAYS=N_DAYS,  USE_LOG_RETURNS=USE_LOG_RETURNS,
                                  USE_GBM_CORRECTION=USE_GBM_CORRECTION,RANDOM_SEED=RANDOM_SEED, max_daily_return=0.075)
        
        
        # --- Affichage des résultats ---
        df_traj = pd.DataFrame(trajectoires.T, index=range(1, N_DAYS+1))
        df_traj = df_traj.reset_index().melt(id_vars="index", var_name="Simulation", value_name="Valeur")
        df_traj.rename(columns={"index": "Jour"}, inplace=True)

        fig2 = px.line(df_traj, x="Jour", y="Valeur", color="Simulation",
                    title=f"Trajectoires simulées du portefeuille ({N_SIMULATIONS} simulations)",
                    line_group="Simulation")

        # Ajuster l'opacité et cacher la légende
        fig2.update_traces(line=dict(width=1), opacity=0.3, showlegend=False)

        st.plotly_chart(fig2, use_container_width=True)

         # Histogramme P&L
        # ---------------------------
        pnl = trajectoires[:, -1] - stats["valeur_initiale"]
        df_pnl = pd.DataFrame({"P&L": pnl})
        fig1 = px.histogram(df_pnl, x="P&L", nbins=50, title="Distribution des P&L du portefeuille",
                            labels={"P&L": "P&L"}, marginal="box", opacity=0.7)
        st.plotly_chart(fig1, use_container_width=True)

        # Affichage des statistiques
        st.title("💹 Dashboard Monte-Carlo du Portefeuille")

        # ---------------------------
        # KPI principaux
        # ---------------------------
        pnl = trajectoires[:, -1] - stats["valeur_initiale"]
        

        st.markdown("""
        <style>
        .metric-card {
            padding: 18px 25px;
            border-radius: 12px;
            background-color: #f2f2f2; /* gris clair élégant */
            box-shadow: 0px 3px 10px rgba(0,0,0,0.10);
            text-align: center;
            margin-bottom: 10px;
        }
        .metric-title {
            font-size: 14px;
            color: #444;
            font-weight: 500;
            margin-bottom: 5px;
        }
        .metric-value {
            font-size: 26px;
            color: #c90000;
            font-weight: 700;
        }
        </style>
        """, unsafe_allow_html=True)


        def metric_card(label, value):
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )


        # Layout
        col1, col2, col3 = st.columns(3)

        with col1:
            metric_card("Valeur initiale", f"{stats['valeur_initiale']:,.0f} FCFA")
            metric_card("Valuer apres modification", f"{Valeur_totale_modifiee:,.0f} FCFA")

        with col2:
            metric_card("Volatilité", f"{stats['volatilite']:,.0f}")

        with col3:
            metric_card("Probabilité de gain", f"{stats['prob_gain']*100:.2f} %")

       


        

        """
            
            st.metric("Valuer apres modification", f"{Valeur_totale_modifiee:,.0f} FCFA")
            st.metric("Valeur finale moyenne", f"{stats['valeur_moyenne']:,.0f} FCFA")

            st.metric("P&L moyen", f"{pnl.mean():,.0f} FCFA")
            st.metric("VaR 95%", f"{stats['VaR_95']:,.0f} FCFA")

            st.metric("Probabilité de perte", f"{stats['prob_perte']*100:.2f} %")
             """

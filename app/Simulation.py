import streamlit as st
import pandas as pd
import plotly.express as px


from datetime import date

def resume_simulation():

    # --- Chargement des données ---
  
    all_data = pd.read_excel('data/Classeur1.xlsx', sheet_name=None)
    secteur = pd.read_csv('data/Actions _BRVM.csv', sep=';', encoding='latin1')
    cours = pd.read_csv('data/data_Action.csv', sep=';', encoding='latin1')

    Action = all_data['Action']
    Banque = all_data['Banque']
    obligation = all_data['Obligations'].fillna(0)
    aujourd_hui = date.today()
    Action_copy = Action.copy()

    Titres_Portefeuille = Action['SYMBOLE']

    aujourd_hui = date.today()
    # --- Configuration des paramètres ---
    with st.expander("⚙️ Ajuster les titres au portefeuille Action"):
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

    if st.button("🚀 Exécuter l'analyse", use_container_width=True, key="run_analysis44"):
        
        # ---- Portefeuille Actuel ----

        st.dataframe(Action)
        st.dataframe(Action_copy)
        

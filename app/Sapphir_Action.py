import streamlit as st 
import pandas as pd 
from data_saphir import recap_par_secteur, recap_par_secteur_Action,saphir_Action, get_Sapphir_poids, get_Sapphir_metrics     
import plotly.express as px
from Metrics import stat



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
    Secteur_Action = Secteur['SECTEUR'].unique()

    poids = get_Sapphir_poids(Titre_Action)



    if st.button("Lancer"):

        fig1 = px.pie(Secteur, names='SECTEUR', values='Allocation (%)', title="Répartition par Secteur")
        st.dataframe(Secteur)
        st.plotly_chart(fig1, use_container_width=True)
        st.dataframe(get_Sapphir_metrics(Titre_Action, Cours), use_container_width=True)
 

    choix = st.selectbox("Choisir un secteur", Secteur_Action, key="secteur_action")

    Action_du_secteur = Titre_Action[Titre_Action['SECTEUR'] == choix]

    if st.checkbox("Afficher le tableau"):
        st.dataframe(Action_du_secteur, use_container_width=True)
    
    Action_du_secteur_0 = recap_par_secteur_Action(Action_du_secteur)


    Actions_sg_par_sectur = Action_du_secteur['Valorisation'].astype(float).sum()
    st.metric(f"Valorisation totale des titres du secteur {choix} (FCFA)", f"{Actions_sg_par_sectur:,.0f}".replace(",", " "))


    if st.checkbox("Afficher le tableau récapitulatif"):
        st.dataframe(Action_du_secteur_0, use_container_width=True)
    fig2 = px.pie(Action_du_secteur_0, names='Titre', values='Allocation (%)', title="Allocaton par Titre",color='Rendement (%)')
   

    fig3 = px.bar(
            Action_du_secteur_0.sort_values('Rendement (%)', ascending=True),
            y='Titre',
            x='Rendement (%)',
            title=f"Rendement par Titre dans le secteur {choix}",
            labels={'titre': 'Titre', 'rendement': 'Rendement (%)'},
            color='Rendement (%)',
            color_continuous_scale='Viridis',
             orientation='h'
        )
    
  
    col1, col2 = st.columns([1, 1])
    col1.plotly_chart(fig3, use_container_width=True)
    col2.plotly_chart(fig2, use_container_width=True)

    st.divider()

    st.title(f"Analyse des titres du secteur {choix}")
    Action__secteur = Action_du_secteur['SYMBOLES'].unique()

    

    with st.expander("Sélectionner un Titre pour voir son évolution"):

        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            titre_choisi = st.selectbox("Choisir un Titre", Action__secteur, key="titre_action")
        with col2:
           date_debut = st.date_input("Date de début pour le graphique", value=pd.to_datetime('01-01-2025', dayfirst=True), key="date_debut_action")
           date_fin = st.date_input("Date de fin pour le graphique", value=pd.to_datetime('01-10-2025', dayfirst=True), key="date_fin_action")
        with col3:
            rf = st.number_input("Taux sans risque", min_value=0.0, max_value=1.0, value=0.065, step=0.001, key="rf_action")
            seuil = st.number_input("Seuil de rendement", min_value=0.0, max_value=1.0, value=0.05, step=0.001, key="seuil_action")

    # Filtrer les données pour le titre choisi
    cours_action = Cours[ (Cours['symbole'] == titre_choisi)]
    # Convertir la colonne 'date' en datetime et trier les données par date

    cours_action['date'] = pd.to_datetime(cours_action['date'], dayfirst=True)
    cours_action = cours_action.sort_values(by="date")
    # Filtrer les données en fonction des dates sélectionnées
    date_debut = pd.to_datetime(date_debut)
    date_fin = pd.to_datetime(date_fin)
    cours_action = cours_action[(cours_action['date'] >= date_debut) & (cours_action['date'] <= date_fin)]
    # Créer le graphique avec Plotly Express
    fig_cours = px.line(cours_action, x='date', y='cloture', title=f"Cours de l'action {titre_choisi} au fil du temps")
    #st.plotly_chart(fig_cours, use_container_width=True)



    st.write("### Statistiques du titre")

    # Conversion des autres colonnes en numérique
    cols_to_convert = [col for col in cours_action.columns if col not in ['date', 'symbole']]
    cours_action[cols_to_convert] = cours_action[cols_to_convert].apply(pd.to_numeric, errors='coerce')
    cours_action = cours_action.sort_values(by="date")

    stats = stat(cours_action, rf, seuil)


    # Affichage des statistiques
    col1, col2 = st.columns([5, 1])
    col1.plotly_chart(fig_cours, use_container_width=True)
    col2.metric("Rendement de la période", f"{stats[1]*100:.2f}%")
    col2.metric("Volatilité", f"{stats[2]:.2f}")
    col2.metric("Sharpe Ratio", f"{stats[3]:.2f}")
    col2.metric(f"Probabilité rendement > {seuil}", f"{stats[4]:.4f}")

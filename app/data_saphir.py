import pandas as pd 
#import numpy as np 
import openpyxl




def saphir_Action(Cours, secteur, Action, dateC):
    # Si Action est vide, retourner un DataFrame avec valorisation 0
    if Action.empty:
        return pd.DataFrame({'Valorisation': [0]})

    else:


    # --- Nettoyage ---
        Action.fillna(0, inplace=True)

        # 1. Associer le secteur et la correspondance des symboles
        Action = Action.merge(
            secteur[['SYMBOLE', 'SECTEUR', 'SYMBOLES']],
            on='SYMBOLE',
            how='left'
        )

        # Convertir les dates
        Cours['date'] = pd.to_datetime(Cours['date'], dayfirst=True)
        date_cible = pd.to_datetime(dateC, dayfirst=True)

        # Filtrer le dernier cours disponible pour chaque symbole
        Cours_sorted = Cours.sort_values(['symbole', 'date'])
        Cours_filtre = Cours_sorted[Cours_sorted['date'] <= date_cible]
        resultat = Cours_filtre.groupby('symbole').tail(1)

        # Valorisation
        valorisation = []
        for _, row in Action.iterrows():
            symbole = row['SYMBOLES']
            quantite = pd.to_numeric(row['Quantité'], errors='coerce')
            cours = resultat[resultat['symbole'] == symbole]
            prix = float(cours['cloture'].values[0]) if not cours.empty else 0
            valorisation.append(quantite * prix)

        Action['Valorisation'] = valorisation

    return Action





def saphir_obligation(obligation, dateC):
    # --- Nettoyage ---
    obligation = obligation.copy()
    obligation.rename(columns=lambda x: x.strip(), inplace=True)
    obligation.fillna(0, inplace=True)

    # --- Conversion des dates ---
    obligation['date_emission'] = pd.to_datetime(obligation['date_emission'], dayfirst=True)  # date d'émission
    obligation['date_echeance'] = pd.to_datetime(obligation['date_echeance'], dayfirst=True)
    obligation['date_acquision'] = pd.to_datetime(obligation['date_acquision'], dayfirst=True)

    date_eval = pd.to_datetime(dateC, dayfirst=True)

    # --- Calcul des jours courus (base annuelle) ---
    obligation['jours_courus'] = (date_eval - obligation['date_acquision']).dt.days % 365

    # --- Intérêts courus ---
    obligation['interets_courus'] = (
        obligation['Cours'] * obligation['Taux'] * obligation['jours_courus'] / 365
    ) * obligation['Quantité']

    # --- Valorisation ---
    obligation['Valorisation'] = obligation['Cours'] * obligation['Quantité'] + obligation['interets_courus']

    # --- Performance ---
    obligation['Montant_initial'] = obligation['Quantité'] * obligation['CMP']
    obligation['Plus_Moins_Value'] = obligation['Valorisation'] - obligation['Montant_initial']
    obligation['Performance_%'] = (obligation['Valorisation'] / obligation['Montant_initial'] - 1) * 100

    # --- Exclure les obligations échues ---
    obligation = obligation[obligation['date_echeance'] > date_eval]

    obligation['Poids (%)'] = (
        obligation['Valorisation'] / obligation['Valorisation'].sum() * 100
    )

    Performance_totale = (
        (obligation['Poids (%)']/100 * obligation['Performance_%']).sum()
    )

    # --- Résumé global ---
    resume = pd.DataFrame({
        'Valorisation_totale': [obligation['Valorisation'].sum()],
        'Plus_Moins_Value_totale': [obligation['Plus_Moins_Value'].sum()],
        'Performance_Total_%': [Performance_totale]
    })

    return obligation, resume
 


def saphir_Banque(Banque):
    Banque['% de l\'actif net'] =  pd.to_numeric(Banque['% de l\'actif net'], errors='coerce')
    return Banque






""""""""""""""""""""""""""""""""""""""""""""""""

"""""

def get_allocation(Titre_Action,liquidite,Titre_Obligation):

    Montant_action =Titre_Action['Valorisation'].sum()
    Montant_obligation = Titre_Obligation['Valorisation'].sum()
    Montant_liquidite = liquidite['Solde'].sum()

    Actifs_sous_gestion = Montant_action + Montant_obligation + Montant_liquidite

    # Construire un DataFrame récapitulatif des montants par classe d'actifs
    classes = ['Action', 'Obligation', 'Liquidité']
    montants = [Montant_action, Montant_obligation, Montant_liquidite]
    allocation = [Montant_action/Actifs_sous_gestion*100, Montant_obligation/Actifs_sous_gestion*100, Montant_liquidite/Actifs_sous_gestion*100]

    recap = pd.DataFrame({'Actifs': classes, 'Montant FCAF': montants, 'Allocation %':allocation })
    # Formater les montants avec séparateur de milliers
    recap['Montant FCAF'] = recap['Montant FCAF'].apply(lambda x: f"{x:,.0f}".replace(",", " "))
    



    return recap
"""""

def get_allocation(Titre_Action, liquidite, Titre_Obligation, allocation_cible=None):
    Montant_action = Titre_Action['Valorisation'].sum()
    Montant_obligation = Titre_Obligation['Valorisation'].sum()
    Montant_liquidite = liquidite['Solde'].sum()

    Actifs_sous_gestion = Montant_action + Montant_obligation + Montant_liquidite

    # Construire un DataFrame récapitulatif
    classes = ['Action', 'Obligation', 'Liquidité']
    montants = [Montant_action, Montant_obligation, Montant_liquidite]
    allocations = [Montant_action / Actifs_sous_gestion * 100,
                   Montant_obligation / Actifs_sous_gestion * 100,
                   Montant_liquidite / Actifs_sous_gestion * 100]

    recap = pd.DataFrame({
        'Actifs': classes,
        'Montant FCAF': montants,
        'Allocation %': allocations
    })

    # Vérification stricte de conformité + action
    if allocation_cible:
        cible_list, ecart_list, conformite, action = [], [], [], []
        for i, row in recap.iterrows():
            cible = allocation_cible.get(row['Actifs'], None)
            if cible is not None:
                ecart = row['Allocation %'] - cible
                cible_list.append(cible)
                ecart_list.append(round(ecart, 2))

                if round(row['Allocation %'], 2) == round(cible, 2):
                    conformite.append("✅ Conforme")
                    action.append("Aucune action")
                elif ecart > 0:
                    conformite.append("❌ Non conforme")
                    action.append("Vendre")
                else:
                    conformite.append("❌ Non conforme")
                    action.append("Acheter")
            else:
                cible_list.append("N/A")
                ecart_list.append("N/A")
                conformite.append("⚠️ Pas de cible")
                action.append("N/A")

        #recap["Allocation cible %"] = cible_list
        recap["Écart %"] = ecart_list
        recap["Conformité"] = conformite
        recap["Action recommandée"] = action

    # Formater les montants pour affichage
    recap['Montant FCAF'] = recap['Montant FCAF'].apply(lambda x: f"{x:,.0f}".replace(",", " "))

    return recap




def get_actif_sous_gestion(Titre_Action,liquidite,Titre_Obligation):

    Montant_action =Titre_Action['Valorisation'].sum()
    Montant_obligation = Titre_Obligation['Valorisation'].sum()
    Montant_liquidite = liquidite['Solde'].sum()

    Actifs_sous_gestion = Montant_action + Montant_obligation + Montant_liquidite

    return Actifs_sous_gestion



import pandas as pd

def recap_par_secteur(Action):
    """
    Calcule la valorisation, l'allocation et le rendement par secteur.
    
    Action : DataFrame avec colonnes 'SECTEUR', 'Valorisation', 'Montant'
    Retourne un DataFrame récapitulatif formaté pour affichage.
    """

    # S'assurer que les colonnes existent
    for col in ['SECTEUR', 'Valorisation', 'Montant']:
        if col not in Action.columns:
            Action[col] = 0

    # Cas où Action est vide ou sans valeur
    if Action.empty or Action['Valorisation'].sum() == 0:
        return pd.DataFrame([{
            'SECTEUR': 0,
            'Valorisation': 0,
            'Montant initial': 0,
            'Allocation (%)': 0,
            'Rendement (%)': 0
        }])

    # Calcul par secteur
    secteurs = Action['SECTEUR'].unique()
    recap_data = []

    actif_total = Action['Valorisation'].sum()

    for secteur in secteurs:
        mask = Action['SECTEUR'] == secteur
        val_secteur = Action.loc[mask, 'Valorisation'].sum()
        montant_secteur = Action.loc[mask, 'Montant'].sum()
        allocation = val_secteur / actif_total * 100 if actif_total != 0 else 0
        rendement = (val_secteur / montant_secteur - 1) * 100 if montant_secteur != 0 else 0

        recap_data.append({
            'SECTEUR': secteur,
            'Valorisation': val_secteur,
            'Montant initial': montant_secteur,
            'Allocation (%)': allocation,
            'Rendement (%)': rendement
        })

    recap_secteur = pd.DataFrame(recap_data)

    # Formater pour affichage
    recap_secteur_affichage = recap_secteur.copy()
    recap_secteur_affichage['Valorisation'] = recap_secteur_affichage['Valorisation'].apply(lambda x: f"{x:,.0f}".replace(",", " "))
    recap_secteur_affichage['Montant initial'] = recap_secteur_affichage['Montant initial'].apply(lambda x: f"{x:,.0f}".replace(",", " "))
    recap_secteur_affichage['Allocation (%)'] = recap_secteur_affichage['Allocation (%)'].round(2)
    recap_secteur_affichage['Rendement (%)'] = recap_secteur_affichage['Rendement (%)'].round(2)

    return recap_secteur_affichage





def recap_par_secteur_Action(Action):
    """
    Calcule la valorisation, l'allocation et le rendement par secteur
    Action : DataFrame avec colonnes 'SECTEUR', 'Valorisation', 'Montant'
    Retourne un DataFrame récapitulatif formaté pour affichage.

    """
    

    recap_data = []

    actif_total = Action['Valorisation'].sum()  # Total général

    for titre in Action['Titre'].unique():
        # Filtrer les lignes du secteur
        mask = Action['Titre'] == titre
        val_Action = Action.loc[mask, 'Valorisation'].sum()
        montant_Action = Action.loc[mask, 'Montant'].sum()
        allocation = val_Action / actif_total * 100
        rendement = (val_Action / montant_Action - 1) * 100

        recap_data.append({
            'Titre': titre,
            'Valorisation': val_Action,
            'Montant initial': montant_Action,
            'Allocation (%)': allocation,
            'Rendement (%)': rendement
        })

    # Créer le DataFrame récapitulatif
    recap_Action = pd.DataFrame(recap_data)

    # Formater pour affichage
    recap_Action_affichage = recap_Action.copy()
    recap_Action_affichage['Valorisation'] = recap_Action_affichage['Valorisation'].apply(lambda x: f"{x:,.0f}".replace(",", " "))
    recap_Action_affichage['Montant initial'] = recap_Action_affichage['Montant initial'].apply(lambda x: f"{x:,.0f}".replace(",", " "))
    recap_Action_affichage['Allocation (%)'] = recap_Action_affichage['Allocation (%)'].round(2)
    recap_Action_affichage['Rendement (%)'] = recap_Action_affichage['Rendement (%)'].round(2)

    return recap_Action_affichage



def get_Sapphir_poids(data):

    Montant_T = data['Montant'].sum()
    Poids = data['Montant'] / Montant_T
    data['Poids'] = Poids

    return data[['Titre', 'SYMBOLES', 'Poids']]



def get_Sapphir_metrics(data, Action):

    rendement = pd.DataFrame()

    data_titre = pd.DataFrame()


    cols_to_convert = [col for col in Action.columns if col not in ['date', 'symbole']]
    Action[cols_to_convert] = Action[cols_to_convert].apply(pd.to_numeric, errors='coerce')
    Action = Action.sort_values(by="date")

    for titre in data['SYMBOLES'].unique():

        df_titre = Action[Action['symbole'] == titre].sort_values(by='date')
        df_titre['date'] = pd.to_datetime(df_titre['date'], dayfirst=True)
        df_titre=  df_titre.set_index('date')

        data_titre[titre] = df_titre['cloture'].astype(float)

        data_titre.fillna(method='ffill', inplace=True)

        rendement[titre] = df_titre['cloture'].pct_change()

    rendement.dropna(how='any', inplace=True)

    return rendement


def rendement_periode(Titre_action, Cours,date_debut,date_fin):
    """
    Calcule le rendement sur la période [date_debut, date_fin] pour chaque titre listé
    dans `Titre_action['SYMBOLES']` en utilisant la colonne 'cloture' de `Cours`.

    Retourne une pandas.Series indexée par symbole avec le rendement (float) ou NaN
    si les données sont insuffisantes.
    """

    # convertir les colonnes numériques
    cols_to_convert = [col for col in Cours.columns if col not in ['date', 'symbole']]
    Cours[cols_to_convert] = Cours[cols_to_convert].apply(pd.to_numeric, errors='coerce')

    # normaliser et convertir les bornes de date
    date_debut = pd.to_datetime(date_debut, dayfirst=True)
    date_fin = pd.to_datetime(date_fin, dayfirst=True)

    results = {}

    for titre in Titre_action['SYMBOLES'].unique():
        df_titre = Cours[Cours['symbole'] == titre].copy()
        if df_titre.empty:
            results[titre] = float('nan')
            continue

        df_titre['date'] = pd.to_datetime(df_titre['date'], dayfirst=True)
        df_titre = df_titre.sort_values(by='date').set_index('date')

        # Sélection par index (datetime)
        try:
            cours_action = df_titre.loc[date_debut:date_fin]
        except Exception:
            # si le slice échoue pour une raison quelconque
            cours_action = df_titre[(df_titre.index >= date_debut) & (df_titre.index <= date_fin)]

        # Vérifier qu'on a au moins une valeur 'cloture' en début et fin
        if cours_action.empty or 'cloture' not in cours_action.columns:
            results[titre] = float('nan')
            continue

        # utiliser les premières et dernières valeurs valides de 'cloture'
        cloture = cours_action['cloture'].dropna()
        if cloture.empty:
            results[titre] = float('nan')
            continue

        start = cloture.iloc[0]
        end = cloture.iloc[-1]

        if pd.isna(start) or start == 0:
            results[titre] = float('nan')
        else:
            results[titre] = end / start - 1

    # retourner une Series (facile à afficher ou convertir en DataFrame)
    return pd.DataFrame(results.items(), columns=['Symbole', f'Rendement {date_debut.date()}_{date_fin.date()}'])



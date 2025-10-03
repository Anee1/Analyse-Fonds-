
import pandas as pd
import streamlit as st


def get_symbols(): 
    data = pd.read_csv(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/data_Action.csv',sep = ';')

    return data['symbole'].unique()
'''
def get_data(titre):
    df = pd.read_sql("SELECT * FROM cotations", con=db.conn)
    # Récupérer la data d'un titre spécifique
    Titres = df[df['symbole'] == titre]
    return Titres
'''

def get_data(titre, mois=12):
    data = pd.read_csv(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/data_Action.csv',sep = ';')

    Titres = data[data['symbole'] == titre]
    if mois is not None:
        # Conversion de la colonne date en datetime
        Titres['date'] = pd.to_datetime(Titres['date'], dayfirst=True)
        date_limite = pd.Timestamp.today() - pd.DateOffset(months=mois)
        Titres = Titres[Titres['date'] >= date_limite]
    # Conversion des autres colonnes en numérique
    cols_to_convert = [col for col in Titres.columns if col not in ['date', 'symbole']]
    Titres[cols_to_convert] = Titres[cols_to_convert].apply(pd.to_numeric, errors='coerce')
    Titres = Titres.sort_values(by="date")
    return Titres


def get_data_total(mois=12):
    data = pd.read_csv(r'C:/Users/marce/OneDrive/Desktop/glo_Dossier/Analyse/data_Action.csv',sep = ';')
    if mois is not None:
        # Conversion de la colonne date en datetime
        data['date'] = pd.to_datetime(data['date'], dayfirst=True)
        date_limite = pd.Timestamp.today() - pd.DateOffset(months=mois)
        Titres = data[data['date'] >= date_limite]
    else:
        Titres = data
    # Conversion des autres colonnes en numérique
    cols_to_convert = [col for col in Titres.columns if col not in ['date', 'symbole']]
    Titres[cols_to_convert] = Titres[cols_to_convert].apply(pd.to_numeric, errors='coerce')
    Titres = Titres.sort_values(by="date")
    return Titres



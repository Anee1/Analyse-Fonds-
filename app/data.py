
import pandas as pd
import streamlit as st

DATA_FILE = 'data/data_Action.csv'

def get_symbols():
    """
    Retourne la liste des symboles uniques dans le fichier data_Action.csv
    """
    data = pd.read_csv(DATA_FILE, sep=';')
    return data['symbole'].unique()

def _load_data(mois=None):
    """
    Charge les données depuis CSV et filtre par mois si nécessaire.
    """
    data = pd.read_csv(DATA_FILE, sep=';')
    data['date'] = pd.to_datetime(data['date'], dayfirst=True)

    if mois is not None:
        date_limite = pd.Timestamp.today() - pd.DateOffset(months=mois)
        data = data[data['date'] >= date_limite]

    # Conversion sécurisée des colonnes numériques
    cols_to_convert = [c for c in data.columns if c not in ['date', 'symbole']]
    data[cols_to_convert] = data[cols_to_convert].apply(pd.to_numeric, errors='coerce')

    return data.sort_values('date')

def get_data(titre, mois=12):
    """
    Retourne les données filtrées pour un titre spécifique et sur les derniers 'mois'.
    """
    data = _load_data(mois)
    return data[data['symbole'] == titre]

def get_data_total(mois=12):
    """
    Retourne toutes les données filtrées sur les derniers 'mois'.
    """
    return _load_data(mois)

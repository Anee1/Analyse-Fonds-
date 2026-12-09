import pandas as pd
import streamlit as st

from pathlib import Path

DATA = Path(__file__).parent / "data"  # chemins indépendants du dossier de lancement

DATA_FILE = str(DATA / "data_Action.csv")


@st.cache_data(show_spinner="Chargement des cours…")
def _lire_cours() -> pd.DataFrame:
    data = pd.read_csv(DATA_FILE, sep=';')
    data['date'] = pd.to_datetime(data['date'], dayfirst=True)
    # Conversion sécurisée des colonnes numériques
    cols_to_convert = [c for c in data.columns if c not in ['date', 'symbole']]
    data[cols_to_convert] = data[cols_to_convert].apply(pd.to_numeric, errors='coerce')
    return data.sort_values('date')


def get_symbols():
    """Liste des symboles du fichier data_Action.csv, triés."""
    return sorted(_lire_cours()['symbole'].unique())


def date_dernier_cours() -> pd.Timestamp:
    return _lire_cours()['date'].max()


def _load_data(mois=None):
    """
    Charge les données et garde les 'mois' derniers mois.
    La période se compte à partir du dernier cours disponible (et non de la date du jour),
    pour que l'analyse reste juste même si le fichier n'est pas à jour.
    """
    data = _lire_cours()
    if mois is not None:
        date_limite = data['date'].max() - pd.DateOffset(months=mois)
        data = data[data['date'] >= date_limite]
    return data


def get_data(titre, mois=12):
    """Données d'un titre sur les 'mois' derniers mois."""
    data = _load_data(mois)
    return data[data['symbole'] == titre]


def get_data_total(mois=12):
    """Données de tous les titres sur les 'mois' derniers mois."""
    return _load_data(mois)

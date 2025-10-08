import pandas as pd
import numpy as np
import datetime



def stat(titres, rf=0.065, seuil=0.01):
    """
    prices: pd.Series ou liste des prix
    risk_free_rate: taux sans risque annuel (ex: 0.02 pour 2%)
    seuil: rendement seuil à tester (ex: 0.01 pour 1%)
    """
    titres['date'] = pd.to_datetime(titres['date'], dayfirst=True)
    titres =  titres.set_index('date')
    titres = titres.sort_values(by="date")

    titre = titres['cloture']
    returns = titre.pct_change().dropna()
    
    rendement_moyen = returns.mean()

    rendement_periode = (titre.iloc[-1] / titre.iloc[0]) - 1

    volatilite = returns.std()

    sharpe_ratio = (rendement_moyen - rf/252) / volatilite if volatilite != 0 else np.nan

    # Proba que le rendement soit supérieur au seuil
    proba_sup_seuil = (returns > seuil).mean()
    
    return returns,  rendement_periode, volatilite, sharpe_ratio, proba_sup_seuil,titre


def get_stat_transaction(titres):
    """
    titres: DataFrame contenant les données des titres
    mois: Nombre de mois pour filtrer les transactions (optionnel)
    """
    titres['date'] = pd.to_datetime(titres['date'], dayfirst=True)
    titres =  titres.set_index('date')
    titres = titres.sort_values(by="date")

    Volume = titres['volume']

    nombre_transactions = Volume.sum()
    montant_total = (titres['cloture'] * Volume).sum()

    return nombre_transactions, montant_total, Volume

def Low_hight(titres):
    lw = (titres['haut'] - titres['bas']) / titres['haut']
    return lw.mean()

def corwin_schultz(titres):

    """
    Estimation du bid-ask spread implicite selon Corwin & Schultz (2012)
    Paramètres
    ----------
    data : DataFrame avec colonnes 'haut' et 'bas'
           Les données doivent être classées par date croissante.
    Retour
    ------
    Series : Spread implicite (%) par date
    """


    high = titres['haut']
    low = titres['bas']

    # Étape 1 : ln(H/L)^2
    ln_HL = (np.log(high / low)) ** 2

    # Étape 2 : Beta (somme sur 2 jours)
    beta = ln_HL + ln_HL.shift(1)

    # Étape 3 : Gamma (max des hauts sur min des bas entre deux jours)
    high_shift = high.shift(1)
    low_shift = low.shift(1)
    gamma = (np.log(np.maximum(high, high_shift) / np.minimum(low, low_shift))) ** 2

    # Étape 4 : Constantes et alpha
    k = (np.sqrt(2) - 1) / (3 - 2 * np.sqrt(2))
    beta = beta.fillna(0)
    gamma = gamma.fillna(0)
    alpha = (np.sqrt(2 * beta) - np.sqrt(gamma)) / k

    # Étape 5 : Spread implicite
    spread = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
    spread_f = spread * 100

    # Retour en pourcentage
    return spread_f.mean()

########################################################################################################
def calcul_rendement_moyen(df):

        """
        Calcule le rendement moyen pour chaque titre dans le DataFrame.

        Args:
            df (pd.DataFrame): DataFrame avec colonnes titre, date, prix.
            colonne_titre (str): nom de la colonne des titres.
            colonne_prix (str): nom de la colonne des prix (close).

        Returns:
            pd.DataFrame: DataFrame avec colonnes [titre, rendement_moyen].
        """
        rendements = []

        # Parcourir chaque titre unique
        for titre in df['symbole'].unique():
            df_titre = df[df['symbole'] == titre].sort_values(by='date')
            df_titre['date'] = pd.to_datetime(df_titre['date'], dayfirst=True)
            df_titre=  df_titre.set_index('date')
            df_titre = df_titre.sort_values(by="date")

            # Calcul des rendements quotidiens : (P_t / P_(t-1)) - 1
            prix_debut = df_titre['cloture'].iloc[0]
            prix_fin = df_titre['cloture'].iloc[-1]
            rendement = (prix_fin - prix_debut) / prix_debut
            rendements.append({
                'Code_titre': titre,
                'rendement_moyen': rendement
            })

        # Création DataFrame résultat
        df_rendement = pd.DataFrame(rendements)

        return df_rendement

def calcul_volume_transaction(df):

        Volume = []

        # Parcourir chaque titre unique
        for titre in df['symbole'].unique():
            df_titre = df[df['symbole'] == titre].sort_values(by='date')
            df_titre['date'] = pd.to_datetime(df_titre['date'], dayfirst=True)
            df_titre=  df_titre.set_index('date')
            df_titre = df_titre.sort_values(by="date")

        
            #calcul du volume moyen
        
            volume_moyen = df_titre['volume'].mean()

            Volume.append({
                'Code_titre': titre,
                'Volume_moyen': volume_moyen
            })

        # Création DataFrame résultat
        df_volume = pd.DataFrame(Volume)

        return df_volume

def rendement_jours(df):
     
     jours = []
      # Parcourir chaque titre unique
     for titre in df['symbole'].unique():
        df_titre = df[df['symbole'] == titre].sort_values(by='date')
        df_titre['date'] = pd.to_datetime(df_titre['date'], dayfirst=True)
        df_titre=  df_titre.set_index('date')
        rendement  = df_titre['cloture'].iloc[-1]/ df_titre['cloture'].iloc[-2] - 1
        
        jours.append({
            'Code_titre': titre,
            'Rendement_jour': rendement,
            'Valeur':df_titre['cloture'].iloc[-1],
            'date': df_titre.index[-1].strftime('%d-%m-%Y')
        })
     df_jours = pd.DataFrame(jours)
     df_jours = df_jours.set_index('date')
     return df_jours.sort_values(by='Rendement_jour', ascending=False)


def VaR_historique(returns_portefeuille, poids_titre, niveau_confiance=0.95):

    """
    Calcule la Value at Risk (VaR) historique pour le portefeuiille.

    Args:
        returns (pd.DataFrame): DataFrame des rendements quotidiens.
        poids (list): Liste des poids des titres dans le portefeuille.
        niveau_confiance (float): Niveau de confiance pour la VaR (par défaut 0.95).

    Returns:
        float: VaR historique.
    """
    returns_portefeuille = returns_portefeuille.dropna()
    poids_titre = np.array(poids_titre['Poids'])
    # Calcul des rendements du portefeuille
    returns_portefeuille = returns_portefeuille.dot(poids_titre)
    # Calcul du quantile pour le niveau de confiance spécifié
    var = np.percentile(returns_portefeuille, (1 - niveau_confiance) * len( returns_portefeuille))
    return var


def volatilite_portefeuille(returns_portefeuille, poids_titre,):
    """
    Calcule la volatilité d'un portefeuille.
    
    Args:
        prices_df (pd.DataFrame): DataFrame avec les prix ou valorisations des actifs (colonnes = actifs, lignes = dates)
        poids (list ou np.array): poids du portefeuille (somme = 1)
        annualiser (bool): si True, retourne la volatilité annualisée
        
    Returns:
        float: volatilité du portefeuille (journalière)
    """
    returns_portefeuille = returns_portefeuille.dropna()
    poids_titre = np.array(poids_titre['Poids'])

    cov_matrix =  returns_portefeuille.cov()
    
    vol = np.sqrt(np.dot(poids_titre .T, np.dot(cov_matrix, poids_titre )))
    
    return vol
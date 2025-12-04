import pandas as pd
import numpy as np
import datetime

########################################################################################################
def stat(titres, rf=0.065, seuil=0.01):
    """
    Calcule rendements, volatilité, Sharpe ratio et probabilité de rendement supérieur au seuil.
    """
    titres = titres.copy()
    titres['date'] = pd.to_datetime(titres['date'], dayfirst=True)
    titres = titres.set_index('date').sort_index()

    titre = titres['cloture']
    returns = titre.pct_change().dropna()

    rendement_periode = titre.iloc[-1] / titre.iloc[0] - 1
    volatilite = returns.std()
    sharpe_ratio = (returns.mean() - rf / 252) / volatilite if volatilite != 0 else np.nan
    proba_sup_seuil = (returns > seuil).mean()

    return returns, rendement_periode, volatilite, sharpe_ratio, proba_sup_seuil, titre

########################################################################################################
def get_stat_transaction(titres):
    """
    Calcule nombre de transactions, montant total et volume.
    """
    titres = titres.copy()
    titres['date'] = pd.to_datetime(titres['date'], dayfirst=True)
    titres = titres.set_index('date').sort_index()

    volume = titres['volume']
    nombre_transactions = volume.sum()
    montant_total = (titres['cloture'] * volume).sum()

    return nombre_transactions, montant_total, volume

########################################################################################################
def Low_hight(titres):
    """
    Calcule le ratio moyen (haut - bas) / haut.
    """
    lw = (titres['haut'] - titres['bas']) / titres['haut']
    return lw.mean()

########################################################################################################
def corwin_schultz(titres):
    """
    Estimation du bid-ask spread implicite selon Corwin & Schultz (2012)
    """
    titres = titres.copy()
    high = titres['haut']
    low = titres['bas']

    ln_HL = (np.log(high / low)) ** 2
    beta = ln_HL + ln_HL.shift(1)
    gamma = (np.log(np.maximum(high, high.shift(1)) / np.minimum(low, low.shift(1)))) ** 2

    k = (np.sqrt(2) - 1) / (3 - 2 * np.sqrt(2))
    beta.fillna(0, inplace=True)
    gamma.fillna(0, inplace=True)
    alpha = (np.sqrt(2 * beta) - np.sqrt(gamma)) / k

    spread = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
    return (spread * 100).mean()

########################################################################################################
def calcul_rendement_moyen(df):
    """
    Calcule le rendement total pour chaque titre.
    """
    rendements = []
    for titre in df['symbole'].unique():
        df_t = df[df['symbole'] == titre].sort_values('date')
        df_t['date'] = pd.to_datetime(df_t['date'], dayfirst=True)
        df_t = df_t.set_index('date').sort_index()

        rendement = df_t['cloture'].iloc[-1] / df_t['cloture'].iloc[0] - 1
        rendements.append({'Code_titre': titre, 'rendement': rendement})

    return pd.DataFrame(rendements)

########################################################################################################
def calcul_volume_transaction(df):
    """
    Calcule le volume total par titre.
    """
    volumes = []
    for titre in df['symbole'].unique():
        df_t = df[df['symbole'] == titre].sort_values('date')
        df_t['date'] = pd.to_datetime(df_t['date'], dayfirst=True)
        df_t = df_t.set_index('date').sort_index()

        volume_total = df_t['volume'].sum()
        volumes.append({'Code_titre': titre, 'Volume_moyen': volume_total})

    return pd.DataFrame(volumes)

########################################################################################################
def rendement_jours(df):
    """
    Calcule le rendement du dernier jour pour chaque titre.
    """
    jours = []
    for titre in df['symbole'].unique():
        df_t = df[df['symbole'] == titre].sort_values('date')
        df_t['date'] = pd.to_datetime(df_t['date'], dayfirst=True)
        df_t = df_t.set_index('date').sort_index()

        rendement = df_t['cloture'].iloc[-1] / df_t['cloture'].iloc[-2] - 1
        jours.append({
            'Code_titre': titre,
            'Rendement_jour': rendement,
            'Valeur': df_t['cloture'].iloc[-1],
            'date': df_t.index[-1].strftime('%d-%m-%Y')
        })

    df_jours = pd.DataFrame(jours)
    df_jours.set_index('date', inplace=True)
    return df_jours.sort_values('Rendement_jour', ascending=False)

########################################################################################################
def VaR_historique(returns_portefeuille, poids_titre, niveau_confiance=0.95):
    """
    Calcule la Value at Risk (VaR) historique d'un portefeuille.
    """
    returns_portefeuille = returns_portefeuille.dropna()
    poids = np.array(poids_titre['Poids'])
    returns_portefeuille = returns_portefeuille.dot(poids)
    var = np.percentile(returns_portefeuille, (1 - niveau_confiance) * 100)
    return var

########################################################################################################
def volatilite_portefeuille(returns_portefeuille, poids_titre):
    """
    Calcule la volatilité quotidienne d'un portefeuille.
    """
    returns_portefeuille = returns_portefeuille.dropna()
    poids = np.array(poids_titre['Poids'])
    cov_matrix = returns_portefeuille.cov()
    vol = np.sqrt(np.dot(poids.T, np.dot(cov_matrix, poids)))
    return vol

########################################################################################################
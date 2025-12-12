import streamlit as st
import numpy as np
import pandas as pd
#import matplotlib.pyplot as plt
from datetime import datetime




def Data_portefeuille(Action_s, secteur, Cours):
  
  
    if {'SYMBOLE', 'SECTEUR', 'SYMBOLES'}.issubset(secteur.columns):
        Action = Action_s.merge(
            secteur[['SYMBOLE', 'SECTEUR', 'SYMBOLES']],
            on='SYMBOLE',
            how='left'
        )
    else:
        Action = Action_s.copy()

    Cours['date'] = pd.to_datetime(Cours['date'], dayfirst=True, errors='coerce')
    Cours = Cours.dropna(subset=['date']).sort_values('date')
    Cours = Cours.groupby(['date', 'symbole'], as_index=False).agg({'cloture': 'last'})

    data_titre = (
        Cours.pivot(index='date', columns='symbole', values='cloture')
        .apply(pd.to_numeric, errors='coerce')
        .sort_index()
    )
    data_titre = data_titre.ffill().dropna(axis=1, how='all')


    # ---------------------------
    # PORTFOLIO
    # ---------------------------

    
    Action = Action.rename(columns={'Quantite': 'Quantité'}) if 'Quantite' in Action.columns else Action
    montants = Action.set_index('SYMBOLES')['Montant'].astype(float)
    quantites = Action.set_index('SYMBOLES')['Quantité'].astype(float)
    cout_Acqui = Action.set_index('SYMBOLES')['CMP'].astype(float)

    titres_portefeuille = data_titre.columns.intersection(montants.index).intersection(quantites.index)
    prices_ = data_titre[titres_portefeuille].copy()
    quantites = quantites.loc[titres_portefeuille]
    montants = montants.loc[titres_portefeuille]
    cout_Acqui = cout_Acqui.loc[titres_portefeuille]
    last_prices = prices_.iloc[-1].astype(float)
    

    return prices_, quantites, montants, cout_Acqui, last_prices





def monte_carlo_portefeuille(Action_s,secteur, Cours,
    
    N_SIMULATIONS=10, N_DAYS=10,
    USE_LOG_RETURNS=True, USE_GBM_CORRECTION=False,
    RANDOM_SEED=42, max_daily_return=0.075
):
    np.random.seed(RANDOM_SEED)

    # ---------------------------
    # CHARGEMENT DES DONNÉES
    # ---------------------------

    if {'SYMBOLE', 'SECTEUR', 'SYMBOLES'}.issubset(secteur.columns):
        Action = Action_s.merge(
            secteur[['SYMBOLE', 'SECTEUR', 'SYMBOLES']],
            on='SYMBOLE',
            how='left'
        )
    else:
        Action = Action_s.copy()

    Cours['date'] = pd.to_datetime(Cours['date'], dayfirst=True, errors='coerce')
    Cours = Cours.dropna(subset=['date']).sort_values('date')
    Cours = Cours.groupby(['date', 'symbole'], as_index=False).agg({'cloture': 'last'})

    data_titre = (
        Cours.pivot(index='date', columns='symbole', values='cloture')
        .apply(pd.to_numeric, errors='coerce')
        .sort_index()
    )
    data_titre = data_titre.ffill().dropna(axis=1, how='all')

    # ---------------------------
    # PORTFOLIO
    # ---------------------------
    Action = Action.rename(columns={'Quantite': 'Quantité'}) if 'Quantite' in Action.columns else Action
    montants = Action.set_index('SYMBOLES')['Montant'].astype(float)
    quantites = Action.set_index('SYMBOLES')['Quantité'].astype(float)
    cout_Acqui = Action.set_index('SYMBOLES')['CMP'].astype(float)

    titres_portefeuille = data_titre.columns.intersection(montants.index).intersection(quantites.index)
    prices_ = data_titre[titres_portefeuille].copy()
    quantites = quantites.loc[titres_portefeuille]
    montants = montants.loc[titres_portefeuille]
    cout_Acqui = cout_Acqui.loc[titres_portefeuille]
    last_prices = prices_.iloc[-1].astype(float)


    valeur_initiale = (last_prices * quantites).sum()
   

    # ---------------------------
    # RENDEMENTS HISTORIQUES
    # ---------------------------
    returns = np.log(prices_ / prices_.shift(1)).dropna() if USE_LOG_RETURNS else prices_.pct_change().dropna()
    mu = returns.mean().values
    mu = np.zeros_like(mu) 
    cov = returns.cov().values
    tickers = returns.columns.tolist()
    n_assets = len(tickers)

    # ---------------------------
    # CHOLESKY ROBUSTE
    # ---------------------------
    def robust_cholesky(matrix, epsilon=1e-8, max_tries=10):
        mat = matrix.copy()
        tries = 0
        while tries <= max_tries:
            try:
                L = np.linalg.cholesky(mat)
                return L
            except np.linalg.LinAlgError:
                diag = np.eye(mat.shape[0]) * (epsilon * (10 ** tries))
                mat = matrix + diag
                tries += 1
        eigvals, eigvecs = np.linalg.eigh(matrix)
        eigvals[eigvals < epsilon] = epsilon
        mat_pd = eigvecs @ np.diag(eigvals) @ eigvecs.T
        return np.linalg.cholesky(mat_pd)

    L = robust_cholesky(cov, epsilon=1e-8, max_tries=10)
    gbm_drift_correction = -0.5 * np.diag(cov) if USE_GBM_CORRECTION and USE_LOG_RETURNS else np.zeros(n_assets)
    quantites_arr = quantites.values.reshape(1, -1)
    last_prices = prices_.iloc[-1].astype(float)


    # ---------------------------
    # SIMULATION DES TRAJECTOIRES
    # ---------------------------
    rng = np.random.RandomState(RANDOM_SEED)

    Z = rng.normal(size=(N_SIMULATIONS, N_DAYS, n_assets))
    correlated = np.einsum('sda,ab->sdb', Z, L.T)

    if USE_LOG_RETURNS:
        drift = mu.reshape(1,1,-1) + gbm_drift_correction.reshape(1,1,-1)
        simulated_logrets = drift + correlated
        simulated_logrets = np.clip(simulated_logrets, -max_daily_return, max_daily_return)
        cum_factors = np.cumsum(simulated_logrets, axis=1)
        prices_sim = last_prices.values.reshape(1,1,-1) * np.exp(cum_factors)
    else:
        drift = mu.reshape(1,1,-1)
        simulated_rets = drift + correlated
        simulated_rets = np.clip(simulated_rets, -max_daily_return, max_daily_return)
        cumprod = np.cumprod(1 + simulated_rets, axis=1)
        prices_sim = last_prices.values.reshape(1,1,-1) * cumprod

    trajectoires = np.einsum('sda,a->sd', prices_sim, quantites_arr.flatten())

    # ---------------------------
    # STATISTIQUES
    # ---------------------------
    valeurs_finales = trajectoires[:, -1]
    pnl = valeurs_finales - valeur_initiale

    prob_gain = np.mean(pnl > 0)
    prob_perte = np.mean(pnl < 0)

    var_95 = np.percentile(valeurs_finales, 5)
    var_99 = np.percentile(valeurs_finales, 1)
    VaR_95_loss = valeur_initiale - var_95
    VaR_99_loss = valeur_initiale - var_99
    CVaR_95_loss = valeur_initiale - valeurs_finales[valeurs_finales <= var_95].mean()
    CVaR_99_loss = valeur_initiale - valeurs_finales[valeurs_finales <= var_99].mean()

    valeur_moyenne = valeurs_finales.mean()
    valeur_std = valeurs_finales.std()
    perte_max = valeur_initiale - valeurs_finales.min()
    gain_max = valeurs_finales.max() - valeur_initiale

    stats = {
        "valeur_initiale": valeur_initiale,
        "valeur_moyenne": valeur_moyenne,
        "volatilite": valeur_std,
        "prob_gain": prob_gain,
        "prob_perte": prob_perte,
        "VaR_95": VaR_95_loss,
        "CVaR_95": CVaR_95_loss,
        "VaR_99": VaR_99_loss,
        "CVaR_99": CVaR_99_loss,
        "perte_max": perte_max,
        "gain_max": gain_max
    }

    return trajectoires, stats
# --------------------------

import pandas as pd 


def repartission_obligation(obligation):
    repartition = obligation.groupby('Titre')['Valorisation'].sum()
    return repartition


import pandas as pd 


def repartission_obligation(obligation):
    repartition = obligation.groupby('Titre')['Valorisation'].sum()
    return repartition

def format(nombre):
    import numpy as np
    nombre0=np.round(nombre,4)
    a="{:,}".format(nombre0).replace(',', ' ').replace('.', ',')

    return a



import streamlit as st
from Resume_1 import afficher_onglet1
from Analyse_titres import afficher_onglet2

st.title("Analyse des Titres BRVM")

tab1, tab2 = st.tabs(["Général", "Analyse des Titres"])

with tab1:
    afficher_onglet1()

with tab2:
    afficher_onglet2()

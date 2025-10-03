import streamlit as st
from Saphir import resume_saphir
from Sapphir_Action import resume_Action

st.title("💎 Sapphire - Gestion de Portefeuille")

(tab1,tab2)= st.tabs(["Général","Action"])

with tab1:
    resume_saphir()
with tab2:
    resume_Action()

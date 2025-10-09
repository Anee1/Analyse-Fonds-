import streamlit as st
from Saphir import resume_saphir
from Sapphir_Action import resume_Action
from Sapphir_Obligation import resume_Obligation

st.title("💎 FCP UNITED CAPITAL. SAPPHIRE- Gestion de Fonds")

(tab1,tab2,tab3)= st.tabs(["Général","Action", "Obligation"])

with tab1:
    resume_saphir()
with tab2:
    resume_Action()
with tab3:
    resume_Obligation()

import streamlit as st

# Navigation
page_0 = st.Page("App.py", title="Action", icon="🏠")  
page_1 = st.Page("Saphirpage.py", title="Fond SAPPHIRE", icon="📊")  

pg = st.navigation([page_0, page_1])
pg.run()
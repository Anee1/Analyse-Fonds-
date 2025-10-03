import streamlit as st

# Navigation
page_0 = st.Page("App.py", title="Action", icon="🏠")  
page_1 = st.Page("Saphirpage.py", title="FCP UNITED CAPITAL. SAPPHIRE", icon="📊")  

pg = st.navigation([page_0, page_1])
pg.run()
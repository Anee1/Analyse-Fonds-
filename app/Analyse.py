import streamlit as st


# --- Configuration générale de la page ---
st.set_page_config(
    page_title="UCAMWAL",
    page_icon="https://businesstodayng.com/wp-content/uploads/2025/06/IMG_0855.jpeg",
    layout="wide"
)

# --- Logo dans la sidebar ---
logo_url = "https://unitedcapitalplcgroup.com/wp-content/uploads/2021/08/United-Capital-logo-websites.png"
st.sidebar.image(logo_url, width=250, caption="Asset Management West Africa Limited")

# Navigation
page_0 = st.Page("App.py", title="Tableau de bord", icon="🏠")  
page_1 = st.Page("Saphirpage.py", title="FCP UNITED CAPITAL. SAPPHIRE", icon="📊") 
page_3 = st.Page("DIAMONDpage.py", title="FCP UNITED CAPITAL. DIAMOND", icon="📈")

pg = st.navigation([page_0, page_1, page_3])
pg.run()
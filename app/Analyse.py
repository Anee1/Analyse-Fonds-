import streamlit as st


st.set_page_config(page_title="UCAMWAL", page_icon="https://businesstodayng.com/wp-content/uploads/2025/06/IMG_0855.jpeg")

logo_url = "https://businesstodayng.com/wp-content/uploads/2025/06/IMG_0855.jpeg"
st.sidebar.image(logo_url, width=180, caption="UCAMWAL")

# Navigation
page_0 = st.Page("App.py", title="Action", icon="🏠")  
page_1 = st.Page("Saphirpage.py", title="FCP UNITED CAPITAL. SAPPHIRE", icon="📊")  

pg = st.navigation([page_0, page_1])
pg.run()
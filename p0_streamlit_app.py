from pathlib import Path
import streamlit as st

st.set_page_config(page_title="RAG-NLIDB", layout="centered")
portfolio_styles = Path(__file__).resolve().parent / "assets" / "styles.css"
st.html(f"<style>{portfolio_styles.read_text(encoding='utf-8')}</style>")

# Page Setup
home_page = st.Page(page="pages/p1_about.py", title="About", icon=":material/home:", default=True)
#chat_page = st.Page(page="pages/p2_chat.py", title="Chat", icon=":material/smart_toy:")
#database_page = st.Page(page="pages/p3_database.py", title="Databases", icon=":material/database_upload:")
contact_page = st.Page(page="pages/p4_contact.py", title="Contact", icon=":material/contact_page:")

# Navigation Setup
pg = st.navigation(pages=[home_page,contact_page])#chat_page,database_page])

# Run Navigation
pg.run()
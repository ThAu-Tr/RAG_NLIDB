from pathlib import Path
import streamlit as st
import tomllib

st.set_page_config(page_title="RAG-NLIDB", layout="centered")
portfolio_styles = Path(__file__).resolve().parent / "assets" / "styles.css"
st.html(f"<style>{portfolio_styles.read_text(encoding='utf-8')}</style>")

# Runtime Parameters
with open(".streamlit/runtimeParams.toml", "rb") as f:
    runtime_params = tomllib.load(f)

if "language" not in st.session_state:
    st.session_state.language = runtime_params["language"]

# Page Setup
home_page = st.Page(page="pages/p1_about.py", 
                    title="Projekt" if st.session_state.language == "German" else "Project", 
                    icon=":material/home:", default=True)
contact_page = st.Page(page="pages/p4_contact.py", 
                       title="Kontakt" if st.session_state.language == "German" else "Contact",
                       icon=":material/contact_page:")

# Navigation Setup
pg = st.navigation(pages=[home_page,contact_page])#chat_page,database_page])

# Language Selection
st.sidebar.markdown(
    "**Sprache**" if st.session_state.language == "German" else "**Language**"
)
st.sidebar.radio(
    "Language",
    options=["English", "German"],
    format_func=lambda x: "DE" if x == "German" else "EN",
    key="language",
    horizontal=True,
    label_visibility="collapsed"
)

# Run Navigation
pg.run()
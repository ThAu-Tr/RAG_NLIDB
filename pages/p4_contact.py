import streamlit as st

def tr(german, english):
    return english if st.session_state.language == "English" else german

st.markdown(
    f'<div class="portfolio-kicker">RAG-NLIDB · {"Kontakt" if st.session_state.language == "German" else "Contact"}</div>',
    unsafe_allow_html=True
)

st.title(tr("Kontakt","Contact"))

st.markdown(tr(
"""
    Bei Fragen zum Projekt, zur Masterarbeit 
    oder zu möglichen Einsatzszenarien können Sie mich über folgende Kanäle erreichen.
""",
"""
    If you have any questions about the project, the master's thesis
    or potential use cases, you can contact me through the following channels.
"""
))

with st.container(border=True):
    st.markdown("**LinkedIn**")
    st.markdown("[linkedin.com/in/thai-tran-052716247](https://www.linkedin.com/in/thai-tran-052716247)")

    st.markdown("**XING**")
    st.markdown("[xing.com/profile/Thai_Tran22](https://www.xing.com/profile/Thai_Tran22)")

    st.markdown("**GitHub**")
    st.markdown("[github.com/ThAu-Tr](https://github.com/ThAu-Tr)")
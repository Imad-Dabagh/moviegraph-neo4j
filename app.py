from pathlib import Path

import streamlit as st

st.set_page_config(page_title="MovieGraph", page_icon=":material/movie:", layout="wide")
st.html(Path(__file__).parent / "assets/styles.css")
st.html(
    '<div class="mg-brand"><strong>MovieGraph</strong><span>Intelligence cinématographique</span></div>'
)
page = st.navigation(
    [
        st.Page(
            "pages/overview.py",
            title="Vue d’ensemble",
            icon=":material/dashboard:",
            default=True,
        ),
        st.Page(
            "pages/movie_explorer.py",
            title="Explorateur de films",
            icon=":material/movie:",
        ),
        st.Page(
            "pages/recommendations.py",
            title="Recommandations",
            icon=":material/auto_awesome:",
        ),
        st.Page(
            "pages/graph_explorer.py",
            title="Explorateur de graphe",
            icon=":material/hub:",
        ),
    ],
    position="top",
)
page.run()

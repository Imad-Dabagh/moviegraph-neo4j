import logging

import streamlit as st

from components.graph import render_graph
from queries.graph import movie_graph
from queries.movies import search_movies


@st.cache_data(ttl=300, show_spinner=False)
def find_movies(title: str) -> list[dict]:
    return search_movies(title, limit=20)


@st.cache_data(ttl=300, show_spinner=False)
def load_graph(movie_id: int) -> dict | None:
    return movie_graph(movie_id)


st.html('<h1 class="mg-heading">Explorateur de graphe</h1>')
st.caption(
    "Explorez les liens entre un film, ses genres et les utilisateurs qui l'ont évalué."
)
title = st.text_input("Rechercher un film", placeholder="Titre du film…")
if not title.strip():
    st.info("Saisissez un titre pour explorer son voisinage dans le graphe.")
    st.stop()

try:
    movies = find_movies(title.strip())
    if not movies:
        st.info("Aucun film trouvé. Essayez un autre titre.")
        st.stop()
    labels = {movie["movie_id"]: movie["title"] for movie in movies}
    movie_id = st.selectbox(
        "Film à explorer", list(labels), format_func=lambda value: labels[value]
    )
    st.caption(
        "20 résultats maximum · 15 utilisateurs maximum, classés par identifiant."
    )
    with st.spinner("Chargement du graphe…"):
        graph = load_graph(movie_id)
    if graph is None:
        st.info("Ce film n'est plus disponible.")
        st.stop()
    st.html(
        '<div class="mg-graph-legend">'
        '<span class="mg-graph-movie">● Film</span>'
        '<span class="mg-graph-user">● Utilisateur</span>'
        '<span class="mg-graph-genre">● Genre</span></div>'
    )
    render_graph(graph)
    st.caption(
        "Faites glisser les nœuds, zoomez et survolez les liens pour voir les notes."
    )
    if not graph["users"]:
        st.info("Ce film ne possède aucune évaluation pour le moment.")
except Exception:
    logging.getLogger(__name__).exception("Graph explorer failed")
    st.error("Le graphe est temporairement indisponible. Réessayez dans quelques instants.")
    if st.button("Réessayer"):
        find_movies.clear()
        load_graph.clear()
        st.rerun()

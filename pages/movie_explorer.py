import logging
import re
from html import escape

import streamlit as st

from components.charts import bar_chart
from queries.analytics import movie_count_by_genre
from queries.movies import (
    discover_movies,
    movie_details,
    movie_rating_distribution,
    similar_movies_by_genre,
)


@st.cache_data(ttl=300, show_spinner=False)
def load_genres() -> list[str]:
    return sorted(row["genre"] for row in movie_count_by_genre())


@st.cache_data(ttl=300, show_spinner=False)
def load_movies(title: str, genre: str | None, sort_by: str) -> list[dict]:
    return discover_movies(title, genre, sort_by, limit=30)


@st.cache_data(ttl=300, show_spinner=False)
def load_details(movie_id: int) -> tuple:
    return (
        movie_details(movie_id),
        movie_rating_distribution(movie_id),
        similar_movies_by_genre(movie_id, limit=6),
    )


def select_movie(movie_id: int) -> None:
    st.session_state.explorer_movie_id = movie_id


def select_result() -> None:
    movie_id = st.session_state.explorer_result
    if movie_id is not None:
        select_movie(movie_id)


st.html('<h1 class="mg-heading">Explorateur de films</h1>')
st.caption("Un titre, un genre, une nouvelle découverte.")
try:
    genres = load_genres()
    search, genre_filter, sorting = st.columns([2, 1, 1])
    title = search.text_input(
        "Rechercher un film", placeholder="Titre du film…", key="explorer_search"
    )
    genre = genre_filter.selectbox(
        "Genre", ["Tous les genres", *genres], key="explorer_genre"
    )
    sort_labels = {
        "Popularité": "popularity",
        "Note moyenne": "rating",
        "Titre": "title",
    }
    sort = sorting.selectbox("Trier par", list(sort_labels), key="explorer_sort")
    with st.spinner("Recherche dans le catalogue…"):
        movies = load_movies(
            title.strip(),
            None if genre == "Tous les genres" else genre,
            sort_labels[sort],
        )
except Exception:
    logging.getLogger(__name__).exception("Movie discovery failed")
    st.error(
        "Le catalogue est temporairement indisponible. Vérifiez que Neo4j est démarré, puis réessayez."
    )
    if st.button("Réessayer", key="explorer_retry"):
        load_genres.clear()
        load_movies.clear()
        st.rerun()
    st.stop()

results, details = st.columns([1.15, 1], gap="large")
with results:
    st.subheader("À découvrir")
    st.caption(
        f"{len(movies)} résultats affichés · 30 maximum. Affinez la recherche pour explorer davantage."
    )
    if not movies:
        st.info("Aucun film trouvé. Essayez un autre titre ou un autre genre.")
    else:
        titles = {movie["movie_id"]: movie["title"] for movie in movies}
        if st.session_state.get("explorer_result") not in titles:
            st.session_state.explorer_result = None
        st.selectbox(
            "Ouvrir la fiche d'un film",
            list(titles),
            index=None,
            format_func=lambda movie_id: titles[movie_id],
            placeholder="Sélectionnez un film",
            key="explorer_result",
            on_change=select_result,
        )
        st.dataframe(
            [
                {
                    "Film": movie["title"],
                    "Genres": ", ".join(movie["genres"]) or "Non renseignés",
                    "Note / 5": movie["average_rating"],
                    "Évaluations": movie["rating_count"],
                }
                for movie in movies
            ],
            hide_index=True,
            width="stretch",
            column_config={"Note / 5": st.column_config.NumberColumn(format="%.2f")},
        )

with details:
    movie_id = st.session_state.get("explorer_movie_id")
    if movie_id is None:
        st.html(
            '<div class="mg-film-intro"><span>LE CATALOGUE À PORTÉE DE MAIN</span><h2>Suivez votre curiosité.</h2><p>Sélectionnez un film pour découvrir ses évaluations et explorer les titres qui partagent ses genres.</p></div>'
        )
    else:
        try:
            with st.spinner("Chargement de la fiche…"):
                movie, distribution, similar = load_details(movie_id)
        except Exception:
            logging.getLogger(__name__).exception("Movie details failed")
            st.error(
                "Cette fiche est temporairement indisponible. Réessayez dans quelques instants."
            )
            if st.button("Réessayer la fiche"):
                load_details.clear()
                st.rerun()
            st.stop()
        if movie is None:
            st.info("Ce film n'est plus disponible dans le catalogue.")
        else:
            year = re.search(r"\((\d{4})\)$", movie["title"])
            name = movie["title"][: year.start()].rstrip() if year else movie["title"]
            average = movie["average_rating"]
            score = (
                f"{average:.2f}".replace(".", ",") + " / 5"
                if average is not None
                else "Pas encore noté"
            )
            st.html(
                f'<div class="mg-film-detail"><span class="mg-meta">{year.group(1) if year else "Année non renseignée"}</span><h2>{escape(name)}</h2><p>{escape(" · ".join(sorted(movie["genres"])) or "Genres non renseignés")}</p><div class="mg-film-rating"><strong>{score}</strong><span>{movie["rating_count"]:,} évaluations</span></div></div>'
            )
            if distribution:
                bar_chart(
                    distribution,
                    "rating",
                    "count",
                    {"rating": "Note / 5", "count": "Évaluations"},
                    "movie_distribution",
                )
            else:
                st.caption("Aucune évaluation pour ce film pour le moment.")
            st.subheader("Poursuivre l'exploration")
            if not similar:
                st.caption("Aucun film avec des genres communs n'est disponible.")
            for candidate in similar:
                st.button(
                    candidate["title"],
                    key=f"similar_{movie_id}_{candidate['movie_id']}",
                    on_click=select_movie,
                    args=(candidate["movie_id"],),
                    help="Genres communs : "
                    + ", ".join(sorted(candidate["shared_genres"])),
                    width="stretch",
                )

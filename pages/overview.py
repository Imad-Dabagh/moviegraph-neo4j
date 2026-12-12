import logging

import streamlit as st

from components.charts import SECONDARY_ACCENT, bar_chart, line_chart
from components.metrics import render_metrics
from queries import analytics


@st.cache_data(ttl=300, show_spinner=False)
def load_overview() -> dict:
    return {
        "totals": analytics.global_totals(),
        "genres": analytics.movie_count_by_genre(),
        "release_years": analytics.movie_distribution_by_release_year(),
        "ratings": analytics.rating_distribution(),
        "genre_ratings": analytics.average_rating_by_genre(),
        "activity": analytics.rating_activity_by_year(),
        "popular": analytics.most_rated_movies(limit=10),
    }


@st.cache_data(ttl=300, show_spinner=False)
def load_highest_rated(min_rating_count: int) -> list[dict]:
    return analytics.highest_rated_movies(min_rating_count=min_rating_count, limit=10)


def movie_table(rows: list[dict], key: str) -> None:
    if not rows:
        st.info("Aucun film ne correspond à ce seuil.")
        return
    st.dataframe(
        [
            {
                "Film": row["title"],
                "Note moyenne": row["average_rating"],
                "Évaluations": row["rating_count"],
            }
            for row in rows
        ],
        hide_index=True,
        width="stretch",
        key=key,
        column_config={
            "Film": st.column_config.TextColumn(width="large"),
            "Note moyenne": st.column_config.NumberColumn(format="%.2f"),
            "Évaluations": st.column_config.NumberColumn(format="%d"),
        },
    )


st.html('<h1 class="mg-heading">Vue d’ensemble</h1>')
st.caption("Explorez le catalogue MovieLens et les tendances de sa communauté.")
try:
    with st.spinner("Chargement des analyses…"):
        data = load_overview()
except Exception:
    logging.getLogger(__name__).exception("Overview data loading failed")
    st.error(
        "Les données sont momentanément indisponibles. Vérifiez que Neo4j et la base MovieGraph sont démarrés."
    )
    if st.button("Réessayer"):
        load_overview.clear()
        st.rerun()
    st.stop()

render_metrics(data["totals"])
st.caption(
    "Source : MovieLens Small · Données Neo4j · Actualisation du cache toutes les 5 minutes"
)


left, right = st.columns([1.1, 1], gap="large")
with left:
    st.subheader("Composition du catalogue")
    bar_chart(
        data["genres"],
        "genre",
        "count",
        {"genre": "Genre", "count": "Films"},
        "catalogue_genres",
        horizontal=True,
    )
    st.caption("Un film peut appartenir à plusieurs genres.")
with right:
    st.subheader("Regards de la communauté")
    bar_chart(
        data["genre_ratings"],
        "genre",
        "average_rating",
        {"genre": "Genre", "average_rating": "Note moyenne / 5"},
        "genre_averages",
        horizontal=True,
        color=SECONDARY_ACCENT,
    )

catalogue, notes, activity = st.columns(3, gap="medium")
with catalogue:
    st.subheader("Années de sortie")
    line_chart(data["release_years"], "catalogue_years", "Films")
    st.caption("Années disponibles dans les titres.")
with notes:
    st.subheader("Distribution des notes")
    bar_chart(
        data["ratings"],
        "rating",
        "count",
        {"rating": "Note / 5", "count": "Évaluations"},
        "rating_distribution",
        color=SECONDARY_ACCENT,
    )
with activity:
    st.subheader("Activité de la communauté")
    line_chart(data["activity"], "rating_activity", "Évaluations", color=SECONDARY_ACCENT)

st.divider()
left, right = st.columns(2, gap="large")
with left:
    st.subheader("Les 10 films les plus évalués")
    movie_table(data["popular"], "popular_movies")
with right:
    st.subheader("Les 10 films les mieux notés")
    threshold = st.number_input(
        "Nombre minimum d'évaluations", min_value=1, value=50, step=10
    )
    try:
        movie_table(load_highest_rated(int(threshold)), "highest_rated_movies")
    except Exception:
        logging.getLogger(__name__).exception("Highest rated movies loading failed")
        st.error(
            "Le classement est temporairement indisponible. Réessayez dans quelques instants."
        )

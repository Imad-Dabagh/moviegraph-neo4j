import logging
from html import escape

import streamlit as st

from queries.movies import movie_details
from queries.users import favorite_genres, user_ids, user_rating_summary
from services.recommendations import (
    collaborative_recommendations,
    content_recommendations,
    popular_movies,
)


@st.cache_data(ttl=300, show_spinner=False)
def load_users() -> list[int]:
    return [row["user_id"] for row in user_ids()]


@st.cache_data(ttl=300, show_spinner=False)
def load_user_context(user_id: int, min_rating: float) -> tuple:
    return user_rating_summary(user_id), favorite_genres(user_id, min_rating)


@st.cache_data(ttl=300, show_spinner=False)
def load_recommendations(
    method: str,
    user_id: int | None,
    limit: int,
    min_count: int,
    min_rating: float,
    min_shared: int,
    neighbors: int,
) -> list[dict]:
    if method == "Films populaires":
        rows = popular_movies(min_count, limit, user_id)
    elif method == "Selon vos préférences":
        rows = content_recommendations(user_id, min_rating, limit)
    else:
        rows = collaborative_recommendations(
            user_id, min_rating, min_shared, neighbors, limit
        )
    for row in rows:
        details = movie_details(row["movie_id"])
        row["genres"] = sorted(details["genres"]) if details else []
    return rows


def render_recommendation(row: dict, rank: int, method: str) -> None:
    average = row.get("average_rating")
    community = (
        f"{average:.2f}".replace(".", ",") + " / 5"
        if average is not None
        else "Pas encore noté"
    )
    rating_count = f"{row.get('rating_count', 0):,}".replace(",", " ")
    if method == "Films populaires":
        explanation = (
            f"Plébiscité par la communauté : {rating_count} évaluations, "
            f"pour une note moyenne de {community}."
        )
        evidence = "Classement par note moyenne, puis nombre d'évaluations."
    elif method == "Selon vos préférences":
        matching = ", ".join(row["matching_genres"])
        explanation = f"Retrouve vos genres préférés : {matching}."
        evidence = (
            "Pertinence des genres : "
            + f"{row['genre_relevance']:.3f}".replace(".", ",")
            + " · Somme des poids de vos genres correspondants."
        )
    else:
        explanation = (
            f"Apprécié par {row['supporting_users']} utilisateurs similaires "
            "ayant des films favoris en commun avec vous."
        )
        evidence = (
            "Score de recommandation : "
            + f"{row['score']:.2f}".replace(".", ",")
            + " / 5 · Moyenne des notes des voisins, pondérée par leur similarité."
        )
    genres = " · ".join(row["genres"]) or "Genres non renseignés"
    st.html(
        '<article class="mg-recommendation">'
        f'<span class="mg-recommendation-rank">{rank:02d}</span>'
        '<div class="mg-recommendation-body">'
        f'<h3>{escape(row["title"])}</h3>'
        f'<p class="mg-meta">{escape(genres)}</p>'
        f'<p>{escape(explanation)}</p>'
        f'<p class="mg-recommendation-evidence">{escape(evidence)}</p>'
        '</div><div class="mg-recommendation-community">'
        '<span>Note de la communauté</span>'
        f'<strong>{community}</strong><span>{rating_count} évaluations</span>'
        '</div></article>'
    )


st.html('<h1 class="mg-heading">Recommandations</h1>')
st.caption("Trois façons de trouver votre prochain film.")
methods = ["Films populaires", "Selon vos préférences", "Utilisateurs similaires"]
method = st.segmented_control(
    "Méthode", methods, default=methods[0], key="recommendation_method"
)
if method is None:
    st.info("Choisissez une méthode pour découvrir des films.")
    st.stop()

explanations = {
    methods[0]: (
        "Les films les mieux notés par la communauté, avec un minimum "
        "d'évaluations. Choisissez un utilisateur pour exclure ses films déjà évalués."
    ),
    methods[1]: (
        "Vos films bien notés définissent le poids de chaque genre. Les films non "
        "vus sont classés par pertinence des genres, puis par notes de la communauté."
    ),
    methods[2]: (
        "Les voisins sont choisis par similarité de Jaccard entre les ensembles de "
        "films appréciés. Leurs notes pondérées classent vos films non vus. "
        "La similarité mesure un recoupement de goûts, pas une probabilité de réussite."
    ),
}
st.caption(explanations[method])

try:
    users = load_users()
except Exception:
    logging.getLogger(__name__).exception("Recommendation user loading failed")
    st.error("Les profils sont temporairement indisponibles. Réessayez dans quelques instants.")
    if st.button("Réessayer"):
        load_users.clear()
        st.rerun()
    st.stop()

user_column, limit_column = st.columns([3, 1])
optional = method == methods[0]
options = [None, *users] if optional else users
if st.session_state.get("recommendation_user") not in options:
    st.session_state.recommendation_user = (
        None if optional else (users[0] if users else None)
    )
user_id = user_column.selectbox(
    "Profil MovieLens" + (" (facultatif)" if optional else ""),
    options,
    format_func=lambda value: (
        "Toute la communauté" if value is None else f"Utilisateur {value}"
    ),
    key="recommendation_user",
)
limit = limit_column.selectbox("Nombre de films", [5, 10, 20], index=1)
min_count, min_rating, min_shared, neighbors = 50, 4.0, 3, 20
if optional:
    min_count = st.number_input(
        "Minimum d'évaluations par film", min_value=1, value=50, step=10
    )
else:
    left, right = st.columns(2)
    min_rating = left.select_slider(
        "Note minimale d'un film apprécié", options=[3.0, 3.5, 4.0, 4.5, 5.0], value=4.0
    )
    if method == methods[2]:
        min_shared = right.number_input(
            "Films appréciés en commun (minimum)", min_value=1, value=3, step=1
        )
        with st.expander("Réglage des voisins"):
            neighbors = st.slider("Utilisateurs similaires au maximum", 1, 50, 20)

if not optional and user_id is None:
    st.info("Aucun profil disponible. Sélectionnez un utilisateur existant pour continuer.")
    st.stop()

try:
    if user_id is not None:
        summary, preferences = load_user_context(user_id, min_rating)
        if summary is None:
            st.warning("Ce profil n'est plus disponible. Choisissez un autre utilisateur.")
            st.stop()
        average = summary["average_rating"]
        average_label = (
            f"{average:.2f}/5".replace(".", ",")
            if average is not None else "non disponible"
        )
        st.caption(
            f"Utilisateur {user_id} · {summary['rating_count']} évaluations · "
            f"Note moyenne : {average_label}"
        )
        preferred = ", ".join(row["genre"] for row in preferences[:3])
        st.caption(
            f"Genres favoris (notes ≥ {min_rating:g}/5) : {preferred}"
            if preferred else "Pas encore de genres favoris pour ce seuil."
        )
    with st.spinner("Recherche de films…"):
        rows = load_recommendations(
            method, user_id, limit, int(min_count), min_rating, int(min_shared), neighbors
        )
except Exception:
    logging.getLogger(__name__).exception("Recommendation loading failed")
    st.error("Les recommandations sont temporairement indisponibles. Réessayez dans quelques instants.")
    if st.button("Réessayer les recommandations"):
        load_user_context.clear()
        load_recommendations.clear()
        st.rerun()
    st.stop()

if not rows:
    st.info(
        "Aucun film ne correspond à ces critères. Le profil peut manquer de films "
        "bien notés ou de voisins similaires. Réduisez les seuils ou essayez un autre profil."
        if not optional else "Aucun film ne correspond à ce seuil. Réduisez le minimum d'évaluations."
    )
else:
    st.caption(
        f"{len(rows)} films proposés · Films déjà évalués exclus"
        if user_id is not None else f"{len(rows)} films proposés"
    )
    for rank, row in enumerate(rows, start=1):
        render_recommendation(row, rank, method)

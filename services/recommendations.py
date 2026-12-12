from queries.analytics import highest_rated_movies
from queries.recommendations import (
    collaborative_candidates,
    content_candidates,
    popularity_candidates,
)
from queries.users import favorite_genres, user_rating_summary


def _check_limit(limit: int) -> None:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
        raise ValueError("limit must be a non-negative integer")


def popular_movies(
    min_rating_count: int = 50, limit: int = 10, user_id: int | None = None
) -> list[dict]:
    _check_limit(limit)
    if (
        not isinstance(min_rating_count, int)
        or isinstance(min_rating_count, bool)
        or min_rating_count < 1
    ):
        raise ValueError("min_rating_count must be a positive integer")
    if limit == 0 or (user_id is not None and user_rating_summary(user_id) is None):
        return []
    rows = (
        highest_rated_movies(min_rating_count, limit)
        if user_id is None
        else popularity_candidates(min_rating_count, limit, user_id)
    )
    return [
        dict(
            row,
            explanation=f"Rated by {row['rating_count']} users, with an average of {row['average_rating']:.2f}/5.",
        )
        for row in rows
    ]


def content_recommendations(
    user_id: int, min_rating: float = 4.0, limit: int = 10
) -> list[dict]:
    _check_limit(limit)
    if not 0.5 <= min_rating <= 5:
        raise ValueError("min_rating must be between 0.5 and 5")
    if limit == 0:
        return []
    genres = favorite_genres(user_id, min_rating)
    if not genres:
        return []
    total = sum(genre["highly_rated_count"] for genre in genres)
    preferences = [
        {"genre": genre["genre"], "weight": genre["highly_rated_count"] / total}
        for genre in genres
    ]
    rows = content_candidates(user_id, preferences, limit)
    for row in rows:
        row["matching_genres"] = sorted(row["matching_genres"])
        row["explanation"] = (
            "Matches your preferred genres: " + ", ".join(row["matching_genres"]) + "."
        )
    return rows


def collaborative_recommendations(
    user_id: int,
    min_rating: float = 4.0,
    min_shared: int = 3,
    max_similar_users: int = 20,
    limit: int = 10,
) -> list[dict]:
    _check_limit(limit)
    if not 0.5 <= min_rating <= 5:
        raise ValueError("min_rating must be between 0.5 and 5")
    for name, value in [
        ("min_shared", min_shared),
        ("max_similar_users", max_similar_users),
    ]:
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if limit == 0:
        return []
    rows = collaborative_candidates(
        user_id, min_rating, min_shared, max_similar_users, limit
    )
    for row in rows:
        row["explanation"] = (
            f"Liked by {row['supporting_users']} similar users; weighted rating {row['score']:.2f}/5."
        )
    return rows

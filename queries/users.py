from database.connection import read_query


def user_ids() -> list[dict]:
    return read_query("MATCH (u:User) RETURN u.userId AS user_id ORDER BY user_id")


def user_rating_history(user_id: int, limit: int = 100) -> list[dict]:
    """Return a user's ratings, newest first, with Unix timestamps."""
    return read_query(
        "MATCH (:User {userId: $user_id})-[r:RATED]->(m:Movie) RETURN m.movieId AS movie_id, m.title AS title, r.rating AS rating, r.timestamp AS timestamp ORDER BY timestamp DESC, movie_id LIMIT $limit",
        user_id=user_id,
        limit=limit,
    )


def user_rating_summary(user_id: int) -> dict | None:
    """Return the user's rating count and average, or None if absent."""
    rows = read_query(
        "MATCH (u:User {userId: $user_id}) OPTIONAL MATCH (u)-[r:RATED]->(:Movie) RETURN u.userId AS user_id, count(r) AS rating_count, avg(r.rating) AS average_rating",
        user_id=user_id,
    )
    return rows[0] if rows else None


def favorite_genres(user_id: int, min_rating: float = 4.0) -> list[dict]:
    """Rank genres by the number of movies rated at least min_rating."""
    return read_query(
        "MATCH (:User {userId: $user_id})-[r:RATED]->(:Movie)-[:HAS_GENRE]->(g:Genre) WHERE r.rating >= $min_rating RETURN g.name AS genre, count(r) AS highly_rated_count, avg(r.rating) AS average_rating ORDER BY highly_rated_count DESC, average_rating DESC, genre",
        user_id=user_id,
        min_rating=min_rating,
    )

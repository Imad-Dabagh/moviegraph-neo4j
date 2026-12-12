from database.connection import read_query


def global_totals() -> dict:
    return read_query("""
        CALL () { MATCH (m:Movie) RETURN count(m) AS movies }
        CALL () { MATCH (u:User) RETURN count(u) AS users }
        CALL () { MATCH (g:Genre) RETURN count(g) AS genres }
        CALL () { MATCH ()-[r:RATED]->() RETURN count(r) AS ratings, avg(r.rating) AS average_rating }
        RETURN movies, users, genres, ratings, average_rating
    """)[0]


def rating_distribution() -> list[dict]:
    return read_query(
        "MATCH ()-[r:RATED]->() RETURN r.rating AS rating, count(r) AS count ORDER BY rating"
    )


def movie_count_by_genre() -> list[dict]:
    return read_query(
        "MATCH (m:Movie)-[:HAS_GENRE]->(g:Genre) RETURN g.name AS genre, count(DISTINCT m) AS count ORDER BY count DESC, genre"
    )


def average_rating_by_genre() -> list[dict]:
    return read_query(
        "MATCH (:User)-[r:RATED]->(:Movie)-[:HAS_GENRE]->(g:Genre) RETURN g.name AS genre, avg(r.rating) AS average_rating, count(r) AS rating_count ORDER BY average_rating DESC, genre"
    )


def most_rated_movies(limit: int = 10) -> list[dict]:
    return read_query(
        "MATCH (m:Movie)<-[r:RATED]-(:User) RETURN m.movieId AS movie_id, m.title AS title, count(r) AS rating_count, avg(r.rating) AS average_rating ORDER BY rating_count DESC, title, movie_id LIMIT $limit",
        limit=limit,
    )


def highest_rated_movies(min_rating_count: int = 20, limit: int = 10) -> list[dict]:
    return read_query(
        "MATCH (m:Movie)<-[r:RATED]-(:User) WITH m, count(r) AS rating_count, avg(r.rating) AS average_rating WHERE rating_count >= $min_rating_count RETURN m.movieId AS movie_id, m.title AS title, rating_count, average_rating ORDER BY average_rating DESC, rating_count DESC, title, movie_id LIMIT $limit",
        min_rating_count=min_rating_count,
        limit=limit,
    )


def rating_activity_by_year() -> list[dict]:
    """Return rating counts by UTC calendar year."""
    return read_query(
        "MATCH ()-[r:RATED]->() RETURN datetime({epochSeconds: r.timestamp}).year AS year, count(r) AS count ORDER BY year"
    )


def movie_distribution_by_release_year() -> list[dict]:
    """Count movies whose title ends with a four-digit release year."""
    return read_query(
        r"MATCH (m:Movie) WHERE m.title =~ '.*\\([0-9]{4}\\)$' WITH toInteger(substring(m.title, size(m.title) - 5, 4)) AS year RETURN year, count(*) AS count ORDER BY year"
    )

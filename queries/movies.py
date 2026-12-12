from database.connection import read_query


def search_movies(title: str, limit: int = 20) -> list[dict]:
    """Search movie titles case-insensitively."""
    return read_query(
        "MATCH (m:Movie) WHERE toLower(m.title) CONTAINS toLower($title) RETURN m.movieId AS movie_id, m.title AS title ORDER BY title, movie_id LIMIT $limit",
        title=title,
        limit=limit,
    )


def movies_by_genre(genre: str, limit: int = 20) -> list[dict]:
    return read_query(
        "MATCH (m:Movie)-[:HAS_GENRE]->(g:Genre {name: $genre}) RETURN m.movieId AS movie_id, m.title AS title ORDER BY title, movie_id LIMIT $limit",
        genre=genre,
        limit=limit,
    )


def movie_details(movie_id: int) -> dict | None:
    """Return movie details or None if the movie does not exist."""
    rows = read_query(
        """
        MATCH (m:Movie {movieId: $movie_id})
        OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
        WITH m, collect(DISTINCT g.name) AS genres
        OPTIONAL MATCH (m)<-[r:RATED]-(:User)
        RETURN m.movieId AS movie_id, m.title AS title, genres,
               avg(r.rating) AS average_rating, count(r) AS rating_count
    """,
        movie_id=movie_id,
    )
    return rows[0] if rows else None


def movie_rating_distribution(movie_id: int) -> list[dict]:
    return read_query(
        "MATCH (:User)-[r:RATED]->(:Movie {movieId: $movie_id}) RETURN r.rating AS rating, count(r) AS count ORDER BY rating",
        movie_id=movie_id,
    )


def similar_movies_by_genre(movie_id: int, limit: int = 10) -> list[dict]:
    """Return other movies ordered by their number of shared genres."""
    return read_query(
        "MATCH (:Movie {movieId: $movie_id})-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(other:Movie) WHERE other.movieId <> $movie_id RETURN other.movieId AS movie_id, other.title AS title, count(DISTINCT g) AS shared_genre_count, collect(DISTINCT g.name) AS shared_genres ORDER BY shared_genre_count DESC, title, movie_id LIMIT $limit",
        movie_id=movie_id,
        limit=limit,
    )

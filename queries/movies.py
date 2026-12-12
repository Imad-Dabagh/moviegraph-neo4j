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


def discover_movies(
    title: str = "",
    genre: str | None = None,
    sort_by: str = "popularity",
    limit: int = 30,
) -> list[dict]:
    if sort_by not in {"popularity", "rating", "title"}:
        raise ValueError("Unknown movie sort order")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    return read_query(
        """
        MATCH (movie:Movie)
        WHERE toLower(movie.title) CONTAINS toLower($title)
          AND ($genre IS NULL OR EXISTS {
              MATCH (movie)-[:HAS_GENRE]->(:Genre {name: $genre})
          })
        OPTIONAL MATCH (movie)<-[rating:RATED]-(:User)
        WITH movie, count(rating) AS rating_count, avg(rating.rating) AS average_rating
        ORDER BY CASE WHEN $sort_by = 'popularity' THEN rating_count ELSE 0 END DESC,
                 CASE WHEN $sort_by = 'rating' THEN coalesce(average_rating, -1) ELSE 0 END DESC,
                 movie.title, movie.movieId
        LIMIT $limit
        OPTIONAL MATCH (movie)-[:HAS_GENRE]->(genre:Genre)
        WITH movie, rating_count, average_rating, genre ORDER BY genre.name
        WITH movie, rating_count, average_rating, collect(genre.name) AS genres
        RETURN movie.movieId AS movie_id, movie.title AS title, genres,
               rating_count, average_rating
        ORDER BY CASE WHEN $sort_by = 'popularity' THEN rating_count ELSE 0 END DESC,
                 CASE WHEN $sort_by = 'rating' THEN coalesce(average_rating, -1) ELSE 0 END DESC,
                 title, movie_id
        """,
        title=title,
        genre=genre,
        sort_by=sort_by,
        limit=limit,
    )

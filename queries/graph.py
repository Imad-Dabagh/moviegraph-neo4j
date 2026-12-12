from database.connection import read_query


def movie_graph(movie_id: int) -> dict | None:
    rows = read_query(
        """
        MATCH (movie:Movie {movieId: $movie_id})
        CALL (movie) {
            OPTIONAL MATCH (movie)-[:HAS_GENRE]->(genre:Genre)
            WITH genre ORDER BY genre.name
            RETURN collect(genre.name) AS genres
        }
        CALL (movie) {
            MATCH (user:User)-[rating:RATED]->(movie)
            RETURN user.userId AS user_id, rating.rating AS rating
            ORDER BY user_id LIMIT 15
        }
        RETURN movie.movieId AS movie_id, movie.title AS title, genres,
               collect({user_id: user_id, rating: rating}) AS users
        """,
        movie_id=movie_id,
    )
    if rows:
        return rows[0]
    rows = read_query(
        """
        MATCH (movie:Movie {movieId: $movie_id})
        OPTIONAL MATCH (movie)-[:HAS_GENRE]->(genre:Genre)
        RETURN movie.movieId AS movie_id, movie.title AS title,
               collect(genre.name) AS genres, [] AS users
        """,
        movie_id=movie_id,
    )
    return rows[0] if rows else None

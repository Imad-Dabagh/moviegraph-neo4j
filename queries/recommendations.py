from database.connection import read_query


def popularity_candidates(
    min_rating_count: int, limit: int, user_id: int | None
) -> list[dict]:
    return read_query(
        """
        MATCH (movie:Movie)<-[rating:RATED]-(:User)
        WHERE $user_id IS NULL OR NOT EXISTS {
            MATCH (:User {userId: $user_id})-[:RATED]->(movie)
        }
        WITH movie, count(rating) AS rating_count, avg(rating.rating) AS average_rating
        WHERE rating_count >= $min_rating_count
        RETURN movie.movieId AS movie_id, movie.title AS title, average_rating, rating_count
        ORDER BY average_rating DESC, rating_count DESC, title, movie_id
        LIMIT $limit
        """,
        min_rating_count=min_rating_count,
        limit=limit,
        user_id=user_id,
    )


def content_candidates(user_id: int, preferences: list[dict], limit: int) -> list[dict]:
    return read_query(
        """
        MATCH (user:User {userId: $user_id})
        UNWIND $preferences AS preference
        MATCH (genre:Genre {name: preference.genre})<-[:HAS_GENRE]-(movie:Movie)
        WHERE NOT EXISTS { MATCH (user)-[:RATED]->(movie) }
        WITH movie, round(sum(preference.weight), 8) AS genre_relevance, collect(genre.name) AS matching_genres
        OPTIONAL MATCH (:User)-[rating:RATED]->(movie)
        WITH movie, genre_relevance, matching_genres, avg(rating.rating) AS average_rating,
             count(rating) AS rating_count
        RETURN movie.movieId AS movie_id, movie.title AS title, genre_relevance,
               matching_genres, average_rating, rating_count
        ORDER BY genre_relevance DESC, coalesce(average_rating, 0) DESC, rating_count DESC, title, movie_id
        LIMIT $limit
        """,
        user_id=user_id,
        preferences=preferences,
        limit=limit,
    )


def collaborative_candidates(
    user_id: int, min_rating: float, min_shared: int, max_similar_users: int, limit: int
) -> list[dict]:
    return read_query(
        """
        MATCH (user:User {userId: $user_id})-[own:RATED]->(liked:Movie)<-[peer_rating:RATED]-(peer:User)
        WHERE own.rating >= $min_rating AND peer_rating.rating >= $min_rating AND peer <> user
        WITH user, peer, count(DISTINCT liked) AS shared
        WHERE shared >= $min_shared
        CALL (user) {
            MATCH (user)-[r:RATED]->(m:Movie) WHERE r.rating >= $min_rating
            RETURN count(DISTINCT m) AS user_likes
        }
        CALL (peer) {
            MATCH (peer)-[r:RATED]->(m:Movie) WHERE r.rating >= $min_rating
            RETURN count(DISTINCT m) AS peer_likes
        }
        WITH user, peer, shared, toFloat(shared) / (user_likes + peer_likes - shared) AS similarity
        ORDER BY similarity DESC, shared DESC, peer.userId
        LIMIT $max_similar_users
        MATCH (peer)-[recommendation:RATED]->(movie:Movie)
        WHERE recommendation.rating >= $min_rating
          AND NOT EXISTS { MATCH (user)-[:RATED]->(movie) }
        WITH movie, round(sum(similarity * recommendation.rating) / sum(similarity), 8) AS score,
             count(DISTINCT peer) AS supporting_users, max(similarity) AS max_similarity
        CALL (movie) {
            MATCH (:User)-[rating:RATED]->(movie)
            RETURN avg(rating.rating) AS average_rating, count(rating) AS rating_count
        }
        RETURN movie.movieId AS movie_id, movie.title AS title, score, supporting_users,
               max_similarity, average_rating, rating_count
        ORDER BY score DESC, supporting_users DESC, title, movie_id
        LIMIT $limit
        """,
        user_id=user_id,
        min_rating=min_rating,
        min_shared=min_shared,
        max_similar_users=max_similar_users,
        limit=limit,
    )

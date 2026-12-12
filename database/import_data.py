import csv
import os
from pathlib import Path

from dotenv import load_dotenv

from database.connection import get_driver
from database.schema import create_constraints

BATCH_SIZE = 1000
DATA = Path(__file__).resolve().parent.parent / "data"

MOVIES_QUERY = """
UNWIND $rows AS row
MERGE (movie:Movie {movieId: row.movieId})
SET movie.title = row.title
WITH movie, row
UNWIND row.genres AS genre_name
MERGE (genre:Genre {name: genre_name})
MERGE (movie)-[:HAS_GENRE]->(genre)
"""

RATINGS_QUERY = """
UNWIND $rows AS row
MATCH (movie:Movie {movieId: row.movieId})
MERGE (user:User {userId: row.userId})
MERGE (user)-[rated:RATED]->(movie)
SET rated.rating = row.rating, rated.timestamp = row.timestamp
"""


def batches(rows):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) == BATCH_SIZE:
            yield batch
            batch = []
    if batch:
        yield batch


def movie_rows():
    with (DATA / "movies.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            genres = (
                []
                if row["genres"] == "(no genres listed)"
                else row["genres"].split("|")
            )
            yield {
                "movieId": int(row["movieId"]),
                "title": row["title"],
                "genres": genres,
            }


def rating_rows():
    with (DATA / "ratings.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            yield {
                "userId": int(row["userId"]),
                "movieId": int(row["movieId"]),
                "rating": float(row["rating"]),
                "timestamp": int(row["timestamp"]),
            }


def import_batches(session, rows, query, label):
    count = 0
    for batch in batches(rows):
        session.run(query, rows=batch).consume()
        count += len(batch)
        print(f"{label}: {count} rows processed", flush=True)


def main():
    load_dotenv()
    database = os.getenv("NEO4J_DATABASE")
    if not database:
        raise ValueError("Set NEO4J_DATABASE in .env.")
    with get_driver() as driver, driver.session(database=database) as session:
        create_constraints(session)
        import_batches(session, movie_rows(), MOVIES_QUERY, "Movies")
        import_batches(session, rating_rows(), RATINGS_QUERY, "Ratings")


if __name__ == "__main__":
    main()

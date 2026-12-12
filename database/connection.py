import os

from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError


def get_driver():
    load_dotenv()
    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USERNAME")
    password = os.getenv("NEO4J_PASSWORD")
    if not uri or not username or not password or password == "your_password_here":
        raise ValueError("Set NEO4J_URI, NEO4J_USERNAME and NEO4J_PASSWORD in .env.")
    return GraphDatabase.driver(uri, auth=(username, password))


def test_connection():
    """Verify server connectivity and execute a read in the configured database."""
    load_dotenv()
    database = os.getenv("NEO4J_DATABASE")
    if not database:
        raise ValueError("Set NEO4J_DATABASE in .env.")
    with get_driver() as driver:
        driver.verify_connectivity()
        with driver.session(database=database) as session:
            session.run("RETURN 1 AS result").single(strict=True)
    print(f"Connected to the Neo4j server and database '{database}'.")


def read_query(query: str, **parameters) -> list[dict]:
    with get_driver() as driver:
        database = os.getenv("NEO4J_DATABASE")
        if not database:
            raise ValueError("Set NEO4J_DATABASE in .env.")
        with driver.session(database=database, default_access_mode="READ") as session:
            return session.execute_read(
                lambda tx: [record.data() for record in tx.run(query, **parameters)]
            )


if __name__ == "__main__":
    try:
        test_connection()
    except (ValueError, Neo4jError, OSError) as error:
        print(f"Connection test failed: {error}")
        raise SystemExit(1)

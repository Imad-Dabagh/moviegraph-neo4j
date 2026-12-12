from neo4j import Session


def create_constraints(session: Session) -> None:
    for label, prop in (("User", "userId"), ("Movie", "movieId"), ("Genre", "name")):
        session.run(
            f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) REQUIRE n.{prop} IS UNIQUE"
        ).consume()

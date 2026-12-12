# MovieGraph

MovieGraph is an academic film recommendation and data analysis project built with Neo4j and Streamlit. Its interface is in French; it uses MovieLens ratings to explore a graph of users, movies and genres.

## Objectives

- Model and query relationships in a graph database.
- Explore a movie catalogue and rating patterns.
- Compare three understandable recommendation approaches.
- Visualize a small neighbourhood of the graph interactively.

## Application

- **Vue d’ensemble**: catalogue and rating statistics, interactive charts and movie rankings.
- **Explorateur de films**: search and filter movies, inspect ratings and browse films with shared genres.
- **Recommandations**: configure and compare popularity, genre preference and similar-user recommendations.
- **Explorateur de graphe**: view a movie, its genres and up to 15 users who rated it in an interactive Pyvis graph.

## Technology stack

Python, Neo4j and the Neo4j Python driver, Streamlit, Plotly, Pyvis and python-dotenv.

## Dataset and attribution

The project uses [MovieLens Latest Small](https://grouplens.org/datasets/movielens/latest/), provided by GroupLens Research at the University of Minnesota. The included release describes 100,836 ratings from 610 users across 9,742 movies. The application imports `movies.csv` and `ratings.csv`; tags and links are not imported. The latest dataset may change over time. Review the [dataset README and usage terms](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html) before use or redistribution.

The [official MovieLens Small usage license](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html#usage-license) permits research use and redistribution, including transformed data, under the same license conditions. Publications using the dataset must acknowledge it, users must not imply endorsement by GroupLens or the University of Minnesota, and commercial or revenue-bearing use requires prior permission from GroupLens. The data and scripts are provided without warranty; consult the official terms for the full conditions.

Attribution: F. Maxwell Harper and Joseph A. Konstan, *The MovieLens Datasets: History and Context*, ACM Transactions on Interactive Intelligent Systems, 5(4), 2015. [DOI: 10.1145/2827872](https://doi.org/10.1145/2827872).

## Graph model

```mermaid
flowchart LR
    U["User<br/>userId"] -->|"RATED<br/>rating, timestamp"| M["Movie<br/>movieId, title"]
    M -->|HAS_GENRE| G["Genre<br/>name"]
```

Uniqueness constraints protect `User.userId`, `Movie.movieId` and `Genre.name`. Ratings use the MovieLens numeric rating and Unix timestamp.

## Recommendation methods

- **Popularity:** movies meeting a minimum rating count are ordered by average rating, then number of ratings. An optional user filter excludes already rated movies.
- **Content:** genres receive weights based on the user's highly rated movies. Unseen movies are ranked by the sum of their matching genre weights, followed by community rating and rating count.
- **Collaborative filtering:** users are compared using Jaccard similarity between their sets of highly rated movies. After a minimum number of shared movies, up to the configured number of similar users contribute to a similarity-weighted rating for unseen candidates.

Thresholds and result limits can be adjusted in the application. Collaborative scores are weighted ratings, not probabilities of success.

## Project structure

```text
moviegraph-neo4j/
├── .streamlit/config.toml
├── assets/styles.css
├── components/          # Metrics, charts and graph rendering
├── data/                # Local MovieLens CSV files (not tracked)
├── database/            # Neo4j connection, constraints and import
├── pages/               # Four Streamlit pages
├── queries/             # Read-only Cypher queries
├── services/            # Recommendation orchestration
├── app.py               # Streamlit configuration and navigation
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and configuration

The project was developed on Windows with Python 3.12 and Neo4j Desktop. The database connection was verified with Neo4j 2026.11.0. Install Python and run a local Neo4j instance with a database named `moviegraph`, or adjust the settings below to match your setup.

From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and replace `your_password_here` with your Neo4j password. Update the URI, username and database name if needed. Keep `.env` private. Start the instance and database, then verify connectivity:

```powershell
.\.venv\Scripts\python.exe -m database.connection
```

## Download and import the data

Download [MovieLens Small](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip) and extract the archive. Copy `movies.csv` and `ratings.csv` directly into the project’s `data/` directory, then run:

```powershell
.\.venv\Scripts\python.exe -m database.import_data
```

The importer creates uniqueness constraints and loads movies and genres before users and ratings in batches. It uses `MERGE` to support repeated imports; it does not delete existing data. The configured Neo4j account needs permission to create constraints and write to the database.

## Run the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit. Keep the Neo4j instance and database running. Analytical results are cached for five minutes.

## Screenshots

Screenshots can be added here after capturing the application.

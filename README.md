# MovieGraph

Système de recommandation de films et d'analyse de données avec Neo4j.

## Setup

Create a Python virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set your Neo4j password in `.env`. Keep it private. Start the Neo4j instance and the `moviegraph` database, then verify the connection:

```powershell
.\.venv\Scripts\python.exe -m database.connection
```

Place `movies.csv` and `ratings.csv` from [MovieLens Small](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip) directly in `data/`. When an import is needed, run from the project root:

```powershell
.\.venv\Scripts\python.exe -m database.import_data
```

The importer uses batches and `MERGE`, so it can be run again without duplicating imported records. It creates uniqueness constraints and does not delete existing data.

## Project structure

- `database/connection.py`: connection and read-only query helper.
- `database/schema.py`: uniqueness constraints for the importer.
- `database/import_data.py`: MovieLens import.
- `queries/analytics.py`: global statistics and aggregations.
- `queries/movies.py`: movie searches and details.
- `queries/users.py`: user history and preferences.
- `app.py`: application configuration and navigation.
- `pages/overview.py`: French analytics overview.
- `components/`: reusable metrics and Plotly charts.
- `.streamlit/config.toml`: dark application theme.

Query functions return dictionaries or lists of dictionaries. For example:

```python
from queries.analytics import global_totals
from queries.movies import movie_details

print(global_totals())
print(movie_details(1))
```

## Run the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The overview reads analytics from Neo4j and caches results for five minutes. Keep the instance and database running while using the application.

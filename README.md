# MovieGraph

Système de recommandation de films et d'analyse de données avec Neo4j.

## Setup

The project uses Python, Neo4j, Streamlit, Pandas, Plotly, Pyvis and python-dotenv.
Download the [MovieLens Small dataset](https://files.grouplens.org/datasets/movielens/ml-latest-small.zip)
and extract it into `data/` so its files are in `data/ml-latest-small/`.

1. Open `.env` and replace `your_password_here` with your Neo4j password. Keep this file private.
2. Ensure the existing Neo4j instance and `moviegraph` database are running.
3. In PowerShell, from this directory, run:

   ```powershell
   .\.venv\Scripts\python.exe database.py
   ```

The test verifies server connectivity and runs a read-only query against the configured database.
To reinstall the dependencies in the virtual environment, run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The dataset has not been imported. The import, queries and dashboard files are placeholders for future work.

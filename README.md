# Movie Data Pipeline Project

## Overview
This project implements a simple Data Engineering pipeline (ETL) to ingest, transform, and load movie data from two distinct sources into a structured database for analytics.

* **Source 1 (CSV):** MovieLens 'small' dataset (`movies.csv`, `ratings.csv`).
* **Source 2 (API):** OMDb API for enrichment (Director, Plot, IMDb Rating).
* **Destination:** SQLite (serverless, file-based relational database).

## Setup & Run Instructions

### Prerequisites
1.  **Python:** Python 3.x is required.
2.  **Raw Data:** The `movies.csv` and `ratings.csv` files must be placed in the project directory.

### Environment Setup
The pipeline uses `pandas` and `requests`.

1.  Open your command line/terminal.
2.  Install the required libraries:
    ```bash
    python -m pip install pandas requests
    ```

### Execution
The `etl.py` script performs all three steps: Extract, Transform, and Load.

1.  Ensure the provided OMDb API key (`4913920f`) is present in `etl.py`.
2.  Run the pipeline from the project directory:
    ```bash
    python etl.py
    ```

**Output:** A new file named `movie_pipeline.db` will be created in the directory, containing all the loaded data.

### Analytics (Task 5)
The analytical queries are saved in `queries.sql`. These can be executed using any SQLite client against the `movie_pipeline.db` file.

## Design Choices & Assumptions

### 1. Database Choice (SQLite)
SQLite was chosen for its simplicity, speed, and zero-configuration nature, making the project fully portable and self-contained.

### 2. Data Modeling
The data is modeled using four tables (`movies`, `ratings`, `genres`, `movie_genres`) to maintain integrity and avoid data duplication, following best practices for relational design.

### 3. API Constraint Management (100 Movie Limit)
To manage the execution time and adhere to API rate limits, the `etl.py` script is explicitly limited to processing and enriching only the **first 100 movies**. The `ratings.csv` data is filtered to only include ratings corresponding to these 100 movies.

### 4. Idempotency
The SQLite loading step uses `if_exists='replace'` to ensure that every time `etl.py` is run, the old tables are dropped and fresh data is loaded.
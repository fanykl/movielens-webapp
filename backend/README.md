# MovieLens Backend

Backend implementation for the MovieLens Web Application assignment.

The backend is implemented with Python FastAPI and uses an SQLite database populated from the MovieLens Latest Small dataset.

## Technologies

- Python 3.10+
- FastAPI
- Uvicorn
- SQLite
- Pandas

## Project Structure

```text
backend/
├── data/
│   ├── movies.csv
│   ├── ratings.csv
│   └── tags.csv
├── create_db.py
├── database.py
├── main.py
├── recommender.py
├── requirements.txt
├── README.md
└── movielens.db
```

## Dataset

Download the MovieLens Latest Small dataset from:

```text
https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
```

After extracting it, copy these files into `backend/data/`:

```text
movies.csv
ratings.csv
tags.csv
```

The `links.csv` file is not required, because the assignment only requires the `movies`, `ratings`, and `tags` tables.

## Setup

From inside the `backend/` directory, create and activate a virtual environment.

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Create the Database

Make sure the required CSV files exist in `backend/data/`.

Then run:

```bash
python create_db.py
```

This creates and populates the SQLite database:

```text
movielens.db
```

The database contains:

- `movies`
- `ratings`
- `tags`

## Run the Backend

From inside the `backend/` directory, run:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

The backend will run at:

```text
http://localhost:3000
```

FastAPI documentation is available at:

```text
http://localhost:3000/docs
```

## API Base URL

```text
http://localhost:3000/movielens/api
```

## API Endpoints

### Search Movies

```http
GET /movielens/api/movies?search={keyword}
```

Returns movies whose title contains the given keyword.

### Get Ratings for a Movie

```http
GET /movielens/api/ratings/{movieId}
```

Returns the movie information, all ratings for the movie, and its average rating.

### Add a New Movie

```http
POST /movielens/api/movies
```

Request body:

```json
{
  "title": "Movie Title",
  "genres": "Action|Drama"
}
```

The backend assigns a new unique `movieId`.

### Get Recommendations

```http
POST /movielens/api/recommendations
```

Request body:

```json
{
  "ratings": [
    { "movieId": 1, "rating": 5.0 },
    { "movieId": 260, "rating": 5.0 },
    { "movieId": 296, "rating": 4.5 }
  ]
}
```

Returns personalized movie recommendations.

## Recommendation Algorithm

The recommendation endpoint uses user-based collaborative filtering.

Steps:

1. The web application user provides temporary movie ratings.
2. The backend finds MovieLens users with overlapping rated movies.
3. Similarity is computed using Pearson correlation on co-rated movies.
4. The top-K most similar users are selected.
5. Candidate movies are selected from movies rated by similar users but not by the web user.
6. Predicted ratings are computed.
7. The top-N movies are returned as recommendations.

The ratings submitted for recommendations are not stored in the database.

## CORS

CORS is enabled so that the frontend can call the backend while running from a different local server.

Example:

```text
frontend: http://localhost:5500
backend:  http://localhost:3000
```

## Run with Frontend

Start the backend first:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

Then open a second terminal, go to the `frontend/` directory, and run:

```bash
python -m http.server 5500
```

Open:

```text
http://localhost:5500
```

## Notes

- Do not commit the `venv/` directory.
- The database can be recreated by running `python create_db.py`.
- The API can be tested through `http://localhost:3000/docs`.
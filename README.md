# MovieLens Web Application

This project is a web application for exploring the MovieLens Latest Small dataset, adding new movies, rating movies, and generating personalized movie recommendations.

It was developed for the Web Applications Development assignment.

## Main Functionality

The application allows users to:

- Search movies by title keyword
- View the average rating of a movie
- Add a new movie with title and genres
- Rate movies during the current browser session
- Request personalized movie recommendations based on the ratings they provide

The ratings submitted by the web application user are stored only in browser memory during the session and are not permanently stored in the database.

## Project Structure

```text
movielens-webapp/
├── backend/
│   ├── data/
│   ├── create_db.py
│   ├── database.py
│   ├── main.py
│   ├── recommender.py
│   ├── requirements.txt
│   └── README.md
│
├── frontend/
│   ├── index.html
│   ├── index.css
│   └── index.js
│
├── .gitignore
└── README.md
```

## Technologies Used

### Backend

- Python
- FastAPI
- Uvicorn
- SQLite
- Pandas

### Frontend

- HTML
- CSS
- Vanilla JavaScript

No frontend frameworks or external JavaScript libraries are used.

## Dataset

The application uses the MovieLens Latest Small dataset.

Dataset download link:

```text
https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
```

The backend uses the following CSV files:

```text
movies.csv
ratings.csv
tags.csv
```

These files are loaded into an SQLite database using the `backend/create_db.py` script.

## Backend

The backend exposes RESTful APIs under the base URL:

```text
http://localhost:3000/movielens/api
```

Implemented API endpoints:

```text
GET  /movielens/api/movies?search={keyword}
GET  /movielens/api/ratings/{movieId}
POST /movielens/api/movies
POST /movielens/api/recommendations
```

The recommendation endpoint uses user-based collaborative filtering with Pearson correlation.

Detailed backend setup and API documentation are available in:

```text
backend/README.md
```

## Frontend

The frontend is implemented with plain HTML, CSS, and JavaScript.

It provides:

- A search form for finding movies
- A table for displaying search results
- A button for loading the average rating of a movie
- Inputs for adding session ratings
- A form for adding new movies
- A recommendations section

The frontend communicates with the backend using the Fetch API.

## How to Run

### 1. Start the backend

Open a terminal and go to the `backend/` directory:

```bash
cd backend
```

Create and activate a virtual environment if needed:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Make sure the MovieLens CSV files exist in:

```text
backend/data/
```

Create the database:

```bash
python create_db.py
```

Start the backend server:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

The backend will be available at:

```text
http://localhost:3000
```

FastAPI documentation is available at:

```text
http://localhost:3000/docs
```

### 2. Start the frontend

Open a second terminal and go to the `frontend/` directory:

```bash
cd frontend
```

Start a simple HTTP server:

```bash
python -m http.server 5500
```

Open the application in the browser:

```text
http://localhost:5500
```

## Notes

- The `venv/` directory is not included in version control.
- The SQLite database can be recreated by running `python create_db.py`.
- The frontend stores user ratings only temporarily in browser memory.
- The backend enables CORS so that the frontend can call the API while running on a different local port.
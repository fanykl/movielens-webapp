import sqlite3
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "movielens.db"


def get_connection() -> sqlite3.Connection:
    """
    Create a SQLite connection.
    Row factory allows us to access rows as dictionary-like objects.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a SQLite row to a normal Python dictionary."""
    return dict(row)


def search_movies(keyword: str) -> list[dict[str, Any]]:
    """
    Return movies whose title contains the keyword, case-insensitive.
    """
    search_pattern = f"%{keyword.lower()}%"

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT movieId, title, genres
            FROM movies
            WHERE LOWER(title) LIKE ?
            ORDER BY title
            LIMIT 100
            """,
            (search_pattern,),
        )
        rows = cursor.fetchall()

    return [row_to_dict(row) for row in rows]


def get_movie_by_id(movie_id: int) -> dict[str, Any] | None:
    """Return one movie by movieId, or None if it does not exist."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT movieId, title, genres
            FROM movies
            WHERE movieId = ?
            """,
            (movie_id,),
        )
        row = cursor.fetchone()

    return row_to_dict(row) if row else None


def get_ratings_for_movie(movie_id: int) -> list[dict[str, Any]]:
    """Return all ratings for a movie."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT userId, movieId, rating, timestamp
            FROM ratings
            WHERE movieId = ?
            ORDER BY userId
            """,
            (movie_id,),
        )
        rows = cursor.fetchall()

    return [row_to_dict(row) for row in rows]


def get_average_rating_for_movie(movie_id: int) -> float | None:
    """Return the average rating for a movie, or None if it has no ratings."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT AVG(rating) AS averageRating
            FROM ratings
            WHERE movieId = ?
            """,
            (movie_id,),
        )
        row = cursor.fetchone()

    average_rating = row["averageRating"]

    if average_rating is None:
        return None

    return round(float(average_rating), 2)


def get_next_movie_id() -> int:
    """Return the next unique movieId."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT MAX(movieId) AS maxMovieId FROM movies")
        row = cursor.fetchone()

    max_movie_id = row["maxMovieId"]

    if max_movie_id is None:
        return 1

    return int(max_movie_id) + 1


def add_movie(title: str, genres: str) -> int:
    """
    Add a new movie and return its generated movieId.
    """
    new_movie_id = get_next_movie_id()

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO movies (movieId, title, genres)
            VALUES (?, ?, ?)
            """,
            (new_movie_id, title, genres),
        )
        conn.commit()

    return new_movie_id
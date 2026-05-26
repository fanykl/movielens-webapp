import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "movielens.db"


def create_connection():
    """Create and return a connection to the SQLite database."""
    return sqlite3.connect(DB_PATH)


def create_tables(conn):
    """Drop existing tables and create fresh tables based on the MovieLens CSV structure."""
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS movies")
    cursor.execute("DROP TABLE IF EXISTS ratings")
    cursor.execute("DROP TABLE IF EXISTS tags")

    cursor.execute("""
        CREATE TABLE movies (
            movieId INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            genres TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE ratings (
            userId INTEGER NOT NULL,
            movieId INTEGER NOT NULL,
            rating REAL NOT NULL,
            timestamp INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE tags (
            userId INTEGER NOT NULL,
            movieId INTEGER NOT NULL,
            tag TEXT NOT NULL,
            timestamp INTEGER NOT NULL
        )
    """)

    conn.commit()


def ensure_csv_files_exist():
    """Check that the required CSV files exist before creating the database."""
    required_files = [
        DATA_DIR / "movies.csv",
        DATA_DIR / "ratings.csv",
        DATA_DIR / "tags.csv",
    ]

    missing_files = [str(file_path) for file_path in required_files if not file_path.exists()]

    if missing_files:
        missing = "\n".join(missing_files)
        raise FileNotFoundError(f"Missing required CSV file(s):\n{missing}")


def load_csv_to_database(conn):
    """Load MovieLens CSV data into the SQLite tables."""
    movies_df = pd.read_csv(DATA_DIR / "movies.csv")
    ratings_df = pd.read_csv(DATA_DIR / "ratings.csv")
    tags_df = pd.read_csv(DATA_DIR / "tags.csv")

    movies_df.to_sql("movies", conn, if_exists="append", index=False)
    ratings_df.to_sql("ratings", conn, if_exists="append", index=False)
    tags_df.to_sql("tags", conn, if_exists="append", index=False)

    conn.commit()


def create_indexes(conn):
    """Create indexes for faster search, rating lookup, and recommendation queries."""
    cursor = conn.cursor()

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(title)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_ratings_movieId ON ratings(movieId)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_ratings_userId ON ratings(userId)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_ratings_user_movie ON ratings(userId, movieId)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tags_movieId ON tags(movieId)")

    conn.commit()


def print_summary(conn):
    """Print row counts for all created tables."""
    cursor = conn.cursor()

    for table_name in ["movies", "ratings", "tags"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]
        print(f"{table_name}: {row_count} rows")

    print(f"Database created at: {DB_PATH}")


def main():
    ensure_csv_files_exist()

    conn = create_connection()

    try:
        create_tables(conn)
        load_csv_to_database(conn)
        create_indexes(conn)
        print_summary(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
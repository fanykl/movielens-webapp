import math
import sqlite3
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "movielens.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def pearson_similarity(user_ratings: dict[int, float], other_ratings: dict[int, float]) -> float:
    """
    Compute Pearson correlation between the web application user and one MovieLens user.
    Only co-rated movies are used.
    """
    common_movie_ids = set(user_ratings.keys()) & set(other_ratings.keys())

    if len(common_movie_ids) < 2:
        return 0.0

    user_values = [user_ratings[movie_id] for movie_id in common_movie_ids]
    other_values = [other_ratings[movie_id] for movie_id in common_movie_ids]

    user_mean = sum(user_values) / len(user_values)
    other_mean = sum(other_values) / len(other_values)

    numerator = sum(
        (user_ratings[movie_id] - user_mean) * (other_ratings[movie_id] - other_mean)
        for movie_id in common_movie_ids
    )

    user_denominator = math.sqrt(
        sum((user_ratings[movie_id] - user_mean) ** 2 for movie_id in common_movie_ids)
    )

    other_denominator = math.sqrt(
        sum((other_ratings[movie_id] - other_mean) ** 2 for movie_id in common_movie_ids)
    )

    denominator = user_denominator * other_denominator

    if denominator == 0:
        return 0.0

    return numerator / denominator


def get_candidate_users(user_movie_ids: list[int]) -> dict[int, dict[int, float]]:
    """
    Find MovieLens users who have rated at least one movie rated by the web application user.
    Then return all their ratings, because we need them later for candidate recommendations.
    """
    if not user_movie_ids:
        return {}

    placeholders = ",".join("?" for _ in user_movie_ids)

    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            f"""
            SELECT DISTINCT userId
            FROM ratings
            WHERE movieId IN ({placeholders})
            """,
            user_movie_ids,
        )

        user_ids = [row["userId"] for row in cursor.fetchall()]

        if not user_ids:
            return {}

        user_placeholders = ",".join("?" for _ in user_ids)

        cursor.execute(
            f"""
            SELECT userId, movieId, rating
            FROM ratings
            WHERE userId IN ({user_placeholders})
            """,
            user_ids,
        )

        rows = cursor.fetchall()

    ratings_by_user: dict[int, dict[int, float]] = {}

    for row in rows:
        user_id = int(row["userId"])
        movie_id = int(row["movieId"])
        rating = float(row["rating"])

        if user_id not in ratings_by_user:
            ratings_by_user[user_id] = {}

        ratings_by_user[user_id][movie_id] = rating

    return ratings_by_user


def get_movie_details(movie_ids: list[int]) -> dict[int, dict[str, Any]]:
    """
    Fetch movie title and genres for the recommended movie IDs.
    """
    if not movie_ids:
        return {}

    placeholders = ",".join("?" for _ in movie_ids)

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            f"""
            SELECT movieId, title, genres
            FROM movies
            WHERE movieId IN ({placeholders})
            """,
            movie_ids,
        )
        rows = cursor.fetchall()

    return {
        int(row["movieId"]): {
            "movieId": int(row["movieId"]),
            "title": row["title"],
            "genres": row["genres"],
        }
        for row in rows
    }


def recommend_movies(
    input_ratings: list[dict[str, Any]],
    k: int = 20,
    n: int = 10,
) -> list[dict[str, Any]]:
    """
    Generate recommendations using user-based collaborative filtering.

    k: number of nearest neighbors
    n: number of recommendations returned
    """
    user_ratings: dict[int, float] = {
        int(item["movieId"]): float(item["rating"])
        for item in input_ratings
    }

    if len(user_ratings) < 2:
        raise ValueError("At least two ratings are required to compute recommendations.")

    user_mean = sum(user_ratings.values()) / len(user_ratings)
    user_movie_ids = list(user_ratings.keys())

    candidate_users = get_candidate_users(user_movie_ids)

    similarities: list[tuple[int, float]] = []

    for other_user_id, other_ratings in candidate_users.items():
        similarity = pearson_similarity(user_ratings, other_ratings)

        if similarity > 0:
            similarities.append((other_user_id, similarity))

    similarities.sort(key=lambda item: item[1], reverse=True)
    nearest_neighbors = similarities[:k]

    if not nearest_neighbors:
        return []

    neighbor_ids = {user_id for user_id, _ in nearest_neighbors}
    similarity_by_user = dict(nearest_neighbors)

    candidate_movie_scores: dict[int, dict[str, float]] = {}

    for neighbor_id in neighbor_ids:
        other_ratings = candidate_users[neighbor_id]
        other_mean = sum(other_ratings.values()) / len(other_ratings)
        similarity = similarity_by_user[neighbor_id]

        for movie_id, rating in other_ratings.items():
            if movie_id in user_ratings:
                continue

            if movie_id not in candidate_movie_scores:
                candidate_movie_scores[movie_id] = {
                    "weighted_sum": 0.0,
                    "similarity_sum": 0.0,
                }

            candidate_movie_scores[movie_id]["weighted_sum"] += similarity * (rating - other_mean)
            candidate_movie_scores[movie_id]["similarity_sum"] += abs(similarity)

    predictions: list[tuple[int, float]] = []

    for movie_id, score_data in candidate_movie_scores.items():
        similarity_sum = score_data["similarity_sum"]

        if similarity_sum == 0:
            continue

        predicted_rating = user_mean + (score_data["weighted_sum"] / similarity_sum)

        # Keep ratings within MovieLens rating scale.
        predicted_rating = max(0.5, min(5.0, predicted_rating))

        predictions.append((movie_id, predicted_rating))

    predictions.sort(key=lambda item: item[1], reverse=True)
    top_predictions = predictions[:n]

    movie_details = get_movie_details([movie_id for movie_id, _ in top_predictions])

    recommendations: list[dict[str, Any]] = []

    for movie_id, predicted_rating in top_predictions:
        movie = movie_details.get(movie_id)

        if movie is None:
            continue

        recommendations.append(
            {
                "movieId": movie["movieId"],
                "title": movie["title"],
                "genres": movie["genres"],
                "predictedRating": round(predicted_rating, 2),
            }
        )

    return recommendations
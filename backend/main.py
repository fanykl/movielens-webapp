from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import database
import recommender


app = FastAPI(title="MovieLens Web Application API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MovieCreateRequest(BaseModel):
    title: str = Field(..., min_length=1)
    genres: str = Field(..., min_length=1)

class UserRating(BaseModel):
    movieId: int
    rating: float = Field(..., ge=0.5, le=5.0)


class RecommendationRequest(BaseModel):
    ratings: list[UserRating]


@app.get("/movielens/api/movies")
def search_movies(search: str = Query(..., min_length=1)):
    movies = database.search_movies(search)

    return {
        "status": "success",
        "movies": movies,
    }


@app.get("/movielens/api/ratings/{movie_id}")
def get_ratings(movie_id: int):
    movie = database.get_movie_by_id(movie_id)

    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")

    ratings = database.get_ratings_for_movie(movie_id)
    average_rating = database.get_average_rating_for_movie(movie_id)

    return {
        "status": "success",
        "movie": movie,
        "averageRating": average_rating,
        "ratings": ratings,
    }


@app.post("/movielens/api/movies")
def add_movie(request: MovieCreateRequest):
    title = request.title.strip()
    genres = request.genres.strip()

    if not title:
        raise HTTPException(status_code=400, detail="Movie title cannot be empty")

    if not genres:
        raise HTTPException(status_code=400, detail="Movie genres cannot be empty")

    movie_id = database.add_movie(title, genres)

    return {
        "status": "success",
        "movieId": movie_id,
    }
    
@app.post("/movielens/api/recommendations")
def get_recommendations(request: RecommendationRequest):
    ratings = [
        {
            "movieId": item.movieId,
            "rating": item.rating,
        }
        for item in request.ratings
    ]

    if len(ratings) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least two movie ratings are required for recommendations",
        )

    try:
        recommendations = recommender.recommend_movies(ratings, k=20, n=10)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "status": "success",
        "recommendations": recommendations,
    }


@app.get("/")
def root():
    return {
        "message": "MovieLens API is running",
        "docs": "/docs",
    }
    
    

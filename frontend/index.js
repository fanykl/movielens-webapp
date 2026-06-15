const API_BASE_URL = "http://localhost:3000/movielens/api";

const searchInput = document.getElementById("searchInput");
const searchButton = document.getElementById("searchButton");
const searchMessage = document.getElementById("searchMessage");
const moviesTableBody = document.getElementById("moviesTableBody");

const newMovieTitle = document.getElementById("newMovieTitle");
const newMovieGenres = document.getElementById("newMovieGenres");
const addMovieButton = document.getElementById("addMovieButton");
const addMovieMessage = document.getElementById("addMovieMessage");

const userRatingsTableBody = document.getElementById("userRatingsTableBody");

const recommendationsButton = document.getElementById("recommendationsButton");
const recommendationsMessage = document.getElementById("recommendationsMessage");
const recommendationsTableBody = document.getElementById("recommendationsTableBody");

const userRatings = [];

function setMessage(element, text, type) {
    element.textContent = text;
    element.className = "message";

    if (type) {
        element.classList.add(type);
    }
}

function clearTable(tableBody) {
    tableBody.innerHTML = "";
}

function createEmptyRow(tableBody, columnCount, message) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = columnCount;
    cell.textContent = message;
    cell.className = "empty-row";

    row.appendChild(cell);
    tableBody.appendChild(row);
}

async function fetchJson(url, options = {}) {
    let response;

    try {
        response = await fetch(url, options);
    } catch (error) {
        throw new Error(
            "Could not connect to the backend server. Please make sure the backend is running."
        );
    }

    let data = null;

    try {
        data = await response.json();
    } catch (error) {
        data = null;
    }

    if (!response.ok) {
        const message = data && data.detail ? data.detail : "Request failed";
        throw new Error(message);
    }

    return data;
}

async function searchMovies() {
    const keyword = searchInput.value.trim();

    if (!keyword) {
        setMessage(searchMessage, "Please enter a search keyword.", "error");
        return;
    }

    clearTable(moviesTableBody);
    setMessage(searchMessage, "Searching...", "");

    try {
        const data = await fetchJson(`${API_BASE_URL}/movies?search=${encodeURIComponent(keyword)}`);
        renderMovies(data.movies);

        if (data.movies.length === 0) {
            setMessage(searchMessage, "No movies found.", "error");
        } else {
            setMessage(searchMessage, `Found ${data.movies.length} movie(s).`, "success");
        }
    } catch (error) {
        setMessage(searchMessage, error.message, "error");
    }
}

function renderMovies(movies) {
    clearTable(moviesTableBody);

    if (!movies || movies.length === 0) {
        createEmptyRow(moviesTableBody, 6, "No movies to display.");
        return;
    }

    movies.forEach((movie) => {
        const row = document.createElement("tr");

        const movieIdCell = document.createElement("td");
        movieIdCell.textContent = movie.movieId;

        const titleCell = document.createElement("td");
        titleCell.textContent = movie.title;

        const genresCell = document.createElement("td");
        genresCell.textContent = movie.genres;

        const averageRatingCell = document.createElement("td");
        averageRatingCell.textContent = "Not loaded";

        const ratingCell = document.createElement("td");
        const ratingInput = document.createElement("input");
        ratingInput.type = "number";
        ratingInput.min = "0.5";
        ratingInput.max = "5";
        ratingInput.step = "0.5";
        ratingInput.placeholder = "0.5-5";
        ratingInput.className = "rating-input";
        ratingCell.appendChild(ratingInput);

        const actionCell = document.createElement("td");

        const averageButton = document.createElement("button");
        averageButton.textContent = "Average";
        averageButton.className = "secondary";
        averageButton.addEventListener("click", async () => {
            await loadAverageRating(movie.movieId, averageRatingCell);
        });

        const rateButton = document.createElement("button");
        rateButton.textContent = "Rate";
        rateButton.addEventListener("click", () => {
            addUserRating(movie, ratingInput.value);
        });

        actionCell.appendChild(averageButton);
        actionCell.appendChild(document.createTextNode(" "));
        actionCell.appendChild(rateButton);

        row.appendChild(movieIdCell);
        row.appendChild(titleCell);
        row.appendChild(genresCell);
        row.appendChild(averageRatingCell);
        row.appendChild(ratingCell);
        row.appendChild(actionCell);

        moviesTableBody.appendChild(row);
    });
}

async function loadAverageRating(movieId, averageRatingCell) {
    averageRatingCell.textContent = "Loading...";

    try {
        const data = await fetchJson(`${API_BASE_URL}/ratings/${movieId}`);

        if (data.averageRating === null) {
            averageRatingCell.textContent = "No ratings";
        } else {
            averageRatingCell.textContent = data.averageRating;
        }
    } catch (error) {
        averageRatingCell.textContent = "Error";
    }
}

function addUserRating(movie, ratingValue) {
    const rating = Number(ratingValue);

    if (!ratingValue || Number.isNaN(rating)) {
        setMessage(searchMessage, "Please enter a valid rating.", "error");
        return;
    }

    if (rating < 0.5 || rating > 5) {
        setMessage(searchMessage, "Rating must be between 0.5 and 5.", "error");
        return;
    }

    const existingRating = userRatings.find((item) => item.movieId === movie.movieId);

    if (existingRating) {
        existingRating.rating = rating;
        existingRating.title = movie.title;
    } else {
        userRatings.push({
            movieId: movie.movieId,
            title: movie.title,
            rating: rating,
        });
    }

    renderUserRatings();
    setMessage(searchMessage, `Rating saved for "${movie.title}".`, "success");
}

function renderUserRatings() {
    clearTable(userRatingsTableBody);

    if (userRatings.length === 0) {
        createEmptyRow(userRatingsTableBody, 4, "No ratings added yet.");
        return;
    }

    userRatings.forEach((item) => {
        const row = document.createElement("tr");

        const movieIdCell = document.createElement("td");
        movieIdCell.textContent = item.movieId;

        const titleCell = document.createElement("td");
        titleCell.textContent = item.title;

        const ratingCell = document.createElement("td");
        ratingCell.textContent = item.rating;

        const actionCell = document.createElement("td");
        const removeButton = document.createElement("button");
        removeButton.textContent = "Remove";
        removeButton.className = "danger";

        removeButton.addEventListener("click", () => {
            removeUserRating(item.movieId);
        });

        actionCell.appendChild(removeButton);

        row.appendChild(movieIdCell);
        row.appendChild(titleCell);
        row.appendChild(ratingCell);
        row.appendChild(actionCell);

        userRatingsTableBody.appendChild(row);
    });
}

function removeUserRating(movieId) {
    const index = userRatings.findIndex((item) => item.movieId === movieId);

    if (index !== -1) {
        userRatings.splice(index, 1);
    }

    renderUserRatings();
}

async function addNewMovie() {
    const title = newMovieTitle.value.trim();
    const genres = newMovieGenres.value.trim();

    if (!title) {
        setMessage(addMovieMessage, "Movie title cannot be empty.", "error");
        return;
    }

    if (!genres) {
        setMessage(addMovieMessage, "Movie genres cannot be empty.", "error");
        return;
    }

    setMessage(addMovieMessage, "Adding movie...", "");

    try {
        const data = await fetchJson(`${API_BASE_URL}/movies`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                title: title,
                genres: genres,
            }),
        });

        setMessage(addMovieMessage, `Movie added successfully with ID ${data.movieId}.`, "success");

        newMovieTitle.value = "";
        newMovieGenres.value = "";
    } catch (error) {
        setMessage(addMovieMessage, error.message, "error");
    }
}

async function getRecommendations() {
    clearTable(recommendationsTableBody);

    if (userRatings.length < 2) {
        setMessage(recommendationsMessage, "Please rate at least two movies first.", "error");
        return;
    }

    setMessage(recommendationsMessage, "Generating recommendations...", "");

    const requestRatings = userRatings.map((item) => ({
        movieId: item.movieId,
        rating: item.rating,
    }));

    try {
        const data = await fetchJson(`${API_BASE_URL}/recommendations`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                ratings: requestRatings,
            }),
        });

        renderRecommendations(data.recommendations);

        if (data.recommendations.length === 0) {
            setMessage(recommendationsMessage, "No recommendations found. Try rating more movies.", "error");
        } else {
            setMessage(recommendationsMessage, `Generated ${data.recommendations.length} recommendation(s).`, "success");
        }
    } catch (error) {
        setMessage(recommendationsMessage, error.message, "error");
    }
}

function renderRecommendations(recommendations) {
    clearTable(recommendationsTableBody);

    if (!recommendations || recommendations.length === 0) {
        createEmptyRow(recommendationsTableBody, 4, "No recommendations to display.");
        return;
    }

    recommendations.forEach((movie) => {
        const row = document.createElement("tr");

        const movieIdCell = document.createElement("td");
        movieIdCell.textContent = movie.movieId;

        const titleCell = document.createElement("td");
        titleCell.textContent = movie.title;

        const genresCell = document.createElement("td");
        genresCell.textContent = movie.genres;

        const predictedRatingCell = document.createElement("td");
        predictedRatingCell.textContent = movie.predictedRating;

        row.appendChild(movieIdCell);
        row.appendChild(titleCell);
        row.appendChild(genresCell);
        row.appendChild(predictedRatingCell);

        recommendationsTableBody.appendChild(row);
    });
}

searchButton.addEventListener("click", searchMovies);
addMovieButton.addEventListener("click", addNewMovie);
recommendationsButton.addEventListener("click", getRecommendations);

searchInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        searchMovies();
    }
});

renderUserRatings();
createEmptyRow(moviesTableBody, 6, "Search for movies to display results.");
createEmptyRow(recommendationsTableBody, 4, "No recommendations yet.");
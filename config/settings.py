import streamlit as st

NO_POSTER_PATH = "assets/no-poster.png"
REQUEST_TIMEOUT = 8

ALL_GENRES = [
    "All", "Action", "Adventure", "Animation", "Comedy", "Crime",
    "Documentary", "Drama", "Family", "Fantasy", "History",
    "Horror", "Music", "Mystery", "Romance", "Science Fiction",
    "TV Movie", "Thriller", "War", "Western",
]

POPULAR_COLLECTIONS = {
    "John Wick Collection": 404366,
    "The Dark Knight Trilogy": 263,
    "Harry Potter Collection": 1241,
    "The Lord of the Rings Collection": 119,
    "Star Wars Collection": 10,
    "Jurassic Park Collection": 328,
    "Fast & Furious Collection": 9485,
    "Pirates of the Caribbean Collection": 295,
    "X-Men Collection": 748,
    "Transformers Collection": 8650,
    "Mission: Impossible Collection": 87096,
    "The Avengers Collection": 86311,
    "The Godfather Collection": 230,
    "Toy Story Collection": 10194,
}

MOOD_OPTIONS = {
    "Adrenaline & Adventure 🏃‍♂️": {"genres": "28,12", "sort": "popularity.desc"},
    "Mystery & Psychological 🧠": {"genres": "9648,53", "sort": "vote_average.desc"},
    "Scared / Horror 👻": {"genres": "27", "sort": "popularity.desc"},
    "Feel-good & Comedy 😄": {"genres": "35,10751", "sort": "popularity.desc"},
    "Romance & Drama 💖": {"genres": "10749,18", "sort": "vote_average.desc"},
    "Sci-Fi & Fantasy 🚀": {"genres": "878,14", "sort": "popularity.desc"},
    "Animation & Family 🍿": {"genres": "16,10751", "sort": "vote_average.desc"},
}


def get_tmdb_api_key() -> str:
    try:
        api_key = str(st.secrets["TMDB_API_KEY"]).strip()
        if not api_key:
            raise ValueError("Empty TMDB_API_KEY")
        return api_key
    except Exception:
        st.error("Please configure TMDB_API_KEY in Streamlit secrets.")
        st.stop()


def get_supabase_config() -> tuple[str, str]:
    try:
        url = str(st.secrets.get("SUPABASE_URL", "")).strip().rstrip("/")
        key = str(st.secrets.get("SUPABASE_SERVICE_ROLE_KEY", "")).strip()
        return url, key
    except Exception:
        return "", ""
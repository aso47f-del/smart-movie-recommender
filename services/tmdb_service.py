import requests
import streamlit as st
from config.settings import NO_POSTER_PATH, REQUEST_TIMEOUT, get_tmdb_api_key

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_W500 = "https://image.tmdb.org/t/p/w500"
TMDB_IMAGE_W342 = "https://image.tmdb.org/t/p/w342"
TMDB_IMAGE_W185 = "https://image.tmdb.org/t/p/w185"
TMDB_IMAGE_W92 = "https://image.tmdb.org/t/p/w92"

_session = requests.Session()


def _tmdb_get(endpoint: str, params: dict | None = None, warn_msg: str | None = None) -> dict | None:
    api_key = get_tmdb_api_key()
    query_params = {"api_key": api_key}
    if params:
        query_params.update(params)

    url = f"{TMDB_BASE_URL}/{endpoint.lstrip('/')}"
    try:
        response = _session.get(url, params=query_params, timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            return response.json()
    except Exception as exc:
        if warn_msg:
            st.toast(f"{warn_msg}: {exc}", icon="⚠️")
    return None


def _poster_url(poster_path: str | None, base: str = TMDB_IMAGE_W500) -> str:
    return f"{base}{poster_path}" if poster_path else NO_POSTER_PATH


def format_tmdb_media(items: list[dict] | None, default_media_type: str = "movie") -> list[dict]:
    formatted = []
    for item in items or []:
        date_str = item.get("release_date") or item.get("first_air_date") or "N/A"
        rating = item.get("vote_average", 0.0) or 0.0
        formatted.append({
            "movie_id": item.get("id"),
            "title": item.get("title") or item.get("name") or "Untitled",
            "poster": _poster_url(item.get("poster_path")),
            "rating": round(rating, 1),
            "year": date_str[:4] if date_str != "N/A" else "N/A",
            "match": min(99, int(item.get("popularity", 50)) % 15 + 80),
            "overview": item.get("overview", ""),
            "media_type": item.get("media_type", default_media_type),
        })
    return formatted


@st.cache_data(show_spinner=False, ttl=86400)
def search_media_tmdb(query: str, media_type: str = "All") -> list[dict]:
    if media_type == "Movies":
        endpoint = "search/movie"
    elif media_type in ["TV Shows", "Anime"]:
        endpoint = "search/tv"
    else:
        endpoint = "search/multi"

    data = _tmdb_get(
        endpoint,
        params={"query": query, "language": "en-US"},
        warn_msg="⚠️ Connection error during search",
    )
    if not data:
        return []

    formatted = []
    for r in data.get("results", []):
        m_t = r.get("media_type") or ("movie" if endpoint == "search/movie" else "tv")
        if m_t not in ["movie", "tv"]:
            continue
        if media_type == "Anime":
            is_anime = (16 in r.get("genre_ids", [])) or (r.get("original_language") == "ja")
            if not is_anime:
                continue
        r["media_type"] = m_t
        formatted.append(r)
    return formatted


@st.cache_data(show_spinner=False, ttl=86400)
def search_collection_tmdb(query: str) -> list[dict]:
    data = _tmdb_get(
        "search/collection",
        params={"query": query, "language": "en-US"},
        warn_msg="⚠️ Error searching collections",
    )
    return data.get("results", []) if data else []


@st.cache_data(show_spinner=False, ttl=86400)
def search_person_tmdb(query: str) -> list[dict]:
    data = _tmdb_get(
        "search/person",
        params={"query": query, "language": "en-US"},
        warn_msg="⚠️ Error searching persons",
    )
    if not data:
        return []
    return sorted(data.get("results", []), key=lambda x: x.get("popularity", 0), reverse=True)


@st.cache_data(show_spinner=False, ttl=86400)
def get_person_details(person_id: int) -> dict:
    return _tmdb_get(f"person/{person_id}", params={"language": "en-US"}) or {}


@st.cache_data(show_spinner=False, ttl=604800)
def get_person_filmography(person_id: int) -> list[dict]:
    data = _tmdb_get(
        f"person/{person_id}/combined_credits",
        params={"language": "en-US"},
        warn_msg="⚠️ Error fetching filmography",
    )
    if not data:
        return []

    all_media_dict = {}
    for m in data.get("cast", []) + data.get("crew", []):
        m_id = m.get("id")
        m_type = m.get("media_type", "movie")
        genre_ids = m.get("genre_ids", [])
        if any(g in genre_ids for g in (10767, 10763, 10764)):
            continue
        clean_type = m_type if m_type in ["movie", "tv"] else "movie"
        unique_key = (clean_type, m_id)
        if m_id and unique_key not in all_media_dict:
            m["media_type"] = clean_type
            all_media_dict[unique_key] = m

    sorted_media = sorted(all_media_dict.values(), key=lambda x: x.get("popularity", 0), reverse=True)
    formatted_media = []
    for item in sorted_media:
        raw_rating = item.get("vote_average", 0.0)
        date_str = item.get("release_date") or item.get("first_air_date") or "N/A"
        formatted_media.append({
            "movie_id": item.get("id"),
            "title": item.get("title") or item.get("name") or "Untitled",
            "poster": _poster_url(item.get("poster_path")),
            "rating": round(raw_rating, 1) if raw_rating else 0.0,
            "year": date_str[:4] if date_str != "N/A" else "N/A",
            "media_type": item.get("media_type", "movie"),
            "popularity": item.get("popularity", 0),
        })
    return formatted_media


@st.cache_data(show_spinner=False, ttl=86400)
def discover_media_by_mood(genre_ids: str, sort_by: str, media_type: str = "movie", page: int = 1) -> tuple[list[dict], int]:
    if media_type in ["tv", "anime"]:
        genre_map_tv = {
            "28": "10759", "12": "10759", "16": "16", "35": "35", "18": "18",
            "27": "27", "10749": "10749", "878": "10765", "14": "10765",
            "9648": "9648", "53": "9648", "10751": "10751",
        }
        mapped_list = [genre_map_tv.get(g.strip(), g.strip()) for g in genre_ids.split(",")]
        genre_ids = ",".join(list(set(mapped_list)))

    endpoint = "discover/movie" if media_type == "movie" else "discover/tv"
    for vote_gte in [20, 5, 0]:
        params = {
            "with_genres": f"16,{genre_ids}" if media_type == "anime" else genre_ids,
            "sort_by": sort_by,
            "page": page,
            "language": "en-US",
            "vote_count.gte": vote_gte,
        }
        if media_type == "anime":
            params["with_original_language"] = "ja"

        data = _tmdb_get(endpoint, params=params)
        if data and data.get("results"):
            total_pages = min(data.get("total_pages", 1), 10)
            m_type = "movie" if media_type == "movie" else "tv"
            media_list = []
            for item in data["results"]:
                raw_rating = item.get("vote_average", 0.0)
                date_str = item.get("release_date") or item.get("first_air_date") or "N/A"
                media_list.append({
                    "movie_id": item.get("id"),
                    "title": item.get("title") or item.get("name") or "Untitled",
                    "poster": _poster_url(item.get("poster_path")),
                    "rating": round(raw_rating, 1) if raw_rating else 0.0,
                    "year": date_str[:4] if date_str != "N/A" else "N/A",
                    "match": int(item.get("popularity", 50)) % 15 + 80,
                    "media_type": m_type,
                })
            return media_list, total_pages
    return [], 1


@st.cache_data(show_spinner=False, ttl=604800)
def get_collection_details(collection_id: int) -> dict | None:
    data = _tmdb_get(
        f"collection/{collection_id}",
        params={"language": "en-US"},
        warn_msg="⚠️ Error fetching collection",
    )
    if not data:
        return None

    parts_sorted = sorted(data.get("parts", []), key=lambda x: x.get("release_date") or "9999")
    formatted_parts = []
    for item in parts_sorted:
        raw_rating = item.get("vote_average", 0.0)
        formatted_parts.append({
            "movie_id": item.get("id"),
            "title": item.get("title"),
            "poster": _poster_url(item.get("poster_path")),
            "rating": round(raw_rating, 1) if raw_rating else 0.0,
            "year": (item.get("release_date") or "N/A")[:4],
            "overview": item.get("overview", ""),
            "media_type": "movie",
        })

    return {
        "id": data.get("id"),
        "name": data.get("name"),
        "overview": data.get("overview", ""),
        "poster": _poster_url(data.get("poster_path")),
        "parts": formatted_parts,
    }


@st.cache_data(show_spinner=False, ttl=604800)
def fetch_media_modal_data(media_id: int, media_type: str = "movie") -> tuple:
    overview = "No overview available."
    runtime = "N/A"
    imdb_id = None
    youtube_key = None
    creator_director = "N/A"
    cast = []

    info_data = _tmdb_get(f"{media_type}/{media_id}", params={"language": "en-US"})
    if info_data:
        overview = info_data.get("overview") or "No overview available."
        if media_type == "movie":
            runtime = f"{info_data.get('runtime', 0)} mins"
        else:
            seasons_count = info_data.get("number_of_seasons", 1)
            eps_count = info_data.get("number_of_episodes", 0)
            runtime = f"{seasons_count} Season(s) ({eps_count} Eps)"
        imdb_id = info_data.get("imdb_id")

    vid_data = _tmdb_get(f"{media_type}/{media_id}/videos", params={"language": "en-US"})
    if vid_data:
        for vid in vid_data.get("results", []):
            if vid.get("site") == "YouTube" and vid.get("type") in ["Trailer", "Teaser"]:
                youtube_key = vid.get("key")
                break

    credits_data = _tmdb_get(f"{media_type}/{media_id}/credits", params={"language": "en-US"})
    if credits_data:
        if media_type == "movie":
            for person in credits_data.get("crew", []):
                if person.get("job") == "Director":
                    creator_director = person.get("name")
                    break
        else:
            creators = credits_data.get("created_by", [])
            if creators:
                creator_director = ", ".join([c.get("name") for c in creators if c.get("name")])
        cast = credits_data.get("cast", [])[:4]

    return overview, runtime, imdb_id, youtube_key, creator_director, cast


@st.cache_data(show_spinner=False, ttl=86400)
def get_media_watch_providers(media_id: int, media_type: str = "movie") -> list[dict]:
    data = _tmdb_get(f"{media_type}/{media_id}/watch/providers")
    if not data:
        return []
    results = data.get("results", {})
    for country in ["EG", "GB", "FR", "US"]:
        if country in results and "flatrate" in results[country]:
            return results[country]["flatrate"]
    return []


@st.cache_data(show_spinner=False, ttl=604800)
def get_media_details(media_id: int, media_type: str = "movie") -> dict | None:
    data = _tmdb_get(f"{media_type}/{media_id}", params={"language": "en-US"})
    if not data:
        return None
    raw_rating = data.get("vote_average", 0.0)
    date_str = data.get("release_date") or data.get("first_air_date") or "N/A"
    return {
        "movie_id": data.get("id"),
        "title": data.get("title") or data.get("name") or "Untitled",
        "poster": _poster_url(data.get("poster_path")),
        "rating": round(raw_rating, 1) if raw_rating else 0.0,
        "year": date_str[:4] if date_str != "N/A" else "N/A",
        "overview": data.get("overview", ""),
        "media_type": media_type,
    }


@st.cache_data(show_spinner=False, ttl=86400)
def get_recommendations_from_tmdb(media_id: int, genre_filter: str = "All", media_type: str = "movie") -> list[dict]:
    genre_mapping = {
        "Action": 28, "Adventure": 12, "Animation": 16, "Comedy": 35,
        "Crime": 80, "Documentary": 99, "Drama": 18, "Family": 10751,
        "Fantasy": 14, "History": 36, "Horror": 27, "Music": 10402,
        "Mystery": 9648, "Romance": 10749, "Science Fiction": 878,
        "TV Movie": 10770, "Thriller": 53, "War": 10752, "Western": 37,
    }
    data = _tmdb_get(f"{media_type}/{media_id}/recommendations", params={"language": "en-US"})
    if not data:
        return []

    target_genre_id = genre_mapping.get(genre_filter) if genre_filter != "All" else None
    recommendations = []
    for item in data.get("results", []):
        if target_genre_id and target_genre_id not in item.get("genre_ids", []):
            continue
        raw_rating = item.get("vote_average", 0.0)
        date_str = item.get("release_date") or item.get("first_air_date") or "N/A"
        recommendations.append({
            "movie_id": item.get("id"),
            "title": item.get("title") or item.get("name") or "Untitled",
            "poster": _poster_url(item.get("poster_path")),
            "rating": round(raw_rating, 1) if raw_rating else 0.0,
            "year": date_str[:4] if date_str != "N/A" else "N/A",
            "match": int(item.get("popularity", 50)) % 15 + 80,
            "media_type": media_type,
        })
    return recommendations


@st.cache_data(show_spinner=False, ttl=86400)
def get_home_media(section: str, page: int = 1) -> list[dict]:
    endpoints = {
        "Trending Movies": ("trending/movie/week", {}, "movie"),
        "Trending TV Shows": ("trending/tv/week", {}, "tv"),
        "Popular Anime": ("discover/tv", {"with_genres": "16", "with_original_language": "ja", "sort_by": "popularity.desc"}, "tv"),
        "Top Rated Anime": ("discover/tv", {"with_genres": "16", "with_original_language": "ja", "sort_by": "vote_average.desc", "vote_count.gte": 50}, "tv"),
        "Action Anime": ("discover/tv", {"with_genres": "16,10759", "with_original_language": "ja", "sort_by": "popularity.desc"}, "tv"),
        "Fantasy Anime": ("discover/tv", {"with_genres": "16,10765", "with_original_language": "ja", "sort_by": "popularity.desc"}, "tv"),
        "Top Rated Movies": ("movie/top_rated", {}, "movie"),
        "Top Rated TV": ("tv/top_rated", {}, "tv"),
        "Action Movies": ("discover/movie", {"with_genres": "28", "sort_by": "popularity.desc"}, "movie"),
        "Horror Movies": ("discover/movie", {"with_genres": "27", "sort_by": "popularity.desc"}, "movie"),
        "Comedy Movies": ("discover/movie", {"with_genres": "35", "sort_by": "popularity.desc"}, "movie"),
        "Action TV": ("discover/tv", {"with_genres": "10759", "sort_by": "popularity.desc"}, "tv"),
        "Drama TV": ("discover/tv", {"with_genres": "18", "sort_by": "popularity.desc"}, "tv"),
        "Comedy TV": ("discover/tv", {"with_genres": "35", "sort_by": "popularity.desc"}, "tv"),
    }
    endpoint, extra_params, m_type = endpoints.get(
        section, ("discover/movie", {"sort_by": "popularity.desc"}, "movie")
    )
    params = {"language": "en-US", "page": page, **extra_params}
    data = _tmdb_get(endpoint, params=params)
    if data:
        return format_tmdb_media(data.get("results", []), default_media_type=m_type)
    return []
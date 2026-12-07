import json
import os
import requests
import streamlit as st
from config.settings import get_supabase_config, REQUEST_TIMEOUT


def supabase_storage_enabled() -> bool:
    url, key = get_supabase_config()
    return bool(url and key)


def _supabase_headers() -> dict:
    _, key = get_supabase_config()
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }


def _get_watchlist_filename(email: str) -> str:
    safe_email = "".join([c if c.isalnum() else "_" for c in email])
    return f"watchlist_{safe_email}.json"


def normalize_watchlist_item(item: dict) -> dict:
    normalized = dict(item)
    normalized.setdefault("status", "Want to Watch")
    normalized.setdefault("personal_rating", 0)
    normalized.setdefault("note", "")
    normalized.setdefault("media_type", "movie")
    return normalized


def item_unique_key(item: dict) -> tuple[str, int | None]:
    return (item.get("media_type", "movie"), item.get("movie_id"))


def load_user_watchlist(email: str) -> list[dict]:
    if not email or email == "guest_session":
        return []

    if supabase_storage_enabled():
        url, _ = get_supabase_config()
        try:
            response = requests.get(
                f"{url}/rest/v1/movie_watchlists",
                params={"user_email": f"eq.{email}", "select": "items", "limit": "1"},
                headers=_supabase_headers(),
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            rows = response.json()
            if rows:
                items = rows[0].get("items", [])
                return [normalize_watchlist_item(i) for i in items] if isinstance(items, list) else []
            return []
        except Exception as exc:
            st.warning(f"Could not load your cloud Watchlist right now: {exc}")
            return []

    filename = _get_watchlist_filename(email)
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [normalize_watchlist_item(i) for i in data] if isinstance(data, list) else []
        except Exception:
            return []
    return []


def save_user_watchlist(email: str, watchlist: list[dict]) -> bool:
    if not email or email == "guest_session":
        return False

    cleaned = [normalize_watchlist_item(i) for i in watchlist]

    if supabase_storage_enabled():
        url, _ = get_supabase_config()
        try:
            response = requests.post(
                f"{url}/rest/v1/movie_watchlists",
                params={"on_conflict": "user_email"},
                headers={**_supabase_headers(), "Prefer": "resolution=merge-duplicates,return=minimal"},
                json={"user_email": email, "items": cleaned},
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            return True
        except Exception as exc:
            st.warning(f"Could not save your cloud Watchlist right now: {exc}")
            return False

    filename = _get_watchlist_filename(email)
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(cleaned, f, ensure_ascii=False, indent=4)
        return True
    except Exception:
        st.warning("Could not save the Watchlist locally.")
        return False


def is_item_in_watchlist(watchlist: list[dict], movie_id: int, media_type: str = "movie") -> bool:
    target = (media_type, movie_id)
    return any(item_unique_key(m) == target for m in watchlist)


def add_item_to_watchlist(watchlist: list[dict], item: dict) -> list[dict]:
    normalized = normalize_watchlist_item(item)
    if not is_item_in_watchlist(watchlist, normalized.get("movie_id"), normalized.get("media_type", "movie")):
        watchlist.append(normalized)
    return watchlist


def remove_item_from_watchlist(watchlist: list[dict], movie_id: int, media_type: str = "movie") -> list[dict]:
    target = (media_type, movie_id)
    return [m for m in watchlist if item_unique_key(m) != target]
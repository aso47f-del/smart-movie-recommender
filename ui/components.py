import streamlit as st
from config.settings import NO_POSTER_PATH
from services.storage_service import (
    add_item_to_watchlist,
    is_item_in_watchlist,
    load_user_watchlist,
    normalize_watchlist_item,
    remove_item_from_watchlist,
    save_user_watchlist,
)
from services.tmdb_service import (
    TMDB_IMAGE_W185,
    TMDB_IMAGE_W92,
    fetch_media_modal_data,
    get_home_media,
    get_media_watch_providers,
)


def _ensure_session_watchlist(is_logged_in: bool, watchlist_owner: str) -> list[dict]:
    if "watchlist" not in st.session_state:
        loaded = load_user_watchlist(watchlist_owner) if is_logged_in else []
        st.session_state.watchlist = [normalize_watchlist_item(m) for m in loaded]
    return st.session_state.watchlist


def render_home_carousel(section: str, title: str, page_key: str) -> None:
    raw_media = get_home_media(section, st.session_state.get(page_key, 1))
    seen_ids: set[tuple[str, object]] = set()
    media_items: list[dict] = []

    for item in raw_media:
        m_id = item.get("movie_id")
        m_type = item.get("media_type", "movie")
        unique_key = (m_type, m_id)
        if m_id and unique_key not in seen_ids:
            seen_ids.add(unique_key)
            media_items.append(item)

    st.markdown(f'<div class="media-section-title">{title}</div>', unsafe_allow_html=True)
    if not media_items:
        st.info("This row could not load right now. Check connection and try again.")
        return

    offset_key = f"{page_key}_offset"
    offset = st.session_state.get(offset_key, 0)
    visible_count = 5
    max_offset = max(0, len(media_items) - visible_count)
    offset = min(offset, max_offset)

    left, center, right = st.columns([0.45, 10, 0.45], vertical_alignment="center")
    with left:
        if st.button("‹", key=f"{page_key}_left", help="Previous", disabled=offset <= 0):
            st.session_state[offset_key] = max(0, offset - 4)
            st.rerun()

    with center:
        shown = media_items[offset : offset + visible_count]
        cols = st.columns(len(shown))
        for i, item in enumerate(shown):
            with cols[i]:
                st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                st.markdown(
                    f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span> · {item["year"]}</div>',
                    unsafe_allow_html=True,
                )
                if st.button(
                    item["title"],
                    key=f"home_{page_key}_{item.get('media_type', 'movie')}_{item['movie_id']}_{offset}_{i}",
                    use_container_width=True,
                ):
                    show_media_modal(item, prefix=f"home_{page_key}_{offset}_{i}")

    with right:
        if st.button("›", key=f"{page_key}_right", help="Next", disabled=offset >= max_offset):
            st.session_state[offset_key] = min(max_offset, offset + 4)
            st.rerun()


@st.dialog("🎬 Details, Cast & Trailer", width="large")
def show_media_modal(item: dict, prefix: str = "modal") -> None:
    is_logged_in = bool(st.session_state.get("_auth_logged_in", False))
    watchlist_owner = str(st.session_state.get("_auth_watchlist_owner", "guest_session"))

    m_type = item.get("media_type", "movie")
    m_id = item.get("movie_id")
    overview, runtime, imdb_id, youtube_key, creator_director, cast = fetch_media_modal_data(m_id, media_type=m_type)
    providers = get_media_watch_providers(m_id, media_type=m_type)

    col1, col2 = st.columns([1, 2])
    with col1:
        st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
        st.markdown(f"**Release Year:** {item.get('year', 'N/A')}")
        st.markdown(f"**Runtime / Format:** {runtime}")
        st.markdown(f"**Rating:** ⭐ {item.get('rating', 0.0)}/10")
        st.markdown(f"**Type:** {m_type.upper()}")
        if imdb_id:
            st.markdown(f"[🔗 Open in IMDb](https://www.imdb.com/title/{imdb_id})")

        watchlist = _ensure_session_watchlist(is_logged_in, watchlist_owner)
        in_watchlist = is_item_in_watchlist(watchlist, m_id, m_type)

        if not in_watchlist:
            if st.button("❤️ Add to Watchlist", key=f"{prefix}_add_{m_type}_{m_id}"):
                watch_item = dict(item)
                watch_item["media_type"] = m_type
                st.session_state.watchlist = add_item_to_watchlist(watchlist, watch_item)
                if is_logged_in:
                    save_user_watchlist(watchlist_owner, st.session_state.watchlist)
                    st.toast("Added to your saved Watchlist! ❤️", icon="✅")
                else:
                    st.toast("Added for this session. Sign in to keep it.", icon="ℹ️")
                st.rerun()
        else:
            if st.button("❌ Remove from Watchlist", key=f"{prefix}_rem_{m_type}_{m_id}"):
                st.session_state.watchlist = remove_item_from_watchlist(watchlist, m_id, m_type)
                if is_logged_in:
                    save_user_watchlist(watchlist_owner, st.session_state.watchlist)
                st.toast("Removed from watchlist.", icon="🗑️")
                st.rerun()

    with col2:
        st.subheader(f"{item.get('title', 'Untitled')} ({item.get('year', 'N/A')})")
        creator_label = "Director" if m_type == "movie" else "Creator"
        st.markdown(f"🎬 **{creator_label}:** {creator_director}")
        st.markdown("**Overview / Storyline:**")
        st.write(overview)

        if cast:
            st.markdown("**👥 Top Cast (Click actor name to view filmography):**")
            cast_cols = st.columns(len(cast))
            for i, actor in enumerate(cast):
                with cast_cols[i]:
                    profile_path = actor.get("profile_path")
                    img_url = f"{TMDB_IMAGE_W185}{profile_path}" if profile_path else NO_POSTER_PATH
                    st.image(img_url, use_container_width=True)
                    actor_name = actor.get("name", "Unknown")
                    if st.button(f"👤 {actor_name}", key=f"{prefix}_actor_{actor.get('id')}_{i}"):
                        st.session_state.main_nav_tab = "🎭 Actors & Directors"
                        st.session_state.person_search_input = actor_name
                        st.rerun()

        st.markdown("**📺 Where to Watch (Streaming):**")
        if providers:
            prov_cols = st.columns(min(len(providers), 4))
            for i, prov in enumerate(providers[:4]):
                with prov_cols[i]:
                    logo_path = prov.get("logo_path")
                    if logo_path:
                        st.image(f"{TMDB_IMAGE_W92}{logo_path}", width=45)
                    st.caption(prov.get("provider_name"))
        else:
            st.info("No online streaming providers available currently.")

        if youtube_key:
            st.markdown("**Official Trailer:**")
            st.video(f"https://www.youtube.com/watch?v={youtube_key}")
        else:
            st.info("No trailer video available.")
import streamlit as st
from config.settings import NO_POSTER_PATH
from services.storage_service import item_unique_key
from services.tmdb_service import get_media_details, get_recommendations_from_tmdb, search_media_tmdb
from ui.components import show_media_modal


def render_recommendations_page(num_recommendations: int, sort_option: str, selected_genre: str) -> None:
    st.title("🎯 Recommendations & Discover")
    st.caption("Get similar films and TV shows from a title you love, or use your watchlist.")
    rec_mode = st.radio(
        "Recommendation source",
        ["From a Movie or TV Show", "Based on my Watchlist"],
        horizontal=True,
        key="recommendation_source_mode",
    )

    search_query = ""
    media_sel_type = "movie"
    if rec_mode == "From a Movie or TV Show":
        m_type_col, q_col = st.columns([1, 3])
        with m_type_col:
            media_sel_type = st.selectbox("Type", ["movie", "tv"], key="rec_media_type_sel")
        with q_col:
            search_query = st.text_input("Search title for recommendations:", "Inception", key="global_search_input")

    selected_media_id = None
    if rec_mode == "From a Movie or TV Show" and search_query:
        search_results = search_media_tmdb(
            search_query,
            media_type="Movies" if media_sel_type == "movie" else "TV Shows",
        )
        if search_results:
            media_options = []
            media_dict_map = {}
            for m in search_results:
                t = m.get("title") or m.get("name") or "Unknown"
                d = m.get("release_date") or m.get("first_air_date") or "N/A"
                year = d[:4] if d != "N/A" else "N/A"
                display_name = f"{t} ({year})" if year and year != "N/A" else t
                media_options.append(display_name)
                media_dict_map[display_name] = m.get("id")

            chosen_option = st.selectbox("Select from search results:", media_options, key="search_results_selectbox")
            selected_media_id = media_dict_map.get(chosen_option)
            st.session_state.selected_movie_id = selected_media_id

    if "recommendations" not in st.session_state:
        st.session_state.recommendations = []

    rec_button_label = "Get Recommendations 🚀" if rec_mode == "From a Movie or TV Show" else "Recommend from My Watchlist ❤️"
    if st.button(rec_button_label, type="primary", key="get_recs_btn"):
        with st.spinner("Finding recommendations..."):
            if rec_mode == "From a Movie or TV Show" and selected_media_id:
                st.session_state.selected_movie_info = get_media_details(selected_media_id, media_sel_type)
                st.session_state.recommendations = get_recommendations_from_tmdb(
                    selected_media_id, selected_genre, media_sel_type
                )
            elif rec_mode == "Based on my Watchlist":
                seeds = st.session_state.get("watchlist", [])
                if not seeds:
                    st.info("Your Watchlist is empty.")
                    st.session_state.recommendations = []
                else:
                    combined = []
                    seen_recs: set[tuple[str, object]] = set()
                    seed_keys = {item_unique_key(x) for x in seeds}
                    for seed in seeds[:4]:
                        seed_type = seed.get("media_type", "movie")
                        for rec in get_recommendations_from_tmdb(seed.get("movie_id"), selected_genre, seed_type):
                            rec_key = item_unique_key(rec)
                            if rec_key not in seen_recs and rec_key not in seed_keys:
                                combined.append(rec)
                                seen_recs.add(rec_key)
                    st.session_state.selected_movie_info = None
                    st.session_state.recommendations = combined
            else:
                st.warning("Search and select a title first.")

    if st.session_state.get("selected_movie_info"):
        sel_media = st.session_state.selected_movie_info
        st.markdown("---")
        st.subheader("🎯 Selected Title")
        col_img, col_info = st.columns([1, 4])
        with col_img:
            st.image(sel_media.get("poster") or NO_POSTER_PATH, width=180)
        with col_info:
            st.markdown(f"### {sel_media['title']} ({sel_media['year']})")
            st.markdown(f"⭐ **Rating:** {sel_media['rating']}/10")
            st.write(sel_media["overview"])
            if st.button("🎬 View Details", key="btn_selected_details"):
                show_media_modal(sel_media, prefix="selected")
        st.markdown("---")
        st.subheader("🍿 Recommended Media")

    if st.session_state.recommendations:
        results = st.session_state.recommendations.copy()
        if sort_option == "Popularity / Match":
            results = sorted(results, key=lambda x: x["match"], reverse=True)
        elif sort_option == "Highest Rating":
            results = sorted(results, key=lambda x: x["rating"], reverse=True)
        elif sort_option == "Release Year (Newest)":
            results = sorted(results, key=lambda x: x["year"], reverse=True)

        results = results[:num_recommendations]
        for row_start in range(0, len(results), 5):
            row_items = results[row_start : row_start + 5]
            cols = st.columns(5)
            for idx, item in enumerate(row_items):
                with cols[idx]:
                    st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                    st.markdown(
                        f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span> | <span class="media-match">🎯 {item["match"]}%</span></div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(f"{item['title']} ({item['year']})", key=f"btn_recs_{item['movie_id']}_{row_start + idx}"):
                        show_media_modal(item, prefix=f"recs_{row_start + idx}")
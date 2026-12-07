import streamlit as st
from config.settings import MOOD_OPTIONS, NO_POSTER_PATH
from services.tmdb_service import discover_media_by_mood
from ui.components import show_media_modal


def render_mood_finder_page(num_recommendations: int, sort_option: str) -> None:
    st.title("🎲 Mood Finder (Movies, TV & Anime)")
    st.caption("Choose what kind of experience you want tonight.")
    mood_media_type = st.selectbox("Category:", ["Movies", "TV Shows", "Anime"], key="mood_category_sel")
    selected_mood = st.selectbox("Select Mood:", list(MOOD_OPTIONS.keys()), key="mood_selector")

    if "mood_page" not in st.session_state:
        st.session_state.mood_page = 1

    if st.button("Find Media by Mood 🎯", type="primary", key="mood_btn"):
        st.session_state.mood_page = 1

    mood_data = MOOD_OPTIONS[selected_mood]
    m_type_map = {"Movies": "movie", "TV Shows": "tv", "Anime": "anime"}

    with st.spinner("Finding media matching your mood..."):
        mood_media, total_mood_pages = discover_media_by_mood(
            mood_data["genres"],
            mood_data["sort"],
            media_type=m_type_map[mood_media_type],
            page=st.session_state.mood_page,
        )

    if not mood_media:
        st.info("No results loaded for this mood right now. Try selecting another mood or category.")
        return

    if sort_option == "Highest Rating":
        mood_media = sorted(mood_media, key=lambda x: x.get("rating", 0), reverse=True)
    elif sort_option == "Release Year (Newest)":
        mood_media = sorted(mood_media, key=lambda x: x.get("year", "0000"), reverse=True)
    else:
        mood_media = sorted(mood_media, key=lambda x: x.get("match", 0), reverse=True)

    mood_media = mood_media[:num_recommendations]
    col_m1, col_m2 = st.columns([2, 3])
    with col_m1:
        st.markdown("### 🌟 Mood Recommendations")
    with col_m2:
        if total_mood_pages > 1:
            st.session_state.mood_page = st.selectbox(
                "Select Page:",
                range(1, total_mood_pages + 1),
                index=min(st.session_state.mood_page - 1, total_mood_pages - 1),
                key="mood_page_selector",
            )

    for row_start in range(0, len(mood_media), 5):
        row_items = mood_media[row_start : row_start + 5]
        cols = st.columns(5)
        for idx, item in enumerate(row_items):
            with cols[idx]:
                st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                st.markdown(
                    f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span></div>',
                    unsafe_allow_html=True,
                )
                if st.button(f"{item['title']} ({item['year']})", key=f"btn_mood_{item['movie_id']}_{row_start + idx}"):
                    show_media_modal(item, prefix=f"mood_{row_start + idx}")
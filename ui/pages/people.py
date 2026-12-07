import streamlit as st
from config.settings import NO_POSTER_PATH
from services.tmdb_service import (
    TMDB_IMAGE_W342,
    get_person_details,
    get_person_filmography,
    search_person_tmdb,
)
from ui.components import show_media_modal


def render_people_page() -> None:
    st.title("🎭 Actors, Directors & Creators")
    st.caption("Search performers and creators, and filter out talk shows or interviews.")
    person_query = st.text_input("Search for actor, director or creator:", key="person_search_input")

    if st.session_state.get("last_person_query") != person_query:
        st.session_state.last_person_query = person_query
        st.session_state.person_movies = []
        st.session_state.loaded_person_id = None
        st.session_state.person_page = 1

    selected_person_id = None
    selected_person = None
    if person_query:
        person_results = search_person_tmdb(person_query)
        if person_results:
            person_options = {
                f"{p.get('name')} ({p.get('known_for_department', 'Artist')} - Pop: {round(p.get('popularity', 0), 1)})": p
                for p in person_results
            }
            chosen_person = st.selectbox("Select Person:", list(person_options.keys()), key="person_selectbox")
            selected_person = person_options.get(chosen_person)
            selected_person_id = selected_person.get("id") if selected_person else None

    if selected_person:
        person_details = get_person_details(selected_person.get("id")) if selected_person.get("id") else {}
        profile_path = person_details.get("profile_path") or selected_person.get("profile_path")
        profile_url = f"{TMDB_IMAGE_W342}{profile_path}" if profile_path else NO_POSTER_PATH
        profile_col, details_col = st.columns([1, 3], vertical_alignment="top")
        with profile_col:
            st.image(profile_url, use_container_width=True)
        with details_col:
            st.markdown(f"### {person_details.get('name') or selected_person.get('name', 'Unknown')}")
            st.write(
                f"**Department:** {person_details.get('known_for_department') or selected_person.get('known_for_department', 'Not listed')}"
            )
            if person_details.get("birthday"):
                st.markdown(f"**Born:** {person_details['birthday']}")
            biography = (person_details.get("biography") or "").strip()
            if biography:
                st.markdown("**Biography**")
                st.write(biography)

    if selected_person_id:
        should_load_filmography = st.session_state.get("loaded_person_id") != selected_person_id
        if should_load_filmography or st.button("Show Full Filmography 🎥", type="primary", key="person_btn"):
            st.session_state.person_page = 1
            with st.spinner("Loading complete filmography..."):
                st.session_state.person_movies = get_person_filmography(selected_person_id)
                st.session_state.loaded_person_id = selected_person_id

    if (
        selected_person_id
        and st.session_state.get("loaded_person_id") == selected_person_id
        and st.session_state.get("person_movies")
    ):
        st.markdown("---")
        filmography_filter = st.radio(
            "Filter Works:",
            ["All Works", "Movies Only", "TV Series Only"],
            horizontal=True,
            key="filmography_type_filter",
        )

        all_p_movies = st.session_state.person_movies
        if filmography_filter == "Movies Only":
            all_p_movies = [m for m in all_p_movies if m.get("media_type") == "movie"]
        elif filmography_filter == "TV Series Only":
            all_p_movies = [m for m in all_p_movies if m.get("media_type") == "tv"]

        total_items = len(all_p_movies)
        items_per_page = 15
        total_p_pages = max(1, (total_items + items_per_page - 1) // items_per_page)

        col_p1, col_p2 = st.columns([2, 3])
        with col_p1:
            st.markdown(f"### 🎬 Filtered Works ({total_items} Items)")
        with col_p2:
            if total_p_pages > 1:
                st.session_state.person_page = st.selectbox(
                    "Select Page:",
                    range(1, total_p_pages + 1),
                    index=min(st.session_state.person_page - 1, total_p_pages - 1),
                    key="person_page_selector",
                )

        start_idx = (st.session_state.person_page - 1) * items_per_page
        page_movies = all_p_movies[start_idx : start_idx + items_per_page]

        if not page_movies:
            st.info("No items match this filter.")
        else:
            for row_start in range(0, len(page_movies), 5):
                row_items = page_movies[row_start : row_start + 5]
                cols = st.columns(5)
                for idx, item in enumerate(row_items):
                    global_idx = start_idx + row_start + idx
                    with cols[idx]:
                        st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                        st.markdown(
                            f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span> [{item["media_type"].upper()}]</div>',
                            unsafe_allow_html=True,
                        )
                        if st.button(
                            f"{global_idx + 1}. {item['title']} ({item['year']})",
                            key=f"btn_person_{item['media_type']}_{item['movie_id']}_{global_idx}",
                        ):
                            show_media_modal(item, prefix=f"person_{global_idx}")
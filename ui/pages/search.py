import streamlit as st
from config.settings import NO_POSTER_PATH
from services.storage_service import item_unique_key
from services.tmdb_service import format_tmdb_media, search_media_tmdb
from ui.components import show_media_modal


def render_search_page() -> None:
    st.title("🔎 Search Results")
    query = st.session_state.get("active_search_query", "")
    st_type = st.session_state.get("active_search_category", "All")

    if not query:
        st.info("Type a movie, TV show, or anime title in the search bar above and click Search.")
        return

    st.subheader(f'Results for ({st_type}): "{query}"')
    with st.spinner("Searching database..."):
        raw_results = search_media_tmdb(query, media_type=st_type)
        formatted_results = format_tmdb_media(raw_results, default_media_type="movie")
        unique_results = list(
            {item_unique_key(m): m for m in formatted_results if m.get("movie_id")}.values()
        )

    if not unique_results:
        st.warning(f'No results found for "{query}" under category **{st_type}**. Try switching the category to **All**.')
        return

    for row_start in range(0, len(unique_results), 5):
        row_items = unique_results[row_start : row_start + 5]
        cols = st.columns(5)
        for idx, item in enumerate(row_items):
            with cols[idx]:
                st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                st.markdown(
                    f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span> · [{item.get("media_type", "movie").upper()}]</div>',
                    unsafe_allow_html=True,
                )
                if st.button(
                    f"{item['title']} ({item['year']})",
                    key=f"srch_res_{item['media_type']}_{item['movie_id']}_{row_start + idx}",
                    use_container_width=True,
                ):
                    show_media_modal(item, prefix=f"srch_res_{row_start + idx}")
import streamlit as st
from config.settings import NO_POSTER_PATH, POPULAR_COLLECTIONS
from services.tmdb_service import get_collection_details, search_collection_tmdb
from ui.components import show_media_modal


def render_franchises_page() -> None:
    st.title("🎞️ Movie Franchises & Collections")
    st.caption("Browse popular movie collections and cinematic universes.")
    search_mode = st.radio(
        "Choose exploration mode:",
        ["Popular Franchises ⭐", "Search Any Franchise 🔍"],
        horizontal=True,
        key="franchise_mode_radio",
    )

    selected_coll_id = None
    if search_mode == "Popular Franchises ⭐":
        preset_choice = st.selectbox("Select a Popular Franchise:", list(POPULAR_COLLECTIONS.keys()), key="preset_franchise_sel")
        selected_coll_id = POPULAR_COLLECTIONS.get(preset_choice)
    else:
        franchise_query = st.text_input("Search for any Franchise / Collection:", "", key="franchise_search_input")
        if franchise_query:
            coll_results = search_collection_tmdb(franchise_query)
            if coll_results:
                coll_options = {c.get("name"): c.get("id") for c in coll_results if c.get("name") and c.get("id")}
                if coll_options:
                    coll_names = list(coll_options.keys())
                    chosen_coll_name = st.selectbox("Select Collection:", coll_names, key="coll_selectbox")
                    selected_coll_id = coll_options.get(chosen_coll_name)

    if selected_coll_id:
        with st.spinner("Fetching franchise chronologically..."):
            collection = get_collection_details(selected_coll_id)
            if collection:
                st.markdown("---")
                col_c1, col_c2 = st.columns([1, 4])
                with col_c1:
                    st.image(collection.get("poster") or NO_POSTER_PATH, width=180)
                with col_c2:
                    st.markdown(f"## {collection['name']}")
                    st.markdown(f"**Total Movies:** {len(collection['parts'])}")
                    st.write(collection["overview"])

                st.markdown("### 🎬 Movies in Chronological Order:")
                parts = collection["parts"]
                for row_start in range(0, len(parts), 5):
                    row_items = parts[row_start : row_start + 5]
                    cols = st.columns(5)
                    for idx, item in enumerate(row_items):
                        with cols[idx]:
                            st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                            st.markdown(
                                f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span></div>',
                                unsafe_allow_html=True,
                            )
                            if st.button(
                                f"{idx + row_start + 1}. {item['title']} ({item['year']})",
                                key=f"btn_coll_{item['movie_id']}_{row_start + idx}",
                            ):
                                show_media_modal(item, prefix=f"coll_{row_start + idx}")
import streamlit as st
from config.settings import NO_POSTER_PATH
from services.storage_service import item_unique_key, normalize_watchlist_item, save_user_watchlist, supabase_storage_enabled
from ui.components import show_media_modal


def render_watchlist_page(is_logged_in: bool, user_name: str, watchlist_owner: str) -> None:
    st.title(f"❤️ {user_name}'s Watchlist")
    st.caption("Track movies, TV shows, and anime you want to watch or have watched.")

    if not is_logged_in:
        st.info("Guest Watchlist lasts for this browser session.")
    elif not supabase_storage_enabled():
        st.info("Cloud database is not configured. Using local JSON storage.")

    if not st.session_state.watchlist:
        st.info("Your Watchlist is empty. Add items using 'Add to Watchlist'.")
        return

    statuses = ["All", "Want to Watch", "Watching", "Watched"]
    status_filter = st.selectbox("Filter by status", statuses, key="watchlist_status_filter")
    watchlist_items = [normalize_watchlist_item(m) for m in st.session_state.watchlist]
    if status_filter != "All":
        watchlist_items = [m for m in watchlist_items if m.get("status") == status_filter]

    st.markdown(f"**{len(watchlist_items)}** items in view · **{len(st.session_state.watchlist)}** total saved")

    for row_start in range(0, len(watchlist_items), 5):
        row_items = watchlist_items[row_start : row_start + 5]
        cols = st.columns(5, gap="medium")
        for idx, item in enumerate(row_items):
            with cols[idx]:
                with st.container(border=True):
                    st.image(item.get("poster") or NO_POSTER_PATH, use_container_width=True)
                    st.markdown(
                        f'<div class="media-info"><span class="media-rating">⭐ {item["rating"]}/10</span> · [{item.get("media_type", "movie").upper()}]</div>',
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        f"{item['title']}",
                        key=f"btn_watch_{item.get('media_type', 'movie')}_{item['movie_id']}_{row_start + idx}",
                        use_container_width=True,
                    ):
                        show_media_modal(item, prefix=f"watch_{row_start + idx}")
                    st.caption(f"📌 {item.get('status', 'Want to Watch')}")

                    with st.expander("✏️ Edit tracker"):
                        status_options = ["Want to Watch", "Watching", "Watched"]
                        current_status = item.get("status", "Want to Watch")
                        current_rating = int(item.get("personal_rating", 0) or 0)
                        current_note = item.get("note", "")

                        new_status = st.selectbox(
                            "Status",
                            status_options,
                            index=status_options.index(current_status) if current_status in status_options else 0,
                            key=f"wl_status_{item.get('media_type', 'movie')}_{item['movie_id']}_{row_start + idx}",
                        )
                        new_rating = st.slider(
                            "Rating",
                            0,
                            10,
                            current_rating,
                            key=f"wl_rating_{item.get('media_type', 'movie')}_{item['movie_id']}_{row_start + idx}",
                        )
                        new_note = st.text_input(
                            "Note",
                            value=current_note,
                            key=f"wl_note_{item.get('media_type', 'movie')}_{item['movie_id']}_{row_start + idx}",
                        )

                        if new_status != current_status or new_rating != current_rating or new_note != current_note:
                            target_key = item_unique_key(item)
                            for saved in st.session_state.watchlist:
                                if item_unique_key(saved) == target_key:
                                    saved["status"] = new_status
                                    saved["personal_rating"] = new_rating
                                    saved["note"] = new_note
                                    break
                            if is_logged_in:
                                save_user_watchlist(watchlist_owner, st.session_state.watchlist)

    st.markdown("---")
    if st.button("🗑️ Clear Entire Watchlist", type="secondary", key="clear_watchlist_all"):
        st.session_state.watchlist = []
        if is_logged_in:
            save_user_watchlist(watchlist_owner, st.session_state.watchlist)
        st.toast("Watchlist cleared.", icon="🧹")
        st.rerun()
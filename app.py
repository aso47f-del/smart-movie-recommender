import random
import streamlit as st
from config.settings import ALL_GENRES, get_tmdb_api_key
from services.storage_service import load_user_watchlist, normalize_watchlist_item
from services.tmdb_service import get_home_media, get_media_details, get_recommendations_from_tmdb
from ui.pages.franchises import render_franchises_page
from ui.pages.home import render_home_page
from ui.pages.mood_finder import render_mood_finder_page
from ui.pages.people import render_people_page
from ui.pages.recommendations import render_recommendations_page
from ui.pages.search import render_search_page
from ui.pages.watchlist import render_watchlist_page
from ui.styles import apply_custom_styles, configure_page

# 1. Page & Style Setup
configure_page()
apply_custom_styles()
get_tmdb_api_key()

# 2. Optional Google Authentication
try:
    is_logged_in = bool(st.user.is_logged_in)
except Exception:
    is_logged_in = False

if is_logged_in:
    user_email = st.user.get("email", "user@gmail.com")
    user_name = st.user.get("name", "Media Fan")
    watchlist_owner = user_email
else:
    user_email = ""
    user_name = "Guest"
    watchlist_owner = "guest_session"

st.session_state["_auth_logged_in"] = is_logged_in
st.session_state["_auth_watchlist_owner"] = watchlist_owner

# 3. Navigation & Search Bar
if "main_nav_tab" not in st.session_state:
    st.session_state.main_nav_tab = "🏠 Home"

menu_options = {
    "Home": "🏠 Home",
    "Search Results": "🔎 Media Search",
    "Recommendations": "🍿 Discover & Recommendations",
    "Mood Finder": "🎲 Mood Finder",
    "Movie Franchises": "🎞️ Movie Franchises",
    "Actors & Directors": "🎭 Actors & Directors",
    "My Watchlist": "❤️ My Watchlist",
}

reverse_menu_options = {v: k for k, v in menu_options.items()}
menu_keys = list(menu_options.keys())
current_label = reverse_menu_options.get(st.session_state.main_nav_tab, "Home")
current_index = menu_keys.index(current_label) if current_label in menu_keys else 0

nav_brand, nav_home, nav_watch, nav_menu, nav_account = st.columns(
    [1.35, 0.95, 1.05, 1.35, 1.25], vertical_alignment="center"
)
with nav_brand:
    b_img, b_txt = st.columns([0.48, 1], vertical_alignment="center")
    with b_img:
        st.markdown('<div class="brand-logo">', unsafe_allow_html=True)
        st.image("assets/vuesaga-logo.png", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with b_txt:
        st.markdown('<div class="brand-title">VueSaga</div>', unsafe_allow_html=True)
with nav_home:
    if st.button("🏠 Home", use_container_width=True, key="nav_btn_home"):
        st.session_state.main_nav_tab = "🏠 Home"
        st.rerun()
with nav_watch:
    if st.button("♡ Watchlist", use_container_width=True, key="nav_btn_watch"):
        st.session_state.main_nav_tab = "❤️ My Watchlist"
        st.rerun()
with nav_menu:
    selected_menu_label = st.selectbox(
        "☰ Menu",
        menu_keys,
        index=current_index,
        label_visibility="collapsed",
    )
    if menu_options[selected_menu_label] != st.session_state.main_nav_tab:
        st.session_state.main_nav_tab = menu_options[selected_menu_label]
        st.rerun()
with nav_account:
    if is_logged_in:
        st.caption(f"👤 {user_name}")
        if st.button("Sign out", key="nav_btn_signout", use_container_width=True):
            st.logout()
    else:
        if st.button("Sign in", key="nav_btn_signin", use_container_width=True):
            try:
                st.login("google")
            except Exception:
                st.error("Google sign-in is not configured yet.")

with st.container(border=True):
    st.markdown("##### 🔎 Universal Search & Discovery")
    with st.form("universal_search_form", clear_on_submit=False):
        s_col1, s_col2, s_col3 = st.columns([1.5, 3.5, 1])
        with s_col1:
            search_cat = st.selectbox(
                "Category",
                ["All", "Movies", "TV Shows", "Anime", "People", "Franchises"],
                label_visibility="collapsed",
            )
        with s_col2:
            search_txt = st.text_input("Query", placeholder="Type title, actor, franchise...", label_visibility="collapsed")
        with s_col3:
            submitted = st.form_submit_button("Search 🚀", use_container_width=True)

    if submitted:
        q_clean = search_txt.strip()
        if q_clean:
            st.session_state.active_search_query = q_clean
            st.session_state.active_search_category = search_cat
            if search_cat == "People":
                st.session_state.person_search_input = q_clean
                st.session_state.main_nav_tab = "🎭 Actors & Directors"
            elif search_cat == "Franchises":
                st.session_state.franchise_search_input = q_clean
                st.session_state.franchise_mode_radio = "Search Any Franchise 🔍"
                st.session_state.main_nav_tab = "🎞️ Movie Franchises"
            else:
                st.session_state.main_nav_tab = "🔎 Media Search"
            st.rerun()
        else:
            st.warning("Please enter a search term first.")

st.markdown("---")

# 4. Sidebar Controls
num_recommendations = 6
sort_option = "Popularity / Match"
selected_genre = "All"

if st.session_state.main_nav_tab == "🍿 Discover & Recommendations":
    st.sidebar.header("⚙️ Recommendation Controls")
    num_recommendations = st.sidebar.slider("Number of Items:", min_value=3, max_value=20, value=6, key="num_movies_slider")
    sort_option = st.sidebar.selectbox(
        "Sort Recommendations By:",
        ["Popularity / Match", "Highest Rating", "Release Year (Newest)"],
        key="sort_option_select",
    )
    selected_genre = st.sidebar.selectbox("Filter by Genre:", ALL_GENRES, key="genre_filter_select")
    if st.sidebar.button("Surprise Me! 🎲", use_container_width=True, key="surprise_btn"):
        trending = get_home_media("Trending Movies")
        if trending:
            rand_item = random.choice(trending)
            st.session_state.selected_movie_id = rand_item.get("movie_id")
            with st.spinner(f'Surprise! Selecting "{rand_item.get("title")}"...'):
                st.session_state.selected_movie_info = get_media_details(rand_item.get("movie_id"), "movie")
                st.session_state.recommendations = get_recommendations_from_tmdb(
                    rand_item.get("movie_id"), selected_genre, "movie"
                )
            st.session_state.main_nav_tab = "🍿 Discover & Recommendations"
            st.rerun()
elif st.session_state.main_nav_tab == "🎲 Mood Finder":
    st.sidebar.header("🎲 Mood Results")
    num_recommendations = st.sidebar.slider("Number of Items:", min_value=3, max_value=20, value=6, key="mood_num_movies_slider")
    sort_option = st.sidebar.selectbox(
        "Sort Mood Results By:",
        ["Popularity / Match", "Highest Rating", "Release Year (Newest)"],
        key="mood_sort_option_select",
    )

main_tab_choice = st.session_state.main_nav_tab

# 5. Watchlist Session Sync
if st.session_state.get("watchlist_owner") != watchlist_owner:
    loaded = load_user_watchlist(watchlist_owner) if is_logged_in else []
    st.session_state.watchlist = [normalize_watchlist_item(m) for m in loaded]
    st.session_state.watchlist_owner = watchlist_owner
elif "watchlist" not in st.session_state:
    loaded = load_user_watchlist(watchlist_owner) if is_logged_in else []
    st.session_state.watchlist = [normalize_watchlist_item(m) for m in loaded]
    st.session_state.watchlist_owner = watchlist_owner

# 6. Page Router
if main_tab_choice == "🏠 Home":
    render_home_page()
elif main_tab_choice == "🔎 Media Search":
    render_search_page()
elif main_tab_choice == "🍿 Discover & Recommendations":
    render_recommendations_page(num_recommendations, sort_option, selected_genre)
elif main_tab_choice == "🎲 Mood Finder":
    render_mood_finder_page(num_recommendations, sort_option)
elif main_tab_choice == "🎭 Actors & Directors":
    render_people_page()
elif main_tab_choice == "🎞️ Movie Franchises":
    render_franchises_page()
elif main_tab_choice == "❤️ My Watchlist":
    render_watchlist_page(is_logged_in, user_name, watchlist_owner)

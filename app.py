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


def render_login_page() -> None:
    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        # 1. اللوجو كبير في النص مع إطار وظل خفيف
        logo_left, logo_mid, logo_right = st.columns([1, 1.2, 1])
        with logo_mid:
            st.markdown('<div class="login-logo-wrap">', unsafe_allow_html=True)
            st.image("assets/vuesaga-logo.png", use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # 2. جملة ترحيبية خفيفة في النص تحت اللوجو
        st.markdown(
            """
            <p class="login-subtitle">
                Sign in to save your watchlist and sync your discovery preferences.
            </p>
            """,
            unsafe_allow_html=True,
        )

        # 3. كارت تسجيل الدخول
        with st.container(border=True):
            st.markdown("### Sign in")
            with st.form("email_login_form", clear_on_submit=False):
                email_input = st.text_input("Email", placeholder="name@example.com")
                password_input = st.text_input("Password", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Sign in", use_container_width=True)

                if submitted:
                    email_clean = email_input.strip().lower()
                    if not email_clean or "@" not in email_clean:
                        st.error("Please enter a valid email address.")
                    elif not password_input:
                        st.error("Please enter your password.")
                    else:
                        # TODO: Replace with real password verification / database check
                        st.session_state["local_auth_user"] = {
                            "email": email_clean,
                            "name": email_clean.split("@")[0],
                        }
                        st.session_state.pop("guest_mode", None)
                        st.session_state["show_login_page"] = False
                        st.rerun()

            st.markdown(
                "<div style='text-align:center; color:#9a9aa8; margin:0.6rem 0;'>or</div>",
                unsafe_allow_html=True,
            )

            if st.button("Continue with Google", key="login_page_google_btn", use_container_width=True):
                try:
                    st.login("google")
                except Exception:
                    st.error("Google sign-in is not configured yet.")

            if st.button("Continue as Guest", key="login_page_guest_btn", use_container_width=True):
                st.session_state["guest_mode"] = True
                st.session_state["show_login_page"] = False
                st.rerun()

            if st.button("← Back to VueSaga", key="login_page_back_btn", use_container_width=True):
                st.session_state["show_login_page"] = False
                st.session_state["guest_mode"] = True
                st.rerun()


# 2. Authentication State (Google OAuth + Local Session + Optional Gate)
try:
    google_logged_in = bool(st.user.is_logged_in)
except Exception:
    google_logged_in = False

local_user = st.session_state.get("local_auth_user")
guest_mode = bool(st.session_state.get("guest_mode", False))

# Set to True if you want to force the login page before entering the app
REQUIRE_LOGIN_GATE = False
show_login_page = bool(st.session_state.get("show_login_page", False))

if google_logged_in:
    is_logged_in = True
    auth_provider = "google"
    user_email = st.user.get("email", "user@gmail.com")
    user_name = st.user.get("name", "Media Fan")
    watchlist_owner = user_email
elif local_user:
    is_logged_in = True
    auth_provider = "local"
    user_email = local_user.get("email", "user@local")
    user_name = local_user.get("name", "Media Fan")
    watchlist_owner = user_email
else:
    is_logged_in = False
    auth_provider = "guest"
    user_email = ""
    user_name = "Guest"
    watchlist_owner = "guest_session"

st.session_state["_auth_logged_in"] = is_logged_in
st.session_state["_auth_watchlist_owner"] = watchlist_owner

if is_logged_in and show_login_page:
    st.session_state["show_login_page"] = False
    show_login_page = False

if (REQUIRE_LOGIN_GATE and not is_logged_in and not guest_mode) or (show_login_page and not is_logged_in):
    render_login_page()
    st.stop()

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
    [1.85, 0.9, 1.0, 1.25, 1.2], vertical_alignment="center"
)
with nav_brand:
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
            st.session_state.pop("local_auth_user", None)
            st.session_state.pop("guest_mode", None)
            if auth_provider == "google":
                st.logout()
            else:
                st.rerun()
    else:
        if st.button("Sign in", key="nav_btn_signin", use_container_width=True):
            st.session_state["show_login_page"] = True
            st.rerun()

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

import streamlit as st
from ui.components import render_home_carousel


def render_home_page() -> None:
    st.title("🎬 Discover Movies, TV Shows & Anime")
    st.caption("Trending picks, top-rated movies, TV series, and anime — all in one unified hub.")

    home_filter = st.radio(
        "Filter Home Categories:",
        ["All", "Movies", "TV Series", "Anime"],
        horizontal=True,
        key="home_category_filter",
    )
    st.markdown("")

    if home_filter == "All":
        render_home_carousel("Trending Movies", "🔥 Trending Movies This Week", "home_trend_mov")
        render_home_carousel("Trending TV Shows", "📺 Trending TV Shows This Week", "home_trend_tv")
        render_home_carousel("Popular Anime", "🌸 Popular Anime Masterpieces", "home_anime")
        render_home_carousel("Action Movies", "💥 Action Movies", "home_act_mov")
        render_home_carousel("Horror Movies", "👻 Horror Movies", "home_hor_mov")
        render_home_carousel("Comedy Movies", "😂 Comedy Movies", "home_com_mov")
    elif home_filter == "Movies":
        render_home_carousel("Trending Movies", "🔥 Trending Movies This Week", "home_trend_mov")
        render_home_carousel("Top Rated Movies", "⭐ Top Rated Movies", "home_top_mov")
        render_home_carousel("Action Movies", "💥 Action Movies", "home_act_mov")
        render_home_carousel("Horror Movies", "👻 Horror Movies", "home_hor_mov")
        render_home_carousel("Comedy Movies", "😂 Comedy Movies", "home_com_mov")
    elif home_filter == "TV Series":
        render_home_carousel("Trending TV Shows", "📺 Trending TV Shows This Week", "home_trend_tv")
        render_home_carousel("Top Rated TV", "🌟 Top Rated TV Shows", "home_top_tv")
        render_home_carousel("Action TV", "⚔️ Action & Adventure TV", "home_act_tv")
        render_home_carousel("Drama TV", "🎭 Drama Series", "home_drm_tv")
        render_home_carousel("Comedy TV", "😄 Comedy Series", "home_com_tv")
    elif home_filter == "Anime":
        render_home_carousel("Popular Anime", "🌸 Popular Anime Masterpieces", "home_anime")
        render_home_carousel("Top Rated Anime", "⭐ Top Rated Anime", "home_top_anime")
        render_home_carousel("Action Anime", "⚔️ Action & Shonen Anime", "home_act_anime")
        render_home_carousel("Fantasy Anime", "✨ Fantasy & Sci-Fi Anime", "home_fan_anime")
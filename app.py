import streamlit as st
from data_loader import load_data
from overview import render as render_overview
from explore_books import render as render_explore
from ratings_analysis import render as render_ratings
from genres_authors import render as render_genres
from recommendations import render as render_recommendations

st.set_page_config(page_title="Goodreads Analytics", page_icon="📚", layout="wide")
st.sidebar.title("📚 Goodreads Analytics")
st.sidebar.caption("Book discovery and data analysis")

try:
    books, ratings, tags, book_tags, to_read = load_data()
except Exception as exc:
    st.error("Could not load the Goodreads dataset.")
    st.exception(exc)
    st.info("Check that all five CSV files are inside the project's data folder.")
    st.stop()

page = st.sidebar.radio("Navigation", ["Overview", "Explore Books", "Ratings Analysis", "Genres & Authors", "Recommendations"])
st.title("📚 Goodreads Analytics")
st.caption("Discover, analyze and explore books using the Goodreads dataset")

if page == "Overview":
    render_overview(books, ratings)
elif page == "Explore Books":
    render_explore(books)
elif page == "Ratings Analysis":
    render_ratings(ratings)
elif page == "Genres & Authors":
    render_genres(books, tags, book_tags)
else:
    render_recommendations(books, ratings, tags, book_tags, to_read)

st.divider()
st.caption("Goodreads Analytics | Python | Streamlit | Pandas | Plotly")

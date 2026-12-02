import plotly.express as px
import streamlit as st


def render(ratings):
    st.header("⭐ Ratings Analysis")
    counts = ratings["rating"].value_counts().sort_index().rename_axis("Rating").reset_index(name="Number of ratings")
    c1, c2, c3 = st.columns(3)
    c1.metric("Average rating", f"{ratings['rating'].mean():.2f} / 5")
    c2.metric("Unique users", f"{ratings['user_id'].nunique():,}")
    c3.metric("Rated books", f"{ratings['book_id'].nunique():,}")
    st.subheader("Distribution of ratings")
    st.plotly_chart(px.bar(counts, x="Rating", y="Number of ratings", text="Number of ratings"), use_container_width=True)
    st.subheader("Most active users")
    active = ratings.groupby("user_id").agg(rating_count=("rating", "size"), average_rating=("rating", "mean")).nlargest(10, "rating_count").reset_index()
    st.dataframe(active, use_container_width=True, hide_index=True)
    st.subheader("Rating statistics")
    st.dataframe(ratings["rating"].describe().to_frame("Value"), use_container_width=True)

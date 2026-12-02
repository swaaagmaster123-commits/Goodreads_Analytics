import pandas as pd
import plotly.express as px
import streamlit as st


def render(books, ratings):
    st.header("General Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Books", f"{books['id'].nunique():,}")
    c2.metric("Users", f"{ratings['user_id'].nunique():,}")
    c3.metric("Ratings", f"{len(ratings):,}")
    avg = ratings["rating"].mean()
    c4.metric("Average rating", f"{avg:.2f} / 5" if pd.notna(avg) else "N/A")
    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Top rated books (minimum 1,000 ratings)")
        top = books[books["ratings_count"] >= 1000].nlargest(10, "average_rating")
        if not top.empty:
            fig = px.bar(top.sort_values("average_rating"), x="average_rating", y="title", orientation="h", labels={"average_rating":"Average rating", "title":"Book"})
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Not enough rating data to calculate this chart.")
    with right:
        st.subheader("Books by publication year")
        if "original_publication_year" in books:
            years = books[books["original_publication_year"].between(1900, 2020)].groupby("original_publication_year").size().reset_index(name="Books")
            if not years.empty:
                st.plotly_chart(px.line(years, x="original_publication_year", y="Books"), use_container_width=True)
            else:
                st.info("Publication year is not available.")
    st.subheader("Most rated books")
    st.dataframe(books.nlargest(10, "ratings_count")[["title", "authors", "average_rating", "ratings_count"]], use_container_width=True, hide_index=True)

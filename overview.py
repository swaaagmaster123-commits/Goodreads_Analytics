import pandas as pd
import plotly.express as px
import streamlit as st


def render(books, ratings):
    """Render summary metrics and charts for the loaded Goodreads data."""
    st.header("Goodreads Overview")

    total_books = books["id"].nunique() if "id" in books else len(books)
    total_users = ratings["user_id"].nunique() if "user_id" in ratings else 0
    total_ratings = len(ratings)
    average_rating = ratings["rating"].mean() if "rating" in ratings else float("nan")

    columns = st.columns(4)
    columns[0].metric("Total Books", f"{total_books:,}")
    columns[1].metric("Total Users", f"{total_users:,}")
    columns[2].metric("Total Ratings", f"{total_ratings:,}")
    columns[3].metric(
        "Average Rating",
        f"{average_rating:.2f} / 5" if pd.notna(average_rating) else "N/A",
    )

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Top-rated books (at least 1,000 ratings)")
        required = {"title", "average_rating", "ratings_count"}
        if required.issubset(books.columns):
            eligible = books.loc[books["ratings_count"].fillna(0) >= 1000]
            top_books = eligible.nlargest(10, "average_rating")
            if not top_books.empty:
                fig = px.bar(
                    top_books.sort_values("average_rating"),
                    x="average_rating",
                    y="title",
                    orientation="h",
                    labels={"average_rating": "Average rating", "title": "Book"},
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No books meet the minimum rating-count threshold.")
        else:
            st.info("Top-rated books cannot be shown because required columns are missing.")

    with right:
        st.subheader("Books by publication year")
        year_column = "original_publication_year"
        if year_column in books.columns:
            years = pd.to_numeric(books[year_column], errors="coerce")
            valid_years = years.between(1900, 2020)
            year_counts = (
                books.loc[valid_years]
                .assign(publication_year=years.loc[valid_years])
                .groupby("publication_year")
                .size()
                .reset_index(name="Books")
            )
            if not year_counts.empty:
                st.plotly_chart(
                    px.line(year_counts, x="publication_year", y="Books"),
                    use_container_width=True,
                )
            else:
                st.info("No valid publication years are available.")
        else:
            st.info("Publication-year data is unavailable.")

    st.subheader("Most-rated books")
    display_columns = [
        column
        for column in ("title", "authors", "average_rating", "ratings_count")
        if column in books.columns
    ]
    if "ratings_count" in books.columns and display_columns:
        st.dataframe(
            books.nlargest(10, "ratings_count")[display_columns],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Most-rated books cannot be shown because rating-count data is unavailable.")

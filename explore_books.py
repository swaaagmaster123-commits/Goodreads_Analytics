import pandas as pd
import streamlit as st


def render(books):
    """Render search, filtering, and details for a books DataFrame."""
    st.header("📚 Explore Books")
    st.write("Search, filter, and compare books in the Goodreads collection.")

    if books.empty:
        st.warning("No books are available.")
        return

    books = books.copy()
    for column in ("average_rating", "ratings_count", "original_publication_year"):
        if column in books.columns:
            books[column] = pd.to_numeric(books[column], errors="coerce")

    filtered = books
    search = st.text_input("Search by title or author", placeholder="For example: Harry Potter")
    if search.strip():
        title = filtered.get("title", pd.Series("", index=filtered.index)).fillna("").astype(str)
        authors = filtered.get("authors", pd.Series("", index=filtered.index)).fillna("").astype(str)
        filtered = filtered[
            title.str.contains(search, case=False, na=False, regex=False)
            | authors.str.contains(search, case=False, na=False, regex=False)
        ]

    if "language_code" in books.columns:
        languages = sorted(books["language_code"].dropna().astype(str).unique())
        selected_languages = st.multiselect("Language", languages)
        if selected_languages:
            filtered = filtered[filtered["language_code"].isin(selected_languages)]

    if "average_rating" in filtered.columns:
        minimum_rating = st.slider("Minimum average rating", 0.0, 5.0, 0.0, 0.5)
        filtered = filtered[filtered["average_rating"].fillna(0) >= minimum_rating]

    sort_options = {
        "Highest rating": "average_rating",
        "Most rated": "ratings_count",
        "Newest publication": "original_publication_year",
        "Title A–Z": "title",
    }
    available_sorts = [label for label, column in sort_options.items() if column in filtered.columns]
    if available_sorts:
        selected_sort = st.selectbox("Sort results", available_sorts)
        sort_column = sort_options[selected_sort]
        filtered = filtered.sort_values(
            sort_column,
            ascending=selected_sort == "Title A–Z",
            na_position="last",
        )

    first, second = st.columns(2)
    first.metric("Books found", f"{len(filtered):,}")
    if "average_rating" in filtered.columns:
        mean_rating = filtered["average_rating"].mean()
        second.metric("Average rating", f"{mean_rating:.2f} / 5" if pd.notna(mean_rating) else "N/A")
    else:
        second.metric("Average rating", "N/A")

    if filtered.empty:
        st.warning("No books match these search criteria.")
        return

    display_columns = [
        column
        for column in (
            "title", "authors", "original_publication_year",
            "average_rating", "ratings_count", "language_code",
        )
        if column in filtered.columns
    ]
    st.dataframe(filtered[display_columns].head(500), use_container_width=True, hide_index=True)
    st.caption("Showing up to 500 rows. Refine the filters to narrow the results.")

    if "title" not in filtered.columns:
        return
    st.subheader("Book details")
    selected_index = st.selectbox(
        "Choose a book",
        filtered.index,
        format_func=lambda index: str(filtered.loc[index, "title"]),
    )
    selected_book = filtered.loc[selected_index]
    image_url = selected_book.get("image_url")
    left, right = st.columns([1, 3])
    with left:
        if pd.notna(image_url) and str(image_url).startswith("http"):
            st.image(image_url, use_container_width=True)
        else:
            st.info("No cover image available.")
    with right:
        st.subheader(str(selected_book["title"]))
        for label, column in (
            ("Author(s)", "authors"),
            ("Publication year", "original_publication_year"),
            ("Average rating", "average_rating"),
            ("Ratings count", "ratings_count"),
            ("Language", "language_code"),
        ):
            if column in selected_book.index:
                value = selected_book[column]
                st.write(f"**{label}:**", value if pd.notna(value) else "Unknown")

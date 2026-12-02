import pandas as pd
import streamlit as st


def render(books):
    st.header("📚 Explore Books")
    st.write("Search, filter and compare books in the Goodreads collection.")
    if books.empty:
        st.warning("No books are available.")
        return
    filtered = books.copy()
    search = st.text_input("Search by title or author", placeholder="For example: Harry Potter")
    if search.strip():
        mask = filtered["title"].str.contains(search, case=False, na=False) | filtered["authors"].str.contains(search, case=False, na=False)
        filtered = filtered[mask]
    col1, col2, col3 = st.columns(3)
    with col1:
        languages = sorted(filtered["language_code"].dropna().astype(str).unique()) if "language_code" in filtered else []
        selected_languages = st.multiselect("Language", languages)
    with col2:
        minimum = st.slider("Minimum average rating", 0.0, 5.0, 0.0, 0.5)
    with col3:
        minimum_count = st.number_input("Minimum number of ratings", min_value=0, value=0, step=100)
    if selected_languages and "language_code" in filtered:
        filtered = filtered[filtered["language_code"].isin(selected_languages)]
    filtered = filtered[(filtered["average_rating"].fillna(0) >= minimum) & (filtered["ratings_count"].fillna(0) >= minimum_count)]
    sort = st.selectbox("Sort results", ["Highest rating", "Most rated", "Newest publication", "Title A–Z"])
    sort_col, ascending = {"Highest rating":("average_rating",False), "Most rated":("ratings_count",False), "Newest publication":("original_publication_year",False), "Title A–Z":("title",True)}[sort]
    filtered = filtered.sort_values(sort_col, ascending=ascending, na_position="last")
    a, b = st.columns(2)
    a.metric("Books found", f"{len(filtered):,}")
    mean = filtered["average_rating"].mean()
    b.metric("Average rating", f"{mean:.2f} / 5" if pd.notna(mean) else "N/A")
    if filtered.empty:
        st.warning("No books match these filters.")
        return
    columns = [c for c in ["title", "authors", "original_publication_year", "average_rating", "ratings_count", "language_code"] if c in filtered]
    st.dataframe(filtered[columns].head(500), use_container_width=True, hide_index=True)
    st.caption("Showing up to 500 rows. Refine the filters to narrow the results.")
    st.subheader("Book details")
    chosen = st.selectbox("Choose a book", filtered.index, format_func=lambda i: filtered.loc[i, "title"])
    book = filtered.loc[chosen]
    image_url = book.get("image_url")
    left, right = st.columns([1, 3])
    with left:
        if pd.notna(image_url) and str(image_url).startswith("http"):
            st.image(image_url, use_container_width=True)
        else:
            st.info("No cover image available.")
    with right:
        st.subheader(book["title"])
        st.write("**Author(s):**", book["authors"])
        st.write("**Publication year:**", book.get("original_publication_year", "Unknown"))
        st.write("**Average rating:**", book.get("average_rating", "N/A"))
        st.write("**Ratings count:**", f"{int(book['ratings_count']):,}")
        st.write("**Language:**", book.get("language_code", "Unknown"))

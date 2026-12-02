import plotly.express as px
import streamlit as st


def render(books, tags, book_tags):
    st.header("🏷️ Genres & Authors")
    merged = book_tags.merge(tags, on="tag_id", how="left")
    popular = merged.groupby("tag_name", dropna=False)["count"].sum().nlargest(15).sort_values().reset_index()
    st.subheader("Most popular tags")
    st.plotly_chart(px.bar(popular, x="count", y="tag_name", orientation="h", labels={"count":"Tag uses", "tag_name":"Tag"}), use_container_width=True)
    st.divider()
    st.subheader("Top authors")
    authors = books.assign(authors=books["authors"].str.split(", ")).explode("authors")
    author_counts = authors["authors"].value_counts().head(10).sort_values().rename_axis("Author").reset_index(name="Number of books")
    st.plotly_chart(px.bar(author_counts, x="Number of books", y="Author", orientation="h"), use_container_width=True)
    st.divider()
    st.subheader("Explore a tag")
    tag_options = tags.dropna(subset=["tag_name"]).sort_values("tag_name")
    selected_name = st.selectbox("Choose a tag", tag_options["tag_name"].tolist())
    selected_id = tag_options.loc[tag_options["tag_name"] == selected_name, "tag_id"].iloc[0]
    # book_tags uses Goodreads book_id; books.book_id is the matching key (not books.id).
    matches = book_tags[book_tags["tag_id"] == selected_id].merge(books, left_on="goodreads_book_id", right_on="book_id", how="inner")
    matches = matches.sort_values("count", ascending=False)
    if matches.empty:
        st.info("No matching books were found for this tag.")
    else:
        st.dataframe(matches[["title", "authors", "average_rating", "count"]].head(30), use_container_width=True, hide_index=True)

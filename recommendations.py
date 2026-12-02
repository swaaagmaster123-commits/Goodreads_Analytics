import pandas as pd
import streamlit as st


def render(books, ratings, tags, book_tags, to_read):
    st.header("💡 Personalized Book Recommendations")
    st.write("Choose a reader. Suggestions are based on books they rated highly and the tags attached to those books.")
    user_activity = ratings.groupby("user_id").size().sort_values(ascending=False)
    eligible = user_activity[user_activity >= 5]
    if eligible.empty:
        st.warning("There are not enough user ratings to build recommendations.")
        return
    user_id = st.selectbox("Choose a user", eligible.head(500).index.tolist(), format_func=lambda x: f"User {x} ({int(user_activity.loc[x])} ratings)")
    user_ratings = ratings[ratings["user_id"] == user_id]
    positive = user_ratings[user_ratings["rating"] >= 4]
    if positive.empty:
        st.info("This user has no ratings of 4 or 5. Try another user.")
        return
    # ratings.book_id maps to books.id; book_tags.goodreads_book_id maps to books.book_id.
    liked = positive.merge(books[["id", "book_id", "title"]], left_on="book_id", right_on="id", how="inner")
    if liked.empty:
        st.warning("Could not match this user's rated books to the books table.")
        return
    preference_tags = book_tags[book_tags["goodreads_book_id"].isin(liked["book_id_y"])].merge(tags, on="tag_id", how="left")
    if preference_tags.empty:
        st.warning("No tag information is available for this user's highly rated books.")
        return
    tag_scores = preference_tags.groupby(["tag_id", "tag_name"])["count"].sum().sort_values(ascending=False).head(20).reset_index()
    st.subheader("Reader's favorite themes")
    st.dataframe(tag_scores[["tag_name", "count"]].head(10), use_container_width=True, hide_index=True)
    candidates = book_tags[book_tags["tag_id"].isin(tag_scores["tag_id"])].copy()
    weights = tag_scores.set_index("tag_id")["count"]
    candidates["weighted_score"] = candidates["count"] * candidates["tag_id"].map(weights).fillna(0)
    candidates = candidates.groupby("goodreads_book_id", as_index=False)["weighted_score"].sum()
    already_rated_ids = set(user_ratings["book_id"].dropna().astype(int))
    # Convert rated internal IDs to Goodreads IDs before excluding rated books.
    rated_goodreads_ids = set(books.loc[books["id"].isin(already_rated_ids), "book_id"].dropna().astype(int))
    candidates = candidates[~candidates["goodreads_book_id"].isin(rated_goodreads_ids)]
    recs = candidates.merge(books, left_on="goodreads_book_id", right_on="book_id", how="inner")
    recs = recs[recs["ratings_count"].fillna(0) >= 20]
    recs = recs.sort_values(["weighted_score", "average_rating", "ratings_count"], ascending=False).head(15)
    if recs.empty:
        st.warning("No unrated recommendations were found for this user.")
        return
    st.subheader("Recommended books")
    st.dataframe(recs[["title", "authors", "average_rating", "ratings_count", "weighted_score"]], use_container_width=True, hide_index=True)
    st.caption("Recommendations exclude books already rated by the selected user.")

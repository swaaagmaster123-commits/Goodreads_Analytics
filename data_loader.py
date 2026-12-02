from pathlib import Path
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent / "data"
REQUIRED_FILES = ["books.csv", "ratings.csv", "tags.csv", "book_tags.csv", "to_read.csv"]


def _read_csv(name, required_columns):
    path = DATA_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing data file: {path}. Put {name} inside the data folder.")
    frame = pd.read_csv(path)
    missing = sorted(set(required_columns) - set(frame.columns))
    if missing:
        raise ValueError(f"{name} is missing required columns: {', '.join(missing)}")
    return frame


@st.cache_data(show_spinner="Loading Goodreads data...")
def load_data():
    books = _read_csv("books.csv", ["id", "book_id", "title", "authors", "average_rating", "ratings_count"])
    ratings = _read_csv("ratings.csv", ["book_id", "user_id", "rating"])
    tags = _read_csv("tags.csv", ["tag_id", "tag_name"])
    book_tags = _read_csv("book_tags.csv", ["goodreads_book_id", "tag_id", "count"])
    to_read = _read_csv("to_read.csv", ["user_id", "book_id"])

    for col in ["id", "book_id", "original_publication_year", "ratings_count", "average_rating"]:
        if col in books:
            books[col] = pd.to_numeric(books[col], errors="coerce")
    for col in ["book_id", "user_id", "rating"]:
        ratings[col] = pd.to_numeric(ratings[col], errors="coerce")
    for col in ["tag_id", "count", "goodreads_book_id"]:
        book_tags[col] = pd.to_numeric(book_tags[col], errors="coerce")
    for col in ["tag_id"]:
        tags[col] = pd.to_numeric(tags[col], errors="coerce")
    for col in ["book_id", "user_id"]:
        to_read[col] = pd.to_numeric(to_read[col], errors="coerce")

    books["title"] = books["title"].fillna("Unknown title").astype(str)
    books["authors"] = books["authors"].fillna("Unknown author").astype(str)
    books["average_rating"] = books["average_rating"].clip(0, 5)
    books["ratings_count"] = books["ratings_count"].fillna(0).clip(lower=0)
    ratings = ratings.dropna(subset=["book_id", "user_id", "rating"])
    ratings = ratings[ratings["rating"].between(1, 5)]
    book_tags = book_tags.dropna(subset=["goodreads_book_id", "tag_id"])
    book_tags["count"] = book_tags["count"].fillna(0).clip(lower=0)
    tags["tag_name"] = tags["tag_name"].fillna("Unknown tag").astype(str)
    to_read = to_read.dropna(subset=["book_id", "user_id"])
    return books, ratings, tags, book_tags, to_read

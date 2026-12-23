"""Reads reviews from an uploaded CSV file and checks every row."""
import csv
import io

COLUMNS = {"product", "rating", "text"}
MAX_ROWS = 200


class CsvError(Exception):
    """A problem we can explain to the user."""


def read_reviews(uploaded_file):
    try:
        content = uploaded_file.read().decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise CsvError("Save the file as CSV UTF-8 and try again.") from error

    try:
        reader = csv.DictReader(io.StringIO(content))
        if not COLUMNS.issubset(reader.fieldnames or []):
            raise CsvError("The first line must have the columns: product, rating, text.")
        rows = list(reader)
    except csv.Error as error:
        raise CsvError("This is not a valid CSV file.") from error
    if not rows:
        raise CsvError("The file has no reviews.")
    if len(rows) > MAX_ROWS:
        raise CsvError(f"Please import {MAX_ROWS} reviews or less at one time.")
    return [check_row(number, row) for number, row in enumerate(rows, start=1)]


def check_row(number, row):
    product = (row["product"] or "").strip()
    text = (row["text"] or "").strip()
    rating = (row["rating"] or "").strip()
    if not product or len(product) > 120:
        raise CsvError(f"Review {number}: the product name is missing or too long.")
    if rating not in {"1", "2", "3", "4", "5"}:
        raise CsvError(f"Review {number}: the rating must be 1, 2, 3, 4 or 5.")
    if not 10 <= len(text) <= 5000 or "\x00" in text:
        raise CsvError(f"Review {number}: the text must have 10 to 5000 characters.")
    return {"product": product, "rating": int(rating), "text": text}

'''
Ellie Meredith
IS 303 - A06

Movie Ratings Analysis
This is designed to analyze movie rating data to find which genres are rated highest,
how ratings have changed over time, and which platforms have the
most engaged viewers.

Inputs:
- movie_ratings.csv: 50 rows, columns: movie_title, genre, release_year,
  reviewer_id, rating_1_5, times_watched, would_recommend, platform

Processes:
- load_data(): reads CSV into DataFrame and prints basic info
- clean_data(): fixes inconsistent genre/platform text, converts release_year
  to numeric, handles missing rating and times_watched values
- validate_data(): asserts no missing ratings, all ratings in valid range,
  release_year is numeric
- analyze_data(): groupby genre for average rating, groupby release_year
  for average rating over time
- create_charts(): bar chart of avg rating by genre, line chart of avg
  rating by year

Outputs:
- Average rating by genre (printed table)
- Average rating by release year (printed table)
- Bar chart saved as avg_rating_by_genre.png
- Line chart saved as avg_rating_by_year.png
'''

import pandas as pd
import matplotlib.pyplot as plt


def load_data(filepath):
    """Load CSV and return a DataFrame."""
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} rows from {filepath}")
    print(df.head())
    return df


def clean_data(df):
    """Clean the data: fix text inconsistencies, convert types, handle missing values."""
    # Standardize genre to title case (fixes "action", "SCI-FI", "animation")
    df["genre"] = df["genre"].str.title()

    # Standardize platform to title case (fixes "disney+", "NETFLIX")
    df["platform"] = df["platform"].str.title()

    # Convert release_year to numeric (fixes "two thousand twelve")
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")

    # Drop rows with missing rating (can't analyze without it)
    df = df.dropna(subset=["rating_1_5"])

    # Fill missing times_watched with the median
    median_watched = df["times_watched"].median()
    df["times_watched"] = df["times_watched"].fillna(median_watched)

    print(f"After cleaning: {len(df)} rows")
    return df


def validate_data(df):
    """Run assert checks to verify data quality after cleaning."""
    assert df["rating_1_5"].notna().all(), "rating_1_5 still has missing values"
    assert (df["rating_1_5"] >= 1).all() and (df["rating_1_5"] <= 5).all(), \
        "Ratings should be between 1 and 5"
    assert df["release_year"].dtype in ["float64", "int64"], \
        "release_year should be numeric"
    print("All validation checks passed")


def analyze_data(df):
    """Analyze average rating by genre and by release year."""
    # Average rating by genre
    genre_ratings = df.groupby("genre")["rating_1_5"].mean().sort_values(ascending=False)
    print("\n=== Average Rating by Genre ===")
    print(genre_ratings.round(2))

    # Average rating by release year
    year_ratings = df.groupby("release_year")["rating_1_5"].mean().sort_index()
    print("\n=== Average Rating by Release Year ===")
    print(year_ratings.round(2))

    return genre_ratings, year_ratings


def create_charts(genre_ratings, year_ratings):
    """Create and save bar and line charts."""
    # Bar chart: average rating by genre
    genre_ratings.plot(kind="bar", color="steelblue")
    plt.title("Average Rating by Genre")
    plt.xlabel("Genre")
    plt.ylabel("Average Rating (1-5)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("avg_rating_by_genre.png")
    # plt.show()
    print("Chart saved as avg_rating_by_genre.png")

    # Line chart: average rating by release year
    year_ratings.plot(kind="line", marker="o", color="darkorange")
    plt.title("Average Rating by Release Year")
    plt.xlabel("Release Year")
    plt.ylabel("Average Rating (1-5)")
    plt.tight_layout()
    plt.savefig("avg_rating_by_year.png")
    # plt.show()
    print("Chart saved as avg_rating_by_year.png")


# --- Main Pipeline ---

df = load_data("movie_ratings.csv")
df = clean_data(df)
validate_data(df)
genre_data, year_data = analyze_data(df)
create_charts(genre_data, year_data)
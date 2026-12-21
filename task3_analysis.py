# TrendPulse - Task 3
# Data Analysis using Pandas and NumPy

import pandas as pd
import numpy as np
from pathlib import Path


# Define input and output file paths
DATA_FOLDER = Path("data")

INPUT_FILE = DATA_FOLDER / "trends_clean.csv"
OUTPUT_FILE = DATA_FOLDER / "trends_analysed.csv"


# Step 1: Load and explore the cleaned dataset
def load_and_explore():

    try:
        # Read the CSV file created in Task 2
        df = pd.read_csv(INPUT_FILE)

        print("TrendPulse Task 3 - Data Analysis")
        print("--------------------------------")

        # Display dataset dimensions
        print(f"\nLoaded data: {df.shape}")

        # Display first five rows
        print("\nFirst 5 rows:")
        print(df.head().to_string(index=False))

        # Calculate average score and comments
        average_score = df["score"].mean()
        average_comments = df["num_comments"].mean()

        print(f"\nAverage score   : {average_score:,.2f}")
        print(f"Average comments: {average_comments:,.2f}")

        return df

    except (FileNotFoundError, pd.errors.EmptyDataError) as error:
        print(f"Error loading data: {error}")
        return None


# Step 2: Perform statistical analysis using NumPy
def analyse_data(df):

    # Convert score column into a NumPy array
    scores = df["score"].to_numpy()

    # Calculate statistical measures using NumPy
    mean_score = np.mean(scores)
    median_score = np.median(scores)
    std_score = np.std(scores)

    max_score = np.max(scores)
    min_score = np.min(scores)

    print("\n--- NumPy Stats ---")

    print(f"Mean score   : {mean_score:,.2f}")
    print(f"Median score : {median_score:,.2f}")
    print(f"Std deviation: {std_score:,.2f}")
    print(f"Max score    : {max_score:,}")
    print(f"Min score    : {min_score:,}")

    # Find the category containing the most stories
    category_counts = df["category"].value_counts()

    most_common_category = category_counts.idxmax()
    most_common_count = category_counts.max()

    print(
        f"\nMost stories in: "
        f"{most_common_category} ({most_common_count} stories)"
    )

    # Identify the story with the highest comment count
    most_commented_index = df["num_comments"].idxmax()

    most_commented_story = df.loc[most_commented_index]

    print(
        f'\nMost commented story: '
        f'"{most_commented_story["title"]}" '
        f'- {most_commented_story["num_comments"]:,} comments'
    )

    return mean_score


# Step 3: Add calculated columns
def add_new_columns(df, average_score):

    # Engagement measures discussion relative to upvotes
    df["engagement"] = (
        df["num_comments"] / (df["score"] + 1)
    )

    # Mark stories with scores above the overall average
    df["is_popular"] = df["score"] > average_score

    print("\nNew columns added:")
    print("1. engagement")
    print("2. is_popular")

    # Preview the new calculated columns
    print("\nPreview:")
    print(
        df[
            ["title", "score", "num_comments",
             "engagement", "is_popular"]
        ].head().to_string(index=False)
    )

    return df


# Step 4: Save the analysed data
def save_results(df):

    try:
        # Save DataFrame without its index
        df.to_csv(
            OUTPUT_FILE,
            index=False,
            encoding="utf-8"
        )

        print(f"\nSaved {len(df)} rows to {OUTPUT_FILE}")

    except OSError as error:
        print(f"Error saving analysed data: {error}")


# Main execution function
def main():

    # Load and explore data
    df = load_and_explore()

    if df is None:
        return

    if df.empty:
        print("No stories available for analysis.")
        return

    # Check that required columns exist
    required_columns = {
        "title",
        "category",
        "score",
        "num_comments"
    }

    if not required_columns.issubset(df.columns):
        print("Error: Required columns are missing.")
        return

    # Calculate statistics
    average_score = analyse_data(df)

    # Add new columns
    analysed_df = add_new_columns(df, average_score)

    # Save results
    save_results(analysed_df)

    print("\nTrendPulse Task 3 completed!")


if __name__ == "__main__":
    main()
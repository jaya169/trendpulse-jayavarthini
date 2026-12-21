# TrendPulse - Task 4
# Visualize Hacker News trends using Matplotlib

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# Input and output locations
INPUT_FILE = Path("data/trends_analysed.csv")
OUTPUT_FOLDER = Path("outputs")

# Required columns from Task 3
REQUIRED_COLUMNS = {
    "title",
    "category",
    "score",
    "num_comments",
    "is_popular"
}


# Step 1: Load the analysed data
def load_data():

    if not INPUT_FILE.exists():
        print(f"Error: File not found: {INPUT_FILE}")
        print("Please run task3_analysis.py first.")
        return None

    try:
        df = pd.read_csv(INPUT_FILE)

    except (OSError, ValueError, pd.errors.EmptyDataError) as error:
        print(f"Error reading CSV: {error}")
        return None

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        print(f"Error: Missing columns: {sorted(missing_columns)}")
        return None

    if df.empty:
        print("Error: The analysed CSV contains no stories.")
        return None

    # Ensure numeric fields are valid
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["num_comments"] = pd.to_numeric(
        df["num_comments"], errors="coerce"
    )

    df = df.dropna(
        subset=["title", "category", "score", "num_comments"]
    ).copy()

    if df.empty:
        print("Error: No valid rows available for visualization.")
        return None

    # Convert CSV popularity values into Boolean values
    df["is_popular"] = (
        df["is_popular"]
        .astype(str)
        .str.strip()
        .str.lower()
        .eq("true")
    )

    # Create output folder if needed
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    print(f"Loaded {len(df)} stories from {INPUT_FILE}")

    return df


# Shorten titles longer than 50 characters
def shorten_title(title):

    title = str(title)

    if len(title) > 50:
        return title[:47] + "..."

    return title


# Chart 1: Top 10 stories by score
def plot_top_stories(df, ax):

    # Select 10 highest-scoring stories
    top_stories = df.nlargest(10, "score")

    # Reverse order so highest score appears at the top
    top_stories = top_stories.iloc[::-1]

    titles = top_stories["title"].apply(shorten_title)

    ax.barh(
        titles,
        top_stories["score"],
        color="steelblue"
    )

    ax.set_title("Top 10 Stories by Score")
    ax.set_xlabel("Score")
    ax.set_ylabel("Story Title")

    ax.grid(axis="x", alpha=0.25)


# Chart 2: Stories per category
def plot_categories(df, ax):

    category_counts = df["category"].value_counts()

    colors = [
        "royalblue",
        "darkorange",
        "seagreen",
        "mediumpurple",
        "crimson"
    ]

    bars = ax.bar(
        category_counts.index,
        category_counts.values,
        color=colors[:len(category_counts)]
    )

    ax.set_title("Stories per Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Number of Stories")

    ax.tick_params(axis="x", labelrotation=30)

    # Display counts above bars
    for bar in bars:
        height = bar.get_height()

        ax.annotate(
            f"{int(height)}",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom"
        )

    ax.set_ylim(0, max(category_counts.values) * 1.15)


# Chart 3: Score versus number of comments
def plot_scatter(df, ax):

    # Separate popular and non-popular stories
    popular = df[df["is_popular"]]
    not_popular = df[~df["is_popular"]]

    ax.scatter(
        not_popular["score"],
        not_popular["num_comments"],
        color="royalblue",
        alpha=0.7,
        label="Not Popular"
    )

    ax.scatter(
        popular["score"],
        popular["num_comments"],
        color="darkorange",
        alpha=0.7,
        label="Popular"
    )

    ax.set_title("Score vs Comments")
    ax.set_xlabel("Score")
    ax.set_ylabel("Number of Comments")

    ax.legend()
    ax.grid(alpha=0.25)


# Save an individual chart
def save_chart(df, plot_function, filename, figsize):

    fig, ax = plt.subplots(figsize=figsize)

    plot_function(df, ax)

    fig.tight_layout()

    output_path = OUTPUT_FOLDER / filename

    # Save before displaying or closing the chart
    plt.savefig(output_path, dpi=150, bbox_inches="tight")

    print(f"Saved: {output_path}")

    plt.close(fig)


# Bonus: Combine all three charts into one dashboard
def create_dashboard(df):

    # Use a 2x2 layout for better readability
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))

    # Top stories occupy the left side
    plot_top_stories(df, axes[0, 0])

    # Category chart appears in the top-right
    plot_categories(df, axes[0, 1])

    # Scatter plot appears in the bottom-left
    plot_scatter(df, axes[1, 0])

    # Hide unused fourth subplot
    axes[1, 1].axis("off")

    fig.suptitle(
        "TrendPulse Dashboard",
        fontsize=20,
        fontweight="bold"
    )

    fig.tight_layout(rect=[0, 0, 1, 0.96])

    output_path = OUTPUT_FOLDER / "dashboard.png"

    # Save dashboard before any plt.show() call
    plt.savefig(output_path, dpi=150, bbox_inches="tight")

    print(f"Saved: {output_path}")

    plt.close(fig)


# Main program
def main():

    print("Starting TrendPulse Task 4 Visualization...\n")

    df = load_data()

    if df is None:
        return

    # Generate Chart 1
    save_chart(
        df,
        plot_top_stories,
        "chart1_top_stories.png",
        (12, 7)
    )

    # Generate Chart 2
    save_chart(
        df,
        plot_categories,
        "chart2_categories.png",
        (9, 6)
    )

    # Generate Chart 3
    save_chart(
        df,
        plot_scatter,
        "chart3_scatter.png",
        (9, 6)
    )

    # Generate bonus dashboard
    create_dashboard(df)

    print("\nTrendPulse Task 4 completed!")


if __name__ == "__main__":
    main()
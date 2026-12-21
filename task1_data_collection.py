import requests
import json
import time
import os
import re
from datetime import datetime

# Hacker News API configuration
BASE_URL = "https://hacker-news.firebaseio.com/v0"

HEADERS = {
    "User-Agent": "TrendPulse/1.0"
}

# Keywords used to classify stories
CATEGORIES = {
    "technology": [
        "AI", "software", "tech", "code", "computer",
        "data", "cloud", "API", "GPU", "LLM"
    ],
    "worldnews": [
        "war", "government", "country", "president",
        "election", "climate", "attack", "global"
    ],
    "sports": [
        "NFL", "NBA", "FIFA", "sport", "game",
        "team", "player", "league", "championship"
    ],
    "science": [
        "research", "study", "space", "physics",
        "biology", "discovery", "NASA", "genome"
    ],
    "entertainment": [
        "movie", "film", "music", "Netflix",
        "game", "book", "show", "award", "streaming"
    ]
}

MAX_STORIES_PER_CATEGORY = 25


# Step 1: Fetch top 500 story IDs
def fetch_top_stories():
    url = f"{BASE_URL}/topstories.json"

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15
        )
        response.raise_for_status()

        story_ids = response.json()

        print("Successfully fetched top story IDs")
        return story_ids[:500]

    except (requests.RequestException, ValueError) as error:
        print(f"Error fetching top stories: {error}")
        return []


# Step 2: Fetch details of an individual story
def fetch_story_details(story_id):

    url = f"{BASE_URL}/item/{story_id}.json"

    max_retries = 3

    for attempt in range(max_retries):

        try:
            response = requests.get(
                url,
                headers=HEADERS,
                timeout=20
            )

            response.raise_for_status()

            return response.json()

        except (requests.RequestException, ValueError) as error:

            print(
                f"Attempt {attempt + 1} failed "
                f"for story {story_id}: {error}"
            )

            if attempt < max_retries - 1:
                time.sleep(1)

    print(f"Skipping story {story_id} after 3 attempts")

    return None

# Step 3: Check whether a title contains a keyword
def matches_keyword(title, keyword):

    return keyword.lower() in title.lower()



# Step 4: Categorize stories and collect required fields
def collect_stories():
    story_ids = fetch_top_stories()

    if not story_ids:
        print("No story IDs available.")
        return []

    # Fetch story details once to avoid duplicate API calls
    fetched_stories = []

    for story_id in story_ids:
        story = fetch_story_details(story_id)

        if not isinstance(story, dict):
            continue

        # Ignore deleted, dead, or non-story items
        if story.get("deleted") or story.get("dead"):
            continue

        if story.get("type") != "story":
            continue

        if not story.get("title"):
            continue

        fetched_stories.append(story)
    collected_stories = []
    used_ids = set()

    category_counts = {
        category: 0 for category in CATEGORIES
    }

    # Find all matching categories for each story
    story_matches = []

    for story in fetched_stories:
        title = story.get("title", "")

        matches = [
            category
            for category, keywords in CATEGORIES.items()
            if any(
                matches_keyword(title, keyword)
                for keyword in keywords
            )
        ]

        if matches:
            story_matches.append((story, matches))

    # Prioritize stories that match fewer categories
    story_matches.sort(key=lambda item: len(item[1]))

    for category in CATEGORIES:

        for story, matches in story_matches:

            if category_counts[category] >= MAX_STORIES_PER_CATEGORY:
                break

            story_id = story.get("id")

            if story_id in used_ids:
                continue

            if category not in matches:
                continue

            record = {
                "post_id": story_id,
                "title": story.get("title", ""),
                "category": category,
                "score": story.get("score", 0),
                "num_comments": story.get("descendants", 0),
                "author": story.get("by", "unknown"),
                "collected_at": datetime.now().isoformat()
            }

            collected_stories.append(record)
            used_ids.add(story_id)

            category_counts[category] += 1

        print(
            f"{category}: "
            f"{category_counts[category]} stories collected"
        )

        # One delay per category
        time.sleep(2)

    return collected_stories


# Step 5: Save collected stories to JSON
def save_to_json(stories):

    # Create data folder if it does not exist
    os.makedirs("data", exist_ok=True)

    # Generate filename using current date
    current_date = datetime.now().strftime("%Y%m%d")

    filename = f"data/trends_{current_date}.json"

    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(
                stories,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"Collected {len(stories)} stories. "
            f"Saved to {filename}"
        )

    except OSError as error:
        print(f"Error saving JSON file: {error}")


# Main program
def main():

    print("Starting TrendPulse Data Collection...")

    stories = collect_stories()

    save_to_json(stories)

    print("TrendPulse Task 1 completed!")


if __name__ == "__main__":
    main()
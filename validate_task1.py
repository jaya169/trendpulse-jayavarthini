import json
import glob
from collections import Counter

files = sorted(glob.glob("data/trends_*.json"))

if not files:
    print("No JSON output file found.")
    raise SystemExit(1)

filename = files[-1]

with open(filename, "r", encoding="utf-8") as file:
    stories = json.load(file)

required_fields = {
    "post_id",
    "title",
    "category",
    "score",
    "num_comments",
    "author",
    "collected_at"
}

categories = {
    "technology",
    "worldnews",
    "sports",
    "science",
    "entertainment"
}

assert isinstance(stories, list)
assert all(required_fields <= set(story) for story in stories)
assert all(story["category"] in categories for story in stories)

ids = [story["post_id"] for story in stories]
assert len(ids) == len(set(ids)), "Duplicate stories found"

counts = Counter(story["category"] for story in stories)

assert all(count <= 25 for count in counts.values())
assert len(stories) <= 125

print("All structural validations passed!")
print(f"Total stories: {len(stories)}")
print(f"Category counts: {dict(counts)}")

if len(stories) < 100:
    print("Warning: Fewer than 100 matching stories collected.")
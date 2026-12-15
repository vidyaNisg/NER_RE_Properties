
import json
from pathlib import Path

INPUT_FILE = Path("scraped_articles.json")
OUTPUT_FILE = Path("scraped_articles_recovered.json")

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    content = file.read()

decoder = json.JSONDecoder()

results = []

# Find the beginning of the JSON array
start = content.find("[")

if start == -1:
    raise ValueError("No JSON array found.")

position = start + 1

while position < len(content):

    # Skip whitespace and commas
    while position < len(content) and content[position] in " \t\n\r,":
        position += 1

    if position >= len(content) or content[position] == "]":
        break

    try:
        item, end = decoder.raw_decode(content, position)

        if isinstance(item, dict):
            results.append(item)

        position = end

    except json.JSONDecodeError as error:
        print("\nCorrupted section found.")
        print("Error:", error)
        break

# Save all successfully recovered records
with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)

successful = sum(
    1 for item in results
    if item.get("status") == "success"
)

failed = sum(
    1 for item in results
    if item.get("status") == "failed"
)

print("\nRecovery completed.")
print("Recovered records:", len(results))
print("Successful:", successful)
print("Failed:", failed)
print("Recovered file:", OUTPUT_FILE)

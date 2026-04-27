import json
import re
import hashlib
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "processed" / "games_cleaned.json"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

INVALID_VALUES = {"", "-", "--", "none", "null", "None", "NULL"}


def normalize_name(value: str) -> str:
    return str(value).strip()


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"\s+", "_", value)
    value = re.sub(r"[^\w]", "_", value, flags=re.UNICODE)
    value = re.sub(r"_+", "_", value).strip("_")
    return value


def make_id(prefix: str, name: str) -> str:
    slug = slugify(name)

    if not slug:
        short_hash = hashlib.md5(name.encode("utf-8")).hexdigest()[:8]
        return f"{prefix}_{short_hash}"

    return f"{prefix}_{slug}"


def ensure_list(value):
    if value is None:
        return []

    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]

    if isinstance(value, str):
        value = value.strip()
        if not value:
            return []
        parts = re.split(r"[;,]", value)
        return [p.strip() for p in parts if p.strip()]

    return []


def add_unique_items(target_dict, values, prefix):
    for raw_value in values:
        value = normalize_name(raw_value)

        if not value or value in INVALID_VALUES:
            continue

        item_id = make_id(prefix, value)

        if item_id not in target_dict:
            target_dict[item_id] = {
                "_id": item_id,
                "name": value
            }


def main():
    print(f"Leggo file da: {INPUT_FILE}")
    print(f"Esiste? {INPUT_FILE.exists()}")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"File non trovato: {INPUT_FILE}")

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    genres_dict = {}
    developers_dict = {}
    publishers_dict = {}
    platforms_dict = {}

    for game in games:
        add_unique_items(genres_dict, ensure_list(game.get("genres")), "genre")
        add_unique_items(developers_dict, ensure_list(game.get("developer")), "developer")
        add_unique_items(publishers_dict, ensure_list(game.get("publisher")), "publisher")
        add_unique_items(platforms_dict, ensure_list(game.get("platforms")), "platform")

    genres = sorted(genres_dict.values(), key=lambda x: x["name"].lower())
    developers = sorted(developers_dict.values(), key=lambda x: x["name"].lower())
    publishers = sorted(publishers_dict.values(), key=lambda x: x["name"].lower())
    platforms = sorted(platforms_dict.values(), key=lambda x: x["name"].lower())

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_DIR / "genres.json", "w", encoding="utf-8") as f:
        json.dump(genres, f, indent=2, ensure_ascii=False)

    with open(OUTPUT_DIR / "developers.json", "w", encoding="utf-8") as f:
        json.dump(developers, f, indent=2, ensure_ascii=False)

    with open(OUTPUT_DIR / "publishers.json", "w", encoding="utf-8") as f:
        json.dump(publishers, f, indent=2, ensure_ascii=False)

    with open(OUTPUT_DIR / "platforms.json", "w", encoding="utf-8") as f:
        json.dump(platforms, f, indent=2, ensure_ascii=False)

    print("\nFile creati correttamente in data/processed:")
    print(f"- genres.json ({len(genres)} documenti)")
    print(f"- developers.json ({len(developers)} documenti)")
    print(f"- publishers.json ({len(publishers)} documenti)")
    print(f"- platforms.json ({len(platforms)} documenti)")


if __name__ == "__main__":
    main()
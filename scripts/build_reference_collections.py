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


def add_item(target_dict, value, prefix, appid):
    value = normalize_name(value)

    if not value or value in INVALID_VALUES:
        return None

    item_id = make_id(prefix, value)

    if item_id not in target_dict:
        target_dict[item_id] = {
            "_id": item_id,
            "name": value,
            "game_appids": []
        }

    if appid not in target_dict[item_id]["game_appids"]:
        target_dict[item_id]["game_appids"].append(appid)

    return item_id


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    developers_dict = {}
    publishers_dict = {}
    genres_dict = {}
    platforms_dict = {}

    games_mongo = []

    for game in games:
        appid = game.get("appid")

        dev_ids = []
        pub_ids = []
        genre_ids = []
        platform_ids = []

        for dev in ensure_list(game.get("developer")):
            dev_id = add_item(developers_dict, dev, "developer", appid)
            if dev_id:
                dev_ids.append(dev_id)

        for pub in ensure_list(game.get("publisher")):
            pub_id = add_item(publishers_dict, pub, "publisher", appid)
            if pub_id:
                pub_ids.append(pub_id)

        for genre in ensure_list(game.get("genres")):
            genre_id = add_item(genres_dict, genre, "genre", appid)
            if genre_id:
                genre_ids.append(genre_id)

        for platform in ensure_list(game.get("platforms")):
            platform_id = add_item(platforms_dict, platform, "platform", appid)
            if platform_id:
                platform_ids.append(platform_id)

        # nuovo documento game con ID
        game_doc = dict(game)
        game_doc["developer_ids"] = dev_ids
        game_doc["publisher_ids"] = pub_ids
        game_doc["genre_ids"] = genre_ids
        game_doc["platform_ids"] = platform_ids

        games_mongo.append(game_doc)

    # sorting
    developers = sorted(developers_dict.values(), key=lambda x: x["name"].lower())
    publishers = sorted(publishers_dict.values(), key=lambda x: x["name"].lower())
    genres = sorted(genres_dict.values(), key=lambda x: x["name"].lower())
    platforms = sorted(platforms_dict.values(), key=lambda x: x["name"].lower())

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    def save(name, data):
        with open(OUTPUT_DIR / name, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    save("developers.json", developers)
    save("publishers.json", publishers)
    save("genres.json", genres)
    save("platforms.json", platforms)
    save("games_mongo.json", games_mongo)

    print("\nCreati tutti i file:")
    print(f"- developers ({len(developers)})")
    print(f"- publishers ({len(publishers)})")
    print(f"- genres ({len(genres)})")
    print(f"- platforms ({len(platforms)})")
    print(f"- games_mongo ({len(games_mongo)})")


if __name__ == "__main__":
    main()
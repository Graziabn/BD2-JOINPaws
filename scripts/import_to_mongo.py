import json
from pathlib import Path
from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "steam_store_games"

BASE_DIR = Path(__file__).resolve().parents[1]

COLLECTION_FILES = {
    "games": BASE_DIR / "data" / "processed" / "games_mongo.json",
    "developers": BASE_DIR / "data" / "processed" / "developers.json",
    "publishers": BASE_DIR / "data" / "processed" / "publishers.json",
    "genres": BASE_DIR / "data" / "processed" / "genres.json",
    "platforms": BASE_DIR / "data" / "processed" / "platforms.json",
    "users": BASE_DIR / "data" / "processed" / "users_seed.json",
    "reviews": BASE_DIR / "data" / "processed" / "reviews_seed.json",
}


def load_json_file(file_path: Path) -> list[dict]:
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array in file: {file_path}")

    return data


def import_collection(db, collection_name: str, file_path: Path) -> int:
    documents = load_json_file(file_path)

    collection = db[collection_name]
    collection.delete_many({})

    if documents:
        collection.insert_many(documents)

    return collection.count_documents({})


def main() -> None:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    print(f"Connected to MongoDB: {MONGO_URI}")
    print(f"Using database: {DB_NAME}")
    print()

    for collection_name, file_path in COLLECTION_FILES.items():
        count = import_collection(db, collection_name, file_path)
        print(f"Imported {count} documents into '{collection_name}'")

    print()
    print("Available collections:")
    for name in db.list_collection_names():
        print(f"- {name}: {db[name].count_documents({})} documents")

    client.close()


if __name__ == "__main__":
    main()
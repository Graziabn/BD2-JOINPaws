from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from pymongo import MongoClient
from pymongo.errors import PyMongoError


# Absolute path to this file
CURRENT_FILE = Path(__file__).resolve()

# Directory containing this script
SCRIPT_DIR = CURRENT_FILE.parent

# Project root.
# Assumption: sanity_check.py is inside the "scripts/" directory.
PROJECT_ROOT = SCRIPT_DIR.parent

# Processed data directory
DATA_DIR = PROJECT_ROOT / "data" / "processed"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run sanity checks on cleaned games, users, reviews, "
            "and the MongoDB wishlist collection."
        )
    )

    parser.add_argument(
        "--games-json",
        type=Path,
        default=DATA_DIR / "games_cleaned.json",
        help="Path to cleaned games JSON.",
    )

    parser.add_argument(
        "--users-json",
        type=Path,
        default=DATA_DIR / "users_seed.json",
        help="Path to users seed JSON.",
    )

    parser.add_argument(
        "--reviews-json",
        type=Path,
        default=DATA_DIR / "reviews_seed.json",
        help="Path to reviews seed JSON.",
    )

    parser.add_argument(
        "--mongo-uri",
        default="mongodb://localhost:27017/",
        help="MongoDB connection URI.",
    )

    parser.add_argument(
        "--db-name",
        default="steam_store_games",
        help="MongoDB database name.",
    )

    parser.add_argument(
        "--skip-wishlist-check",
        action="store_true",
        help="Skip checks on the MongoDB wishlists collection.",
    )

    return parser.parse_args()


def resolve_path(path: Path) -> Path:
    """
    Return an absolute path.

    If the user passes an absolute path, use it directly.
    If the user passes a relative path, interpret it from the project root.
    """
    if path.is_absolute():
        return path

    return PROJECT_ROOT / path


def load_json(path: Path) -> list[dict]:
    path = resolve_path(path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            f"Expected a list of documents in {path}, "
            f"got {type(data).__name__}"
        )

    return data


def check_duplicate_ids(
    documents: list[dict],
    id_field: str,
    label: str,
) -> list[str]:
    ids = [document.get(id_field) for document in documents]
    counts = Counter(ids)

    duplicates = [
        document_id
        for document_id, count in counts.items()
        if count > 1
    ]

    if duplicates:
        return [
            f"{label}: found {len(duplicates)} duplicate values "
            f"in '{id_field}'"
        ]

    return []


def check_games(games: list[dict]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    errors.extend(check_duplicate_ids(games, "appid", "games"))

    for game in games:
        if not isinstance(game.get("appid"), int):
            errors.append(f"games: invalid appid type for record {game!r}")
            continue

        for field in [
            "platforms",
            "categories",
            "genres",
            "steamspy_tags",
        ]:
            if field in game and not isinstance(game[field], list):
                errors.append(
                    f"games: field '{field}' is not a list "
                    f"for appid={game['appid']}"
                )

        if "price" in game and not isinstance(
            game["price"],
            (int, float),
        ):
            errors.append(
                f"games: invalid price type for appid={game['appid']}"
            )

        if "release_date" in game and game["release_date"] is None:
            warnings.append(
                f"games: missing release_date for appid={game['appid']}"
            )

    return errors, warnings


def check_users(users: list[dict]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    errors.extend(check_duplicate_ids(users, "_id", "users"))
    errors.extend(check_duplicate_ids(users, "username", "users"))
    errors.extend(check_duplicate_ids(users, "email", "users"))

    for user in users:
        user_id = user.get("_id")

        if not isinstance(user_id, str) or not user_id.strip():
            errors.append(f"users: invalid _id for user {user!r}")

        if (
            not isinstance(user.get("username"), str)
            or not user["username"].strip()
        ):
            errors.append(
                f"users: invalid username for user_id={user_id}"
            )

        if (
            not isinstance(user.get("email"), str)
            or "@" not in user["email"]
        ):
            errors.append(
                f"users: invalid email for user_id={user_id}"
            )

        if (
            "favorite_genres" in user
            and not isinstance(user["favorite_genres"], list)
        ):
            errors.append(
                "users: favorite_genres is not a list "
                f"for user_id={user_id}"
            )

    return errors, warnings


def check_reviews(
    reviews: list[dict],
    valid_game_ids: set[int],
    valid_user_ids: set[str],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    errors.extend(check_duplicate_ids(reviews, "_id", "reviews"))

    seen_pairs: set[tuple[str, int]] = set()

    for review in reviews:
        review_id = review.get("_id")
        user_id = review.get("user_id")
        appid = review.get("appid")
        rating = review.get("rating")

        if not isinstance(review_id, str) or not review_id.strip():
            errors.append(
                f"reviews: invalid _id in review {review!r}"
            )

        if (
            not isinstance(user_id, str)
            or user_id not in valid_user_ids
        ):
            errors.append(
                "reviews: invalid or missing user_id "
                f"for review_id={review_id}"
            )

        if (
            not isinstance(appid, int)
            or appid not in valid_game_ids
        ):
            errors.append(
                "reviews: invalid or missing appid "
                f"for review_id={review_id}"
            )

        if (
            not isinstance(rating, int)
            or not 1 <= rating <= 10
        ):
            errors.append(
                f"reviews: invalid rating for review_id={review_id}"
            )

        pair = (user_id, appid)

        if pair in seen_pairs:
            errors.append(
                "reviews: duplicate user-game pair found "
                f"for user_id={user_id}, appid={appid}"
            )
        else:
            seen_pairs.add(pair)

        if (
            not isinstance(review.get("comment"), str)
            or not review["comment"].strip()
        ):
            warnings.append(
                f"reviews: empty comment for review_id={review_id}"
            )

    return errors, warnings


def check_wishlists(
    wishlists: list[dict],
    valid_game_ids: set[int],
    valid_user_ids: set[str],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    seen_pairs: set[tuple[str, int]] = set()

    for wishlist_item in wishlists:
        wishlist_id = wishlist_item.get("_id")
        user_id = wishlist_item.get("user_id")
        appid = wishlist_item.get("appid")
        created_at = wishlist_item.get("created_at")

        if wishlist_id is None:
            errors.append(
                f"wishlists: missing _id in document {wishlist_item!r}"
            )

        if not isinstance(user_id, str):
            errors.append(
                "wishlists: invalid user_id type "
                f"for wishlist_id={wishlist_id}"
            )
        elif user_id not in valid_user_ids:
            errors.append(
                "wishlists: user does not exist "
                f"for wishlist_id={wishlist_id}, user_id={user_id}"
            )

        if not isinstance(appid, int):
            errors.append(
                "wishlists: invalid appid type "
                f"for wishlist_id={wishlist_id}"
            )
        elif appid not in valid_game_ids:
            errors.append(
                "wishlists: game does not exist "
                f"for wishlist_id={wishlist_id}, appid={appid}"
            )

        if not isinstance(created_at, datetime):
            errors.append(
                "wishlists: created_at is not a MongoDB date "
                f"for wishlist_id={wishlist_id}"
            )

        pair = (user_id, appid)

        if pair in seen_pairs:
            errors.append(
                "wishlists: duplicate user-game pair found "
                f"for user_id={user_id}, appid={appid}"
            )
        else:
            seen_pairs.add(pair)

    return errors, warnings


def check_wishlist_index(collection) -> list[str]:
    errors: list[str] = []

    expected_index_name = "uq_wishlist_user_game"
    expected_keys = [
        ("user_id", 1),
        ("appid", 1),
    ]

    indexes = collection.index_information()
    index = indexes.get(expected_index_name)

    if index is None:
        errors.append(
            "wishlists: unique compound index "
            f"'{expected_index_name}' does not exist"
        )
        return errors

    actual_keys = index.get("key", [])

    if actual_keys != expected_keys:
        errors.append(
            "wishlists: index "
            f"'{expected_index_name}' has unexpected fields: "
            f"{actual_keys!r}"
        )

    if index.get("unique") is not True:
        errors.append(
            "wishlists: index "
            f"'{expected_index_name}' is not unique"
        )

    return errors


def check_wishlist_database(
    mongo_uri: str,
    db_name: str,
) -> tuple[int, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    client = MongoClient(
        mongo_uri,
        serverSelectionTimeoutMS=5000,
    )

    try:
        client.admin.command("ping")

        db = client[db_name]
        collection_names = set(db.list_collection_names())

        if "wishlists" not in collection_names:
            errors.append(
                "wishlists: collection does not exist. "
                "Run scripts/import_to_mongo.py first."
            )
            return 0, errors, warnings

        if "users" not in collection_names:
            errors.append(
                "wishlists: users collection does not exist in MongoDB"
            )

        if "games" not in collection_names:
            errors.append(
                "wishlists: games collection does not exist in MongoDB"
            )

        if errors:
            return 0, errors, warnings

        valid_user_ids = {
            document["_id"]
            for document in db.users.find({}, {"_id": 1})
            if isinstance(document.get("_id"), str)
        }

        valid_game_ids = {
            document["appid"]
            for document in db.games.find({}, {"appid": 1})
            if isinstance(document.get("appid"), int)
        }

        wishlists = list(db.wishlists.find({}))

        wishlist_errors, wishlist_warnings = check_wishlists(
            wishlists,
            valid_game_ids,
            valid_user_ids,
        )

        errors.extend(wishlist_errors)
        warnings.extend(wishlist_warnings)
        errors.extend(check_wishlist_index(db.wishlists))

        return len(wishlists), errors, warnings

    finally:
        client.close()


def print_messages(
    title: str,
    messages: list[str],
    limit: int = 20,
) -> None:
    if not messages:
        print(f"{title}: none")
        print()
        return

    print(f"{title}:")

    for message in messages[:limit]:
        print(f"- {message}")

    if len(messages) > limit:
        print(f"- ... and {len(messages) - limit} more")

    print()


def main() -> None:
    args = parse_args()

    games_path = resolve_path(args.games_json)
    users_path = resolve_path(args.users_json)
    reviews_path = resolve_path(args.reviews_json)

    print("Running sanity check...")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Games file:   {games_path}")
    print(f"Users file:   {users_path}")
    print(f"Reviews file: {reviews_path}")

    if not args.skip_wishlist_check:
        print(f"MongoDB URI:  {args.mongo_uri}")
        print(f"Database:     {args.db_name}")

    print()

    games = load_json(games_path)
    users = load_json(users_path)
    reviews = load_json(reviews_path)

    game_errors, game_warnings = check_games(games)
    user_errors, user_warnings = check_users(users)

    valid_game_ids = {
        game["appid"]
        for game in games
        if isinstance(game.get("appid"), int)
    }

    valid_user_ids = {
        user["_id"]
        for user in users
        if isinstance(user.get("_id"), str)
    }

    review_errors, review_warnings = check_reviews(
        reviews,
        valid_game_ids,
        valid_user_ids,
    )

    wishlist_count: int | None = None
    wishlist_errors: list[str] = []
    wishlist_warnings: list[str] = []

    if not args.skip_wishlist_check:
        try:
            (
                wishlist_count,
                wishlist_errors,
                wishlist_warnings,
            ) = check_wishlist_database(
                args.mongo_uri,
                args.db_name,
            )
        except PyMongoError as error:
            wishlist_count = 0
            wishlist_errors.append(
                f"MongoDB connection failed: {error}"
            )

    errors = (
        game_errors
        + user_errors
        + review_errors
        + wishlist_errors
    )

    warnings = (
        game_warnings
        + user_warnings
        + review_warnings
        + wishlist_warnings
    )

    print("Sanity check completed.")
    print(f"Games loaded:    {len(games)}")
    print(f"Users loaded:    {len(users)}")
    print(f"Reviews loaded:  {len(reviews)}")

    if args.skip_wishlist_check:
        print("Wishlists check: skipped")
    else:
        print(f"Wishlists loaded: {wishlist_count}")

    print()

    print_messages("Warnings", warnings)

    if errors:
        print_messages("Errors", errors)
        raise SystemExit(1)

    print("All sanity checks passed successfully.")


if __name__ == "__main__":
    main()
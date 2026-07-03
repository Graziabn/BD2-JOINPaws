from flask import Flask, jsonify, request, render_template, redirect, url_for
from pymongo.errors import DuplicateKeyError
from datetime import date, datetime, timezone
from uuid import uuid4
from db import get_database

app = Flask(__name__)


@app.route("/")
def home():
    return jsonify({
        "message": "Backend Steam Store Games attivo"
    })


@app.route("/health")
def health_check():
    return jsonify({
        "status": "ok"
    })


@app.route("/db-test")
def db_test():
    db = get_database()

    collections = db.list_collection_names()

    return jsonify({
        "database": db.name,
        "collections": collections
    })


@app.route("/games/sample")
def sample_games():
    db = get_database()

    games = list(db.games.find({}, {
        "_id": 0,
        "appid": 1,
        "name": 1,
        "release_date": 1,
        "price": 1
    }).limit(10))

    return jsonify(games)


@app.route("/reviews/sample")
def sample_reviews():
    db = get_database()

    reviews = list(db.reviews.find({}, {
        "_id": 1,
        "user_id": 1,
        "appid": 1,
        "rating": 1,
        "comment": 1,
        "created_at": 1
    }).limit(10))

    return jsonify(reviews)


# =====================================================
# REVIEWS API
# =====================================================

@app.route("/reviews", methods=["GET"])
def get_reviews():
    db = get_database()

    reviews = list(db.reviews.find({}, {
        "_id": 1,
        "user_id": 1,
        "appid": 1,
        "rating": 1,
        "comment": 1,
        "created_at": 1,
        "updated_at": 1
    }).limit(50))

    return jsonify(reviews)


@app.route("/games/<int:appid>/reviews", methods=["GET"])
def get_reviews_by_game(appid):
    db = get_database()

    reviews = list(db.reviews.find({"appid": appid}, {
        "_id": 1,
        "user_id": 1,
        "appid": 1,
        "rating": 1,
        "comment": 1,
        "created_at": 1,
        "updated_at": 1
    }))

    return jsonify(reviews)


@app.route("/reviews", methods=["POST"])
def create_review():
    db = get_database()
    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must be valid JSON"
        }), 400

    required_fields = ["_id", "user_id", "appid", "rating", "comment"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "error": f"Missing required field: {field}"
            }), 400

    review = {
        "_id": data["_id"],
        "user_id": data["user_id"],
        "appid": data["appid"],
        "rating": data["rating"],
        "comment": data["comment"],
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at")
    }

    try:
        result = db.reviews.insert_one(review)
    except DuplicateKeyError:
        return jsonify({
            "error": "Review with this _id already exists"
        }), 409

    return jsonify({
        "message": "Review created successfully",
        "review_id": result.inserted_id
    }), 201


@app.route("/reviews/<review_id>", methods=["PUT"])
def update_review(review_id):
    db = get_database()
    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must be valid JSON"
        }), 400

    update_fields = {}

    if "rating" in data:
        update_fields["rating"] = data["rating"]

    if "comment" in data:
        update_fields["comment"] = data["comment"]

    if "updated_at" in data:
        update_fields["updated_at"] = data["updated_at"]

    if not update_fields:
        return jsonify({
            "error": "No valid fields provided for update"
        }), 400

    result = db.reviews.update_one(
        {"_id": review_id},
        {"$set": update_fields}
    )

    if result.matched_count == 0:
        return jsonify({
            "error": "Review not found"
        }), 404

    return jsonify({
        "message": "Review updated successfully",
        "matched_count": result.matched_count,
        "modified_count": result.modified_count
    })


@app.route("/reviews/<review_id>", methods=["DELETE"])
def delete_review(review_id):
    db = get_database()

    result = db.reviews.delete_one({
        "_id": review_id
    })

    if result.deleted_count == 0:
        return jsonify({
            "error": "Review not found"
        }), 404

    return jsonify({
        "message": "Review deleted successfully",
        "deleted_count": result.deleted_count
    })


# =====================================================
# USERS API
# =====================================================

@app.route("/users", methods=["GET"])
def get_users():
    db = get_database()

    users = list(db.users.find({}, {
        "_id": 1,
        "username": 1,
        "email": 1,
        "display_name": 1,
        "favorite_genres": 1,
        "created_at": 1
    }).limit(50))

    return jsonify(users)


@app.route("/users/<user_id>", methods=["GET"])
def get_user_by_id(user_id):
    db = get_database()

    user = db.users.find_one(
        {"_id": user_id},
        {
            "_id": 1,
            "username": 1,
            "email": 1,
            "display_name": 1,
            "favorite_genres": 1,
            "created_at": 1
        }
    )

    if user is None:
        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify(user)


@app.route("/users", methods=["POST"])
def create_user():
    db = get_database()
    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must be valid JSON"
        }), 400

    required_fields = ["_id", "username", "email", "display_name", "favorite_genres"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "error": f"Missing required field: {field}"
            }), 400

    if not isinstance(data["favorite_genres"], list):
        return jsonify({
            "error": "favorite_genres must be a list"
        }), 400

    user = {
        "_id": data["_id"],
        "username": data["username"],
        "email": data["email"],
        "display_name": data["display_name"],
        "favorite_genres": data["favorite_genres"],
        "created_at": data.get("created_at")
    }

    try:
        result = db.users.insert_one(user)
    except DuplicateKeyError:
        return jsonify({
            "error": "User with this _id already exists"
        }), 409

    return jsonify({
        "message": "User created successfully",
        "user_id": result.inserted_id
    }), 201


@app.route("/users/<user_id>", methods=["PUT"])
def update_user(user_id):
    db = get_database()
    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must be valid JSON"
        }), 400

    update_fields = {}

    if "username" in data:
        update_fields["username"] = data["username"]

    if "email" in data:
        update_fields["email"] = data["email"]

    if "display_name" in data:
        update_fields["display_name"] = data["display_name"]

    if "favorite_genres" in data:
        if not isinstance(data["favorite_genres"], list):
            return jsonify({
                "error": "favorite_genres must be a list"
            }), 400

        update_fields["favorite_genres"] = data["favorite_genres"]

    if not update_fields:
        return jsonify({
            "error": "No valid fields provided for update"
        }), 400

    result = db.users.update_one(
        {"_id": user_id},
        {"$set": update_fields}
    )

    if result.matched_count == 0:
        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify({
        "message": "User updated successfully",
        "matched_count": result.matched_count,
        "modified_count": result.modified_count
    })


@app.route("/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    db = get_database()

    result = db.users.delete_one({
        "_id": user_id
    })

    if result.deleted_count == 0:
        return jsonify({
            "error": "User not found"
        }), 404

    return jsonify({
        "message": "User deleted successfully",
        "deleted_count": result.deleted_count
    })

# =====================================================
# MINIMAL USER-ORIENTED UI
# =====================================================

def format_price(price):
    """
    Format game price for UI display.
    The Steam dataset stores numeric prices without explicit currency.
    For UI purposes, prices are displayed using euros.
    """
    if price is None:
        return "N/A"

    try:
        price_value = float(price)
    except (TypeError, ValueError):
        return str(price)

    if price_value == 0:
        return "Free to play"

    return f"€ {price_value:.2f}"


def get_related_names(db, collection_name, ids):
    """
    Resolve referenced ids into readable names.

    Example:
    genre_ids ["genre_action"] -> ["Action"]
    """
    if not ids:
        return []

    documents = list(db[collection_name].find(
        {"_id": {"$in": ids}},
        {
            "_id": 1,
            "name": 1
        }
    ))

    names_by_id = {
        document["_id"]: document.get("name", document["_id"])
        for document in documents
    }

    return [
        names_by_id.get(item_id, item_id)
        for item_id in ids
    ]


def get_current_ui_user(db):
    """
    Simulate a logged-in user for the minimal UI.

    The UI is user-oriented, so the visitor does not select an account manually.
    A real authentication system is out of scope for this project.
    """
    user = db.users.find_one(
        {},
        {
            "_id": 1,
            "username": 1,
            "display_name": 1,
            "email": 1,
            "favorite_genres": 1,
            "created_at": 1
        }
    )

    return user


def redirect_after_wishlist_action(appid):
    """
    Redirect after a wishlist add/remove operation.

    The hidden form field allows the same delete route to be used
    both from the game detail page and from the profile dashboard.
    """
    redirect_to = request.form.get("redirect_to", "game_detail")

    if redirect_to == "profile":
        return redirect(url_for("ui_profile"))

    return redirect(url_for("ui_game_detail", appid=appid))


@app.route("/ui")
def ui_home():
    return render_template("index.html")


@app.route("/ui/games")
def ui_games():
    db = get_database()

    search = request.args.get("q", "").strip()
    genre_id = request.args.get("genre", "").strip()
    platform_id = request.args.get("platform", "").strip()
    min_rating = request.args.get("min_rating", "").strip()
    only_reviewed = request.args.get("only_reviewed", "").strip()

    match_stage = {}

    if search:
        match_stage["name"] = {
            "$regex": search,
            "$options": "i"
        }

    if genre_id:
        match_stage["genre_ids"] = genre_id

    if platform_id:
        match_stage["platform_ids"] = platform_id

    pipeline = []

    if match_stage:
        pipeline.append({
            "$match": match_stage
        })

    pipeline.extend([
        {
            "$lookup": {
                "from": "reviews",
                "localField": "appid",
                "foreignField": "appid",
                "as": "reviews"
            }
        },
        {
            "$addFields": {
                "review_count": {
                    "$size": "$reviews"
                },
                "average_rating": {
                    "$cond": [
                        {"$gt": [{"$size": "$reviews"}, 0]},
                        {"$avg": "$reviews.rating"},
                        None
                    ]
                }
            }
        }
    ])

    rating_filters = {}

    if only_reviewed == "1":
        rating_filters["review_count"] = {
            "$gt": 0
        }

    if min_rating:
        try:
            min_rating_value = float(min_rating)
            rating_filters["average_rating"] = {
                "$gte": min_rating_value
            }
        except ValueError:
            pass

    if rating_filters:
        pipeline.append({
            "$match": rating_filters
        })

    pipeline.extend([
        {
            "$project": {
                "_id": 0,
                "appid": 1,
                "name": 1,
                "release_date": 1,
                "price": 1,
                "genre_ids": 1,
                "platform_ids": 1,
                "review_count": 1,
                "average_rating": {
                    "$round": ["$average_rating", 1]
                }
            }
        },
        {
            "$sort": {
                "review_count": -1,
                "average_rating": -1,
                "name": 1
            }
        },
        {
            "$limit": 60
        }
    ])

    games = list(db.games.aggregate(pipeline))

    for game in games:
        game["display_price"] = format_price(game.get("price"))

        game["genres"] = get_related_names(
            db,
            "genres",
            game.get("genre_ids", [])
        )[:3]

        game["platforms"] = get_related_names(
            db,
            "platforms",
            game.get("platform_ids", [])
        )[:3]

    genres = list(db.genres.find({}, {
        "_id": 1,
        "name": 1
    }).sort("name", 1))

    platforms = list(db.platforms.find({}, {
        "_id": 1,
        "name": 1
    }).sort("name", 1))

    return render_template(
        "games.html",
        games=games,
        genres=genres,
        platforms=platforms,
        search=search,
        selected_genre=genre_id,
        selected_platform=platform_id,
        selected_min_rating=min_rating,
        only_reviewed=only_reviewed
    )


@app.route("/ui/games/<int:appid>")
@app.route("/ui/games/<int:appid>/reviews")
def ui_game_detail(appid):
    db = get_database()

    game = db.games.find_one(
        {"appid": appid},
        {
            "_id": 0,
            "appid": 1,
            "name": 1,
            "release_date": 1,
            "price": 1,
            "genre_ids": 1,
            "platform_ids": 1,
            "developer_ids": 1,
            "publisher_ids": 1
        }
    )

    if game is None:
        return render_template(
            "game_detail.html",
            game=None,
            reviews=[],
            current_user=None,
            is_in_wishlist=False,
            error="Game not found"
        ), 404

    game["display_price"] = format_price(game.get("price"))

    game["genres"] = get_related_names(
        db,
        "genres",
        game.get("genre_ids", [])
    )

    game["platforms"] = get_related_names(
        db,
        "platforms",
        game.get("platform_ids", [])
    )

    game["developers"] = get_related_names(
        db,
        "developers",
        game.get("developer_ids", [])
    )

    game["publishers"] = get_related_names(
        db,
        "publishers",
        game.get("publisher_ids", [])
    )

    reviews = list(db.reviews.find(
        {"appid": appid},
        {
            "_id": 1,
            "user_id": 1,
            "appid": 1,
            "rating": 1,
            "comment": 1,
            "created_at": 1,
            "updated_at": 1
        }
    ).sort("created_at", -1))

    users = list(db.users.find({}, {
        "_id": 1,
        "username": 1,
        "display_name": 1
    }))

    user_map = {
        user["_id"]: user.get("display_name", user.get("username", user["_id"]))
        for user in users
    }

    for review in reviews:
        review["user_display_name"] = user_map.get(
            review.get("user_id"),
            review.get("user_id")
        )

    current_user = get_current_ui_user(db)

    is_in_wishlist = False

    if current_user is not None:
        wishlist_item = db.wishlists.find_one(
            {
                "user_id": current_user["_id"],
                "appid": appid
            },
            {
                "_id": 1
            }
        )

        is_in_wishlist = wishlist_item is not None

    return render_template(
        "game_detail.html",
        game=game,
        reviews=reviews,
        current_user=current_user,
        is_in_wishlist=is_in_wishlist,
        error=None
    )


@app.route("/ui/games/<int:appid>/wishlist", methods=["POST"])
def ui_add_to_wishlist(appid):
    db = get_database()

    current_user = get_current_ui_user(db)

    if current_user is None:
        return redirect(url_for("ui_game_detail", appid=appid))

    game = db.games.find_one(
        {"appid": appid},
        {
            "_id": 1,
            "appid": 1
        }
    )

    if game is None:
        return redirect(url_for("ui_games"))

    wishlist_item = {
        "user_id": current_user["_id"],
        "appid": appid,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        db.wishlists.insert_one(wishlist_item)
    except DuplicateKeyError:
        # The compound unique index makes repeated additions idempotent.
        pass

    return redirect_after_wishlist_action(appid)


@app.route(
    "/ui/games/<int:appid>/wishlist/delete",
    methods=["POST"]
)
def ui_remove_from_wishlist(appid):
    db = get_database()

    current_user = get_current_ui_user(db)

    if current_user is None:
        return redirect(url_for("ui_game_detail", appid=appid))

    db.wishlists.delete_one(
        {
            "user_id": current_user["_id"],
            "appid": appid
        }
    )

    return redirect_after_wishlist_action(appid)


@app.route("/ui/games/<int:appid>/reviews/create", methods=["POST"])
def ui_create_review(appid):
    db = get_database()

    current_user = get_current_ui_user(db)

    if current_user is None:
        return redirect(url_for("ui_game_detail", appid=appid))

    rating = request.form.get("rating", "").strip()
    comment = request.form.get("comment", "").strip()

    if not rating or not comment:
        return redirect(url_for("ui_game_detail", appid=appid))

    try:
        rating = int(rating)
    except ValueError:
        return redirect(url_for("ui_game_detail", appid=appid))

    if rating < 1 or rating > 10:
        return redirect(url_for("ui_game_detail", appid=appid))

    review = {
        "_id": f"ui-review-{uuid4()}",
        "user_id": current_user["_id"],
        "appid": appid,
        "rating": rating,
        "comment": comment,
        "created_at": date.today().isoformat(),
        "updated_at": None
    }

    try:
        db.reviews.insert_one(review)
    except DuplicateKeyError:
        return redirect(url_for("ui_game_detail", appid=appid))

    return redirect(url_for("ui_game_detail", appid=appid))

# =====================================================
# USER DASHBOARD UI
# =====================================================

@app.route("/ui/profile")
def ui_profile():
    db = get_database()

    current_user = get_current_ui_user(db)

    if current_user is None:
        return render_template(
            "profile.html",
            current_user=None,
            reviews=[],
            total_reviews=0,
            average_rating=None,
            wishlist_items=[],
            wishlist_count=0,
            error="No user is available in the database."
        )

    reviews_pipeline = [
        {
            "$match": {
                "user_id": current_user["_id"]
            }
        },
        {
            "$lookup": {
                "from": "games",
                "localField": "appid",
                "foreignField": "appid",
                "as": "game"
            }
        },
        {
            "$unwind": {
                "path": "$game",
                "preserveNullAndEmptyArrays": True
            }
        },
        {
            "$project": {
                "_id": 1,
                "user_id": 1,
                "appid": 1,
                "rating": 1,
                "comment": 1,
                "created_at": 1,
                "updated_at": 1,
                "game_name": {
                    "$ifNull": ["$game.name", "Unknown game"]
                },
                "release_date": "$game.release_date",
                "price": "$game.price"
            }
        },
        {
            "$sort": {
                "created_at": -1
            }
        }
    ]

    reviews = list(db.reviews.aggregate(reviews_pipeline))

    for review in reviews:
        review["display_price"] = format_price(review.get("price"))

    total_reviews = len(reviews)

    if total_reviews > 0:
        average_rating = round(
            sum(review.get("rating", 0) for review in reviews) / total_reviews,
            1
        )
    else:
        average_rating = None

    wishlist_pipeline = [
        {
            "$match": {
                "user_id": current_user["_id"]
            }
        },
        {
            "$lookup": {
                "from": "games",
                "localField": "appid",
                "foreignField": "appid",
                "as": "game"
            }
        },
        {
            "$unwind": {
                "path": "$game",
                "preserveNullAndEmptyArrays": True
            }
        },
        {
            "$project": {
                "_id": 1,
                "user_id": 1,
                "appid": 1,
                "created_at": 1,
                "game_name": {
                    "$ifNull": ["$game.name", "Unknown game"]
                },
                "release_date": "$game.release_date",
                "price": "$game.price",
                "genre_ids": {
                    "$ifNull": ["$game.genre_ids", []]
                },
                "platform_ids": {
                    "$ifNull": ["$game.platform_ids", []]
                }
            }
        },
        {
            "$sort": {
                "created_at": -1
            }
        }
    ]

    wishlist_items = list(db.wishlists.aggregate(wishlist_pipeline))

    for wishlist_item in wishlist_items:
        wishlist_item["display_price"] = format_price(
            wishlist_item.get("price")
        )

        wishlist_item["genres"] = get_related_names(
            db,
            "genres",
            wishlist_item.get("genre_ids", [])
        )[:3]

        wishlist_item["platforms"] = get_related_names(
            db,
            "platforms",
            wishlist_item.get("platform_ids", [])
        )[:3]

    wishlist_count = len(wishlist_items)

    return render_template(
        "profile.html",
        current_user=current_user,
        reviews=reviews,
        total_reviews=total_reviews,
        average_rating=average_rating,
        wishlist_items=wishlist_items,
        wishlist_count=wishlist_count,
        error=None
    )


@app.route("/ui/reviews/<review_id>/edit", methods=["POST"])
def ui_edit_review(review_id):
    db = get_database()

    current_user = get_current_ui_user(db)

    if current_user is None:
        return redirect(url_for("ui_profile"))

    rating = request.form.get("rating", "").strip()
    comment = request.form.get("comment", "").strip()

    if not rating or not comment:
        return redirect(url_for("ui_profile"))

    try:
        rating = int(rating)
    except ValueError:
        return redirect(url_for("ui_profile"))

    if rating < 1 or rating > 10:
        return redirect(url_for("ui_profile"))

    db.reviews.update_one(
        {
            "_id": review_id,
            "user_id": current_user["_id"]
        },
        {
            "$set": {
                "rating": rating,
                "comment": comment,
                "updated_at": date.today().isoformat()
            }
        }
    )

    return redirect(url_for("ui_profile"))


@app.route("/ui/reviews/<review_id>/delete", methods=["POST"])
def ui_delete_review(review_id):
    db = get_database()

    current_user = get_current_ui_user(db)

    if current_user is None:
        return redirect(url_for("ui_profile"))

    db.reviews.delete_one(
        {
            "_id": review_id,
            "user_id": current_user["_id"]
        }
    )

    return redirect(url_for("ui_profile"))

if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, jsonify, request
from pymongo.errors import DuplicateKeyError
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


if __name__ == "__main__":
    app.run(debug=True)
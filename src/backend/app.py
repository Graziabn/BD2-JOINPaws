from flask import Flask, jsonify, request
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

    result = db.reviews.insert_one(review)

    return jsonify({
        "message": "Review created successfully",
        "review_id": result.inserted_id
    }), 201

@app.route("/reviews/<review_id>", methods=["PUT"])
def update_review(review_id):
    db = get_database()
    data = request.get_json()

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

if __name__ == "__main__":
    app.run(debug=True)
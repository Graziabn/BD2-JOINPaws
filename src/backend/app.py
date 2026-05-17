from flask import Flask, jsonify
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


if __name__ == "__main__":
    app.run(debug=True)
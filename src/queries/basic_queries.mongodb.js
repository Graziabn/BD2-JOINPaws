// Basic MongoDB queries for Steam Store Games project
// Database: steam_store_games

use("steam_store_games");

// 1. Show available collections
db.getCollectionNames();

// 2. Count documents by collection
db.games.countDocuments();
db.developers.countDocuments();
db.publishers.countDocuments();
db.genres.countDocuments();
db.platforms.countDocuments();
db.users.countDocuments();
db.reviews.countDocuments();

// 3. Find one document from each main collection
db.games.findOne();
db.users.findOne();
db.reviews.findOne();
db.genres.findOne();
db.platforms.findOne();

// 4. Search games by name
db.games.find(
  { name: /counter/i },
  {
    _id: 0,
    appid: 1,
    name: 1,
    release_date: 1,
    price: 1
  }
).limit(10);

// 5. Search games by genre id
db.games.find(
  { genre_ids: "genre_action" },
  {
    _id: 0,
    appid: 1,
    name: 1,
    genre_ids: 1
  }
).limit(10);

// 6. Search games by platform id
db.games.find(
  { platform_ids: "platform_windows" },
  {
    _id: 0,
    appid: 1,
    name: 1,
    platform_ids: 1
  }
).limit(10);

// 7. Search reviews with high rating
db.reviews.find(
  { rating: { $gte: 8 } },
  {
    _id: 1,
    user_id: 1,
    appid: 1,
    rating: 1,
    comment: 1,
    created_at: 1
  }
).limit(10);

// 8. Search users by favorite genre
db.users.find(
  { favorite_genres: "Action" },
  {
    _id: 1,
    username: 1,
    display_name: 1,
    favorite_genres: 1
  }
).limit(10);
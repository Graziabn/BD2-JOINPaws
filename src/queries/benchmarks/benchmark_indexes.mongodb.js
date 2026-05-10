// MongoDB benchmark queries for Steam Store Games project
// Database: steam_store_games

use("steam_store_games");

// =====================================================
// BENCHMARK 1: Search game by name
// Index tested: games.name
// Expected index name: name_1
// =====================================================

db.games.find({
  name: "Counter-Strike"
}).explain("executionStats");

// =====================================================
// BENCHMARK 2: Search games by genre id
// Index tested: games.genre_ids
// Expected index name: genre_ids_1
// =====================================================

db.games.find({
  genre_ids: "genre_action"
}).explain("executionStats");

// =====================================================
// BENCHMARK 3: Search reviews by appid
// Index tested: reviews.appid
// Expected index name: appid_1
// =====================================================

db.reviews.find({
  appid: 817440
}).explain("executionStats");

// =====================================================
// BENCHMARK 4: Search reviews by rating
// Index tested: reviews.rating
// Expected index name: rating_1
// =====================================================

db.reviews.find({
  rating: 9
}).explain("executionStats");

// =====================================================
// BENCHMARK 5: Search reviews by user_id
// Index tested: reviews.user_id
// Expected index name: user_id_1
// =====================================================

// Replace the value below with an existing user _id if needed.
// You can find one with: db.users.findOne()

db.reviews.find({
  user_id: "ffa628d4-45de-4c06-9a9b-47d9a2378be0"
}).explain("executionStats");
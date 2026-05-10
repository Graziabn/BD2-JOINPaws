// MongoDB indexes for Steam Store Games project
// Database: steam_store_games

use("steam_store_games");

// =====================================================
// GAMES INDEXES
// =====================================================

// Index for searching games by name
db.games.createIndex({ name: 1 });

// Index for searching games by genre id
db.games.createIndex({ genre_ids: 1 });

// Index for joining games with reviews
db.games.createIndex({ appid: 1 });

// =====================================================
// REVIEWS INDEXES
// =====================================================

// Index for joining reviews with games
db.reviews.createIndex({ appid: 1 });

// Index for filtering reviews by rating
db.reviews.createIndex({ rating: 1 });

// Index for searching reviews by user
db.reviews.createIndex({ user_id: 1 });

// =====================================================
// SHOW CREATED INDEXES
// =====================================================

db.games.getIndexes();
db.reviews.getIndexes();
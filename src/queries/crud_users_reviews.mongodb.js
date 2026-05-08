// MongoDB CRUD operations for Steam Store Games project
// Database: steam_store_games

use("steam_store_games");

// =====================================================
// CLEANUP PRE-TEST
// =====================================================
// Remove previous test documents if they already exist.
// This makes the script repeatable.

db.reviews.deleteOne({ _id: "test-review-001" });
db.users.deleteOne({ _id: "test-user-001" });

// =====================================================
// USERS CRUD
// =====================================================

// CREATE user
db.users.insertOne({
  _id: "test-user-001",
  username: "test.user",
  email: "test.user@example.com",
  display_name: "Test User",
  favorite_genres: ["Action", "Indie"],
  created_at: new Date().toISOString().split("T")[0]
});

// READ user
db.users.findOne({
  _id: "test-user-001"
});

// UPDATE user
db.users.updateOne(
  { _id: "test-user-001" },
  {
    $set: {
      display_name: "Updated Test User",
      favorite_genres: ["Action", "RPG"]
    }
  }
);

// READ updated user
db.users.findOne({
  _id: "test-user-001"
});

// =====================================================
// REVIEWS CRUD
// =====================================================

// CREATE review
db.reviews.insertOne({
  _id: "test-review-001",
  user_id: "test-user-001",
  appid: 10,
  rating: 8,
  comment: "Test review created for CRUD verification.",
  created_at: new Date().toISOString().split("T")[0],
  updated_at: null
});

// READ review
db.reviews.findOne({
  _id: "test-review-001"
});

// UPDATE review
db.reviews.updateOne(
  { _id: "test-review-001" },
  {
    $set: {
      rating: 9,
      comment: "Updated test review.",
      updated_at: new Date().toISOString().split("T")[0]
    }
  }
);

// READ updated review
db.reviews.findOne({
  _id: "test-review-001"
});

// =====================================================
// DELETE
// =====================================================

// DELETE review first because it depends on the user
db.reviews.deleteOne({
  _id: "test-review-001"
});

// DELETE user
db.users.deleteOne({
  _id: "test-user-001"
});

// Final checks: both should return null
db.reviews.findOne({
  _id: "test-review-001"
});

db.users.findOne({
  _id: "test-user-001"
});
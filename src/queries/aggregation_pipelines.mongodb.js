// MongoDB aggregation pipelines for Steam Store Games project
// Database: steam_store_games

use("steam_store_games");

// 1. Average rating by game
db.reviews.aggregate([
  {
    $group: {
      _id: "$appid",
      average_rating: { $avg: "$rating" },
      review_count: { $sum: 1 }
    }
  },
  {
    $sort: {
      average_rating: -1,
      review_count: -1
    }
  },
  {
    $limit: 10
  }
]);

// 2. Reviews joined with games
db.reviews.aggregate([
  {
    $lookup: {
      from: "games",
      localField: "appid",
      foreignField: "appid",
      as: "game"
    }
  },
  {
    $unwind: "$game"
  },
  {
    $project: {
      _id: 1,
      appid: 1,
      rating: 1,
      comment: 1,
      created_at: 1,
      game_name: "$game.name",
      game_price: "$game.price",
      game_release_date: "$game.release_date"
    }
  },
  {
    $limit: 10
  }
]);

// 3. Reviews joined with users and games
db.reviews.aggregate([
  {
    $lookup: {
      from: "games",
      localField: "appid",
      foreignField: "appid",
      as: "game"
    }
  },
  {
    $unwind: "$game"
  },
  {
    $lookup: {
      from: "users",
      localField: "user_id",
      foreignField: "_id",
      as: "user"
    }
  },
  {
    $unwind: "$user"
  },
{
  $project: {
    _id: 1,
    user_id: 1,
    appid: 1,
    rating: 1,
    comment: 1,
    created_at: 1,
    game_name: "$game.name",
    username: "$user.username",
    user_display_name: "$user.display_name"
  }
},
  {
    $limit: 10
  }
]);

// 4. Average rating by game with game details
db.reviews.aggregate([
  {
    $group: {
      _id: "$appid",
      average_rating: { $avg: "$rating" },
      review_count: { $sum: 1 }
    }
  },
  {
    $lookup: {
      from: "games",
      localField: "_id",
      foreignField: "appid",
      as: "game"
    }
  },
  {
    $unwind: "$game"
  },
  {
    $project: {
      _id: 0,
      appid: "$_id",
      game_name: "$game.name",
      average_rating: { $round: ["$average_rating", 2] },
      review_count: 1,
      price: "$game.price",
      release_date: "$game.release_date"
    }
  },
  {
    $sort: {
      average_rating: -1,
      review_count: -1
    }
  },
  {
    $limit: 10
  }
]);

// 5. Number of games by genre id
db.games.aggregate([
  {
    $unwind: "$genre_ids"
  },
  {
    $group: {
      _id: "$genre_ids",
      game_count: { $sum: 1 }
    }
  },
  {
    $lookup: {
      from: "genres",
      localField: "_id",
      foreignField: "_id",
      as: "genre"
    }
  },
  {
    $unwind: "$genre"
  },
  {
    $project: {
      _id: 0,
      genre_id: "$_id",
      genre_name: "$genre.name",
      game_count: 1
    }
  },
  {
    $sort: {
      game_count: -1
    }
  },
  {
    $limit: 10
  }
]);
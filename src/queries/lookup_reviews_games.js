db.reviews.aggregate([
  {
    $lookup: {
      from: "games",
      localField: "appid",
      foreignField: "appid",
      as: "game_info"
    }
  },
  { $unwind: "$game_info" },
  {
    $project: {
      user_id: 1,
      rating: 1,
      game_name: "$game_info.name"
    }
  }
])
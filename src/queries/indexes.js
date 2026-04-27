db.games.createIndex({ appid: 1 })
db.games.createIndex({ name: 1 })
db.reviews.createIndex({ appid: 1 })
db.reviews.createIndex({ user_id: 1 })
// CREATE
db.reviews.insertOne({
  _id: "review_test_001",
  user_id: "test_user",
  appid: 10,
  rating: 8,
  comment: "Test review"
})

// READ
db.reviews.find({ _id: "review_test_001" })

// UPDATE
db.reviews.updateOne(
  { _id: "review_test_001" },
  { $set: { rating: 9 } }
)

// DELETE
db.reviews.deleteOne({ _id: "review_test_001" })
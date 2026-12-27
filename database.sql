CREATE TABLE "user_answers"
(
  user_id int PRIMARY KEY,
  shift text,
  counter_amo int,
  counter_tg int,
  date text,
  FOREIGN KEY (user_id)
  REFERENCES users(user_id)
)
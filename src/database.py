import os
import sqlite3

import dotenv
import pendulum

from contextlib import closing

dotenv.load_dotenv()

DATABASE = os.getenv("DB_PATH")


def user_init(user_id, user_language, user_timezone):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            conn.execute(
                "INSERT INTO users (user_id, language, timezone) "
                "VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET "
                "language = excluded.language, "
                "timezone = excluded.timezone",
                (user_id, user_language, user_timezone),
            )


def update_user_timezone(user_id, user_timezone):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            conn.execute(
                "UPDATE users SET timezone = ? WHERE user_id = ?",
                (user_timezone, user_id),
            )


def update_user_language(user_id, user_language):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            conn.execute(
                "UPDATE users SET language = ? WHERE user_id = ?",
                (user_language, user_id),
            )


def insert_summary_data(user_id, shift, message_counter_1, message_counter_2):
    day = pendulum.now("UTC").format("YYYY-MM-DD HH:mm:ss")

    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            conn.execute(
                "INSERT INTO class (user_id, shift, counter_amo, counter_tg, date) VALUES (?, ?, ?, ?, ?)",
                (user_id, shift, message_counter_1, message_counter_2, day),
            )


def read_summery_data(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            res = conn.execute(
                "SELECT date, shift, counter_amo, counter_tg FROM class WHERE user_id = ?",
                (user_id,),
            ).fetchall()

    if not res:
        return None
    else:
        return res


def read_user_language(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            res = conn.execute(
                "SELECT language FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()

    if res is None:
        return None
    else:
        return res[0]


def read_user_timezone(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            res = conn.execute(
                "SELECT timezone FROM users WHERE user_id = ?", (user_id,)
            ).fetchone()
    if res is None:
        return None
    else:
        return res[0]

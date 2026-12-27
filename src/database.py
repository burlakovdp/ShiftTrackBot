import os
import sqlite3
from contextlib import closing

import dotenv

dotenv.load_dotenv()

DATABASE = os.getenv("DB_PATH")


def user_init(user_id, user_language, user_timezone):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute(
            "INSERT INTO users (user_id, language, timezone) "
            "VALUES (?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET "
            "language = excluded.language, "
            "timezone = excluded.timezone",
            (user_id, user_language, user_timezone),
        )


def update_user_timezone(user_id, user_timezone):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute(
            "UPDATE users SET timezone = ? WHERE user_id = ?",
            (user_timezone, user_id),
        )


def update_user_language(user_id, user_language):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute(
            "UPDATE users SET language = ? WHERE user_id = ?",
            (user_language, user_id),
        )


def insert_summary_data(
    user_id, shift_date, shift, message_counter_1, message_counter_2
):
    with closing(sqlite3.connect(DATABASE)) as conn:
        with conn:
            conn.execute(
                "INSERT INTO summary (user_id, shift, counter_amo, counter_tg, date) VALUES (?, ?, ?, ?, ?)",
                (user_id, shift, message_counter_1, message_counter_2, shift_date),
            )


def read_summery_data(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        res = conn.execute(
            "SELECT date, shift, counter_amo, counter_tg FROM summary WHERE user_id = ? ORDER BY date",
            (user_id,),
        ).fetchall()

    if not res:
        return None
    else:
        return res


def read_user_language(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        res = conn.execute(
            "SELECT language FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()

    if res is None:
        return None
    else:
        return res[0]


def read_user_timezone(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        res = conn.execute(
            "SELECT timezone FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    if res is None:
        return None
    else:
        return res[0]


def save_user_stack(user_id, user_stack):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute(
            "INSERT INTO user_stack (user_id, stack) "
            "VALUES (?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET "
            "stack = excluded.stack",
            (user_id, user_stack),
        )


def save_user_answers(user_id, shift, counter_amo, counter_tg, date):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        conn.execute(
            "INSERT INTO user_answers (user_id, shift, counter_amo, counter_tg, date) "
            "VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET "
            "shift = excluded.shift,"
            "counter_amo = excluded.counter_amo,"
            "counter_tg = excluded.counter_tg,"
            "date = excluded.date",
            (user_id, shift, counter_amo, counter_tg, date),
        )


def read_user_answers(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        res = conn.execute(
            "SELECT shift, counter_amo, counter_tg, date "
            "FROM user_answers "
            "WHERE user_id = ? ",
            (user_id,),
        ).fetchall()
    if not res:
        return None
    else:
        return res[0]


def read_user_stack(user_id):
    with closing(sqlite3.connect(DATABASE)) as conn, conn:
        res = conn.execute(
            "SELECT stack FROM user_stack WHERE user_id = ? ",
            (user_id,),
        ).fetchone()
    if not res:
        return None
    else:
        return res[0]

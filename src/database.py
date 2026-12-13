import os
import sqlite3

import dotenv
import pendulum

dotenv.load_dotenv()

DATABASE = os.getenv('DB_PATH')

def user_init(user_id, user_language, user_timezone):
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("INSERT INTO users (user_id, language, timezone) "
                "VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET "
                "language = excluded.language, "
                "timezone = excluded.timezone",
                (user_id, user_language, user_timezone),)
    conn.commit()
    conn.close()

def update_user_timezone(user_id, user_timezone):
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("UPDATE users SET timezone = ? WHERE user_id = ?", (user_timezone, user_id))
    conn.commit()
    conn.close()

def update_user_language(user_id, user_language):
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("UPDATE users SET language = ? WHERE user_id = ?", (user_language, user_id))
    conn.commit()
    conn.close()

def insert_summary_data(user_id, shift, message_counter_1, message_counter_2):
    day = pendulum.now("UTC").format("YYYY-MM-DD HH:mm:ss")

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("INSERT INTO class (user_id, shift, counter_amo, counter_tg, date) VALUES (?, ?, ?, ?, ?)",
                (user_id, shift, message_counter_1, message_counter_2, day))
    conn.commit()
    conn.close()

# def read_user_id(user_id):
#     conn = sqlite3.connect(DATABASE)
#     cur = conn.cursor()
#     cur.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
#     res = cur.fetchall()
#     conn.close()
#     if not res:
#         return None
#     else:
#         return res

def read_summery_data(user_id):
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("SELECT date, shift, counter_amo, counter_tg "
                "FROM class"
                " WHERE user_id = ?", (user_id,))
    res = cur.fetchall()
    conn.close()
    if not res:
        return None
    else:
        return res

def read_user_language(user_id):
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("SELECT language "
                "FROM users"
                " WHERE user_id = ?", (user_id,))
    res = cur.fetchone()
    conn.close()
    if res is None:
        return None
    else:
        return res[0]

def read_user_timezone(user_id):
    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()
    cur.execute("SELECT timezone "
                "FROM users"
                " WHERE user_id = ?", (user_id,))
    res = cur.fetchone()
    conn.close()
    if res is None:
        return None
    else:
        return res[0]






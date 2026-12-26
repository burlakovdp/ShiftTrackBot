import json
import os

import dotenv
import requests

dotenv.load_dotenv()


def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)
    return None


def input_user_tz_checker(user_input, all_languages):
    for language in all_languages:
        try:
            r = requests.get(
                os.getenv("GEOCODING_URL"),
                params={"name": user_input, "count": 1, "language": language},
                timeout=5,
            )
            r.raise_for_status()
            tz = r.json()["results"][0]["timezone"]
            return tz
        except (requests.RequestException, KeyError, IndexError):
            continue
    return False


def input_digits_checker(user_input, allowed_digits):
    try:
        if user_input.isdigit():
            user_input = int(user_input)
            if allowed_digits[0] <= user_input <= allowed_digits[1]:
                return True
            else:
                return False
    except:
        return False


def calendar_title_translator(language, cal_title):
    if language == "en":
        return cal_title
    else:
        if cal_title == "Select year":
            return "Выбери год"
        elif cal_title == "Select month":
            return "Выбери месяц"
        else:
            return "Выбери день"

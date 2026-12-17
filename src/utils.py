import os

import dotenv
import pendulum
import requests
import re
import json

from telebot import types

#from src.managers import storage, StorageManager


dotenv.load_dotenv()

def load_json(file_path):
    with open(file_path, 'r', encoding="utf-8") as file:
        return json.load(file)
    return None

def button_creator(user):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    layout = storage.get_buttons_names(user.get_stage(), user.language)
    buttons = [button for button in layout]
    return markup.add(*buttons)

def message_writer(user):
    res = storage.get_message(user.get_stage(), user.language)
    if res is None:
        return ''
    return res

def check_writer(user_stage, user_lang, user_name, user_shift, counter_amo, counter_tg):
    template = storage.get_message(user_stage, user_lang)
    return template.format(username=user_name, shift=user_shift, amo=counter_amo, tg=counter_tg)

def tz_change_writer(user_stage, user_lang, user_tz):
    template = storage.get_message(user_stage, user_lang)
    return template.format(timezone=user_tz, utc='UTC'+pendulum.now(user_tz).format('Z'))

def introduction_check_writer(user_stage, user_lang, user_tz):
    template = storage.get_message(user_stage, user_lang)
    id_language = user_lang + '_button'
    return template.format(user_language=storage.get_button_name(user_lang, id_language), timezone=user_tz, utc='UTC'+pendulum.now(user_tz).format('Z'))

def safe_get(chat_data, user_id, func):
    try:
        return func(chat_data.get(user_id))
    except:
        return None

#TODO Переписать три функции в одну, так как они повторяют друг друга
def stage_manager(user, user_input, handler_stage, mode='buttons'):
    try:
        user_lang = user.language
        user_stage = user.get_stage()
    except AttributeError:
        return False
    #print(user_input, user_stage, handler_stage, user_lang, mode)
    if mode == 'buttons':
        try:
            user_button_id = storage.get_button_id(user_input, user_lang)
            next_user_stage = storage.get_transition_stage(user_stage, user_button_id)
        except:
            return False
        if (next_user_stage == handler_stage) and (next_user_stage is not None):
            return True
        return False
    elif mode == 'input':
        try:
            next_user_stage = storage.get_transition_stage(user_stage, 'input')
            if (next_user_stage == handler_stage) and (next_user_stage is not None):
                return True
        except:
            return False
    else:
        return False

def back_manager(user_stage, user_input, user_lang):
    try:
        stage_buttons = storage.get_buttons_ids(user_stage)
        user_button_id = storage.get_button_id(user_input, user_lang)
    except:
        return False
    if user_button_id == 'back' and  user_button_id in stage_buttons:
        return True
    return False

def back_to_menu_manager(user_stage, user_input, user_lang):
    try:
        stage_buttons = storage.get_buttons_ids(user_stage)
        user_button_id = storage.get_button_id(user_input, user_lang)
    except:
        return False
    if user_button_id == 'main_menu' and  user_button_id  in stage_buttons:
        return True
    return False

def begin_from_start(user, user_input):
    try:
        user_stage = user.get_stage()
        user_lang = user.language
        stage_buttons = storage.get_buttons_ids(user_stage)
        user_button_id = storage.get_button_id(user_input, user_lang)
    except:
        return False
    if user_button_id == 'begin_from_start' and user_button_id in stage_buttons:
        return True
    print('ICI')
    return False

def language_change(user_input, user_lang):
    user_button_id = storage.get_button_id(user_input, user_lang)
    if user_button_id == 'en_button':
        return 'en'
    else:
        return 'ru'

def data_transformer(data, user_lang, user_timezone):
    res = []
    counter = 1
    for e in data[::-1]:
        utc_time = pendulum.parse(e[0])
        paris_date = utc_time.in_tz(user_timezone).format('DD/MM/YYYY')
        day = pendulum.from_format(paris_date, 'DD/MM/YYYY').format('dddd', locale=user_lang).title()
        shift = re.sub(r'[^a-zA-Zа-яА-ЯёЁ]', '', storage.get_button_name(user_lang, e[1]))
        res.append((counter, paris_date, day, shift, e[2], e[3]))
        counter += 1
    return res

def input_user_tz_checker(user_input):
    for language in config.all_languages:
        try:
            r = requests.get(
                os.getenv('GEOCODING_URL'),
                params={"name": user_input, "count": 1, "language": language},
                timeout=5)
            r.raise_for_status()
            tz = r.json()["results"][0]["timezone"]
            return tz
        except (requests.RequestException, KeyError, IndexError):
            continue
    return False

def input_digits_checker(user_input):
    allowed_digits = StorageManager.get_buttons_range()
    try:
        if user_input.isdigit():
            user_input = int(user_input)
            if allowed_digits[0] <= user_input <= allowed_digits[1]:
                return True
            else:
                return False
    except:
        return False
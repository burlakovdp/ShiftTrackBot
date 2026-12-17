import inspect
import json

from telebot import types
from src import utils as u

from src import database
from src.stack import Stack

class StorageManager:
    buttons_range = [0, 100]

    def __init__(self):
        self.buttons = {
            'en': {
                'make_note': '📝 Add note',
                'resume': '📊 Summary',
                'approve': '✅ Yes',
                'back': '⬅️ Back',
                'main_menu': '🏠 Main menu',
                'settings': '⚙️ Settings',
                'lang_change': '🌐 Change language',
                'tz_change': '🕒 Change timezone',
                'ru_button': '🇷🇺 Русский',
                'en_button': '🇬🇧 English',
                'morning': '🌅 Morning',
                'day': '☀️ Day',
                'evening': '🌇 Evening',
                'night': '🌙 Night',
                'begin_from_start': '🔄 Start over'
            },
            'ru': {
                'make_note': '📝 Сделать запись',
                'resume': '📊 Сводка',
                'approve': '✅ Да',
                'back': '⬅️ Назад',
                'main_menu': '🏠 Главное меню',
                'settings': '⚙️ Настройки',
                'lang_change': '🌐 Смена языка',
                'tz_change': '🕒 Часовой пояс',
                'ru_button': '🇷🇺 Русский',
                'en_button': '🇬🇧 English',
                'morning': '🌅 Утро',
                'day': '☀️ День',
                'evening': '🌇 Вечер',
                'night': '🌙 Ночь',
                'begin_from_start': '🔄 Начать с начала'
            }
        }

        self.message = {
            'en': {
                'introduction_select_language_stage': '👋 Welcome! First, choose your preferred language:',
                'introduction_select_timezone_stage': '🏙️ Great! Which city are you in? Type its name so I can set your timezone:',
                'introduction_check_stage': '👀 Let’s double-check — does everything look right?',
                'introduction_check_stage_info': (
                    '🌐 Language: {user_language}\n\n'
                    '🕒 Timezone: {timezone} ({utc})'
                ),
                'introduction_confirming_stage': '🎉 All set! Your profile is ready.',
                'menu_stage': '🧭 What would you like to do?',
                'resume_stage': '📊 Here is your summary:',
                'shift_stage': '🕒 Choose your shift:',
                'counter_stage_1': '💬 How many messages did you handle in Amo?',
                'counter_stage_2': '✈️ And how many in Telegram chat?',
                'counter_stage_error': "😅 Oops, I didn't catch that. Please enter a number between 0 and 100!",
                'check_stage': '👀 Let’s double-check — does everything look right?',
                'approve_stage': '🎉 Awesome! Your data has been saved.',
                'settings_stage': '⚙️ Here are your settings:',
                'language_choose_stage': '🌐 Which language do you prefer?',
                'language_change_stage': '✅ Done! Language updated.',
                'tz_input_stage': '🏙️ Which city are you in? Type its name:',
                'tz_change_stage_validation': '✅ Done! Timezone set to {timezone} ({utc}).',
                'tz_change_stage_error': '🤔 Hmm, I couldn’t find that city. Try entering it again or pick a larger city nearby!',
                'wrong_input_stage': '🤔 Hmm, I didn’t quite get that. Could you try entering it again?',
                'wrong_input_stage_no_start': '👋 Looks like we haven’t started yet! Type /start to begin.',
                'check_stage_info': (
                    '👤 User: @{username}\n\n'
                    '🕒 Shift: {shift}\n\n'
                    '💬 Amo: {amo}\n\n'
                    '✈️ Telegram: {tg}'
                )
            },
            'ru': {
                'introduction_select_language_stage': '👋 Привет! Для начала выбери удобный язык:',
                'introduction_select_timezone_stage': '🏙️ Отлично! Из какого ты города? Напиши его название, чтобы я настроил часовой пояс:',
                'introduction_check_stage': '👀 Давай проверим — всё верно?',
                'introduction_check_stage_info': (
                    '🌐 Язык: {user_language}\n\n'
                    '🕒 Часовой пояс: {timezone} ({utc})'
                ),
                'introduction_confirming_stage': '🎉 Всё готово! Профиль настроен.',
                'menu_stage': '🧭 Выбери нужное действие:',
                'resume_stage': '📊 Вот твоя сводка:',
                'shift_stage': '🕒 Укажи смену:',
                'counter_stage_1': '💬 Сколько сообщений было в Amo?',
                'counter_stage_2': '✈️ А сколько сообщений в Telegram-чате?',
                'counter_stage_error': '😅 Ой, я не совсем понял это число. Введи, пожалуйста, число от 0 до 100!',
                'check_stage': '👀 Давай проверим — всё верно?',
                'approve_stage': '🎉 Супер! Данные успешно сохранены.',
                'settings_stage': '⚙️ Вот твои настройки:',
                'language_choose_stage': '🌐 Какой язык тебе удобнее?',
                'language_change_stage': '✅ Готово! Язык изменён.',
                'tz_input_stage': '🏙️ Из какого ты города? Напиши его название:',
                'tz_change_stage_validation': '✅ Готово! Часовой пояс установлен: {timezone} ({utc}).',
                'tz_change_stage_error': '🤔 Хм, не удалось найти такой город. Попробуй ввести ещё раз или укажи ближайший крупный город!',
                'wrong_input_stage': '🤔 Хм, кажется, что-то пошло не так. Попробуй ввести ещё раз!',
                'wrong_input_stage_no_start': '👋 Похоже, мы ещё не начали! Напиши /start, чтобы запустить бота.',
                'check_stage_info': (
                    '👤 Пользователь: @{username}\n\n'
                    '🕒 Смена: {shift}\n\n'
                    '💬 Amo: {amo}\n\n'
                    '✈️ Telegram: {tg}'
                ),
            }
        }

        self.stage = {
            'introduction_select_language_stage':{
                'buttons': ['ru_button', 'en_button'],
                'transition': {
                    'ru_button': 'introduction_select_timezone_stage',
                    'en_button': 'introduction_select_timezone_stage'
                },
                'message': 'introduction_select_language_stage'
            },
            'introduction_select_timezone_stage':{
                'transition': {
                    'input': 'introduction_check_stage'
                }
            },
            'introduction_check_stage':{
                'buttons': ['approve', 'begin_from_start'],
                'transition': {
                    'approve': 'introduction_confirming_stage',
                    'begin_from_start': 'introduction_select_language_stage'
                }
            },
            'introduction_confirming_stage':{
                'message': 'introduction_confirming_stage'
            },
            'menu_stage': {
                'buttons': ['make_note', 'resume', 'settings'],
                'transition': {
                    'make_note': 'shift_stage',
                    'resume': 'resume_stage',
                    'settings': 'settings_stage'
                },
                'message': 'menu_stage'
            },
            'resume_stage': {
                'message': 'resume_stage'
            },
            'settings_stage': {
                'buttons': ['lang_change', 'tz_change', 'back'],
                'transition': {
                    'lang_change': 'language_choose_stage',
                    'tz_change': 'tz_input_stage'
                },
                'message': 'settings_stage'
            },
            'tz_input_stage':{
                'buttons': ['back'],
                'message': 'tz_input_stage',
                'transition': {
                    'input': 'tz_change_stage'
                }
            },
            'tz_change_stage':{
                'buttons': None,
                'message': 'tz_change_stage',
            },
            'language_choose_stage': {
                'buttons': ['ru_button', 'en_button', 'back'],
                'transition': {
                    'ru_button': 'language_change_stage',
                    'en_button': 'language_change_stage'
                },
                'message': 'language_choose_stage'
            },
            'language_change_stage':{
                'buttons': None,
                'message': 'language_change_stage'
            },
            'shift_stage': {
                'buttons': ['morning', 'day', 'evening', 'night', 'back', 'main_menu'],
                'transition' : {
                    'morning': 'counter_stage_1',
                    'day': 'counter_stage_1',
                    'evening': 'counter_stage_1',
                    'night': 'counter_stage_1',
                    'back': 'menu_stage'
                },
                'message': 'shift_stage'
            },
            'counter_stage_1': {
                'buttons': ['back', 'main_menu'],
                'transition': {
                    'input': 'counter_stage_2',
                    'back': 'shift_stage',
                },
                'message': 'counter_stage_1'
            },
            'counter_stage_2': {
                'buttons': ['back', 'main_menu'],
                'transition': {
                    'input': 'check_stage',
                    'back': 'counter_stage_1'
                },
                'message': 'counter_stage_2'
            },
            'check_stage': {
                'buttons': ['back','main_menu', 'approve'],
                'transition' : {
                    'approve': 'approve_stage'
                },
                'message': 'check_stage'
            },
            'approve_stage' : {
                'buttons': None,
                'message': 'approve_stage'
            }
        }

        self.pdf_assets = {
            'en': {
                'head': ('#', 'Date', 'Day', 'Shift', 'Amo', 'Telegram chat'),
                'title': 'Summary'
            },
            'ru': {
                'head': ('#', 'Дата', 'День', 'Смена', 'Амо', 'Telegram-чат'),
                'title': 'Сводка'
            }
        }

    def get_message(self, user_stage, user_lang):
        return self.message[user_lang][user_stage]

    def get_buttons_names(self, user_stage, user_lang):
        stage_buttons_id = self.stage[user_stage]['buttons']
        all_buttons = self.buttons[user_lang]
        try:
            res = []
            for id_button in stage_buttons_id:
                if id_button in all_buttons:
                    res.append(all_buttons[id_button])
            return res
        except:
            return None

    def get_button_name(self, user_lang, button_id):
        return self.buttons[user_lang].get(button_id)

    def get_buttons_ids(self, user_stage):
        return self.stage[user_stage]['buttons']

    def get_button_id(self, user_input, user_lang):
        buttons_ids = self.buttons[user_lang]
        res = None
        for button_id in buttons_ids:
            if user_input == self.buttons[user_lang][button_id]:
                res = button_id
        return res

    def get_transition_stage(self, user_stage, user_button_id):
        return self.stage[user_stage]['transition'][user_button_id]

    @staticmethod
    def get_buttons_range():
        return StorageManager.buttons_range

    def get_pdf_head(self, language):
        return self.pdf_assets[language]['head']

    def get_pdf_title(self, language):
        return self.pdf_assets[language]['title']

class BotConfig:
    def __init__(self):
        self.default_language = 'en'
        self.default_timezone = 'Europe/Paris'
        self.all_languages = ['ru', 'en']
        self.amount_of_messages = (0, 100)
        self.pdf_assets_path = 'assets/locales/pdf_assets.json'
        self.stage_messages_path = 'assets/locales/stage_messages.json'
        self.console_messages_path = 'assets/locales/console_messages.json'
        self.stage_buttons_path = 'assets/locales/stage_buttons.json'

class StateMachine:
    def __init__(self):
        pass

class Stage:
    all_buttons = {}

    def __init__(self, bot_config):
        self.config = bot_config

    @classmethod
    def setup(cls, config):
        cls.all_buttons = u.load_json(config.stage_buttons_path)

    @classmethod
    def button_creator(cls, user_language):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        button_names = cls.get_buttons_names(user_language)
        return markup.add(*button_names)

    @classmethod
    def get_buttons_names(cls, user_language):
        stage_buttons_id = cls.buttons
        all_buttons = cls.all_buttons[user_language]
        res = []
        for id_button in stage_buttons_id:
            if id_button in all_buttons:
                res.append(all_buttons[id_button])
        return res

class IntroductionSelectLanguage(Stage):
    buttons = ['ru_button', 'en_button']
    transition = {
        'ru_button': 'introduction_select_timezone_stage',
        'en_button': 'introduction_select_timezone_stage'
    }
    message = ['introduction_select_language_stage']

class IntroductionSelectTimezone(Stage):
    buttons = ['ru_button', 'en_button']
    transition = {
        'input': 'introduction_check_stage'
    }
    message = ['introduction_select_timezone_stage']


class IntroductionCheck(Stage):
    buttons = ['approve', 'begin_from_start']
    transition = {
        'approve': 'introduction_confirming_stage',
        'begin_from_start': 'introduction_select_language_stage'
    }
    message = ['introduction_check_stage']

class IntroductionConfirming(Stage):
    message = ['introduction_confirming_stage']

class Menu(Stage):
    buttons = ['make_note', 'resume', 'settings']
    transition = {
        'make_note': 'shift_stage',
        'resume': 'resume_stage',
        'settings': 'settings_stage'
    }
    message = ['menu_stage']

# class UserManager:
#     default_language = 'en'
#     all_languages = ['ru', 'en']
#     default_timezone = 'Europe/Paris'
#
#     def __init__(self):
#         self.user_id = None
#         self.data = {}
#         self.stages = Stack()
#
#     def add_user_id(self, id):
#         self.user_id = id
#
#     def add_data(self, key, data):
#         self.data[key] = data
#
#     def get_data(self, key):
#         return self.data[key]
#
#     @staticmethod
#     def get_default_timezone():
#         return UserManager.default_timezone
#
#     @staticmethod
#     def get_default_language():
#         return UserManager.default_language
#
#     @staticmethod
#     def get_all_languages():
#         return UserManager.all_languages
#
#     def get_language(self):
#         try:
#             return self.data['language']
#         except:
#             return self.get_default_language()
#
#     def get_user_id(self):
#         return self.user_id
#
#     def push_stage(self, stage):
#         self.stages.push(stage)
#
#     def pop_stage(self):
#         return self.stages.pop()
#
#     def get_stage(self):
#         try:
#             return self.stages.top()
#         except:
#             return None
#
#     def get_size_stage(self):
#         return self.stages.size()
#
#     def stage_is_empty(self):
#         return self.stages.is_empty()
#
#     def print_stage(self):
#         print(self.get_stage())

class User:
    def __init__(self):
        self.id = None
        self.stage = Stack()
        self.language = None
        self.timezone = None
        self.answers = {}

    def add_answer(self, key, answer):
        self.answers[key] = answer

    def push_stage(self, stage):
        self.stage.push(stage)

    def get_stage(self):
        return self.stage.top()

    def set_to_stage(self, target_stage):
        self.stage.clear()
        self.push_stage(target_stage)

    def pop_stage(self):
        return self.stages.pop()

class UserFabric:
    def __init__(self, bot_config):
        self.bot_config = bot_config

    def create_new_user(self, user_id):
        user = User()
        user.id = user_id
        user_language = database.read_user_language(user.id)
        user_timezone = database.read_user_timezone(user.id)
        if user_language is None or user_timezone is None:
            user.language = self.bot_config.default_language
            user.timezone = self.bot_config.default_timezone
            user.push_stage(IntroductionSelectLanguage)
        else:
            user.language = user_language
            user.timezone = user_timezone
            user.push_stage(Menu)
        return user

class UserStorage:
    def __init__(self, user_fabric):
        self.storage = {}
        self.user_fabric = user_fabric

    def add_user(self, user_id, user):
        self.storage[user_id] = user

    def get_or_create_user(self, user_id):
        user = self.storage.get(user_id)
        if user is None:
            self.add_user(user_id, self.user_fabric.create_new_user(user_id))
            return self.storage.get(user_id)
        else:
            return user

    def get_user(self, user_id):
        return self.storage.get(user_id)

class MessageBuilder:
    def __init__(self, bot_config):
        self.config = bot_config
        self.pdf_assets = u.load_json(self.config.pdf_assets_path)
        self.stage_messages = u.load_json(self.config.stage_messages_path)
        self.console_messages = u.load_json(self.config.console_messages_path)

    def build_stage_message(self, user):
        try:
            return self.stage_messages.get(user.language).get('stage_messages').get('menu_stage')
        except AttributeError:
            #current_func = inspect.currentframe().f_code.co_name
            #self.console_alert('AE', current_func)
            return None

    def build_stage_error(self, code_error, language):
        try:
            return self.stage_messages.get(language).get('error_messages').get(code_error)
        except AttributeError:
            return self.stage_messages.get(language).get('error_messages').get('unknown_error')

    def console_alert(self, code_error, place):
        template = self.console_messages.get('alerts').get(code_error)
        print(template.fotmat(place=place, code_error=code_error))

storage = StorageManager()
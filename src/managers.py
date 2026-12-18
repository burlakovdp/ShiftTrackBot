import inspect
import json

from telebot import types
from src import utils as u

from src import database
from src.stack import Stack

class StorageManager:
    buttons_range = [0, 100]

    def __init__(self):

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

    def entrance(self, user, stage, user_input, st, mode='buttons'):
        try:
            user_lang = user.language
            user_stage = st.get_object(user.get_stage())
            #print(user_lang, user_stage)
        except AttributeError:
            return False
        if mode == 'buttons':
            try:
                print('0')
                user_button_id = user_stage.get_button_id(user_input, user_lang)
                print('1')
                next_user_stage = user_stage.get_transition_stage(user_button_id)
                print(user_button_id, next_user_stage, stage.name)
                if (next_user_stage == stage.name) and (next_user_stage is not None):
                    return True
            except:
                return False
        elif mode == 'input':
            try:
                next_user_stage = user_stage.get_transition_stage('input')
                if (next_user_stage == stage.name) and (next_user_stage is not None):
                    return True
            except:
                return False
        else:
            return False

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

    @classmethod
    def get_button_name(cls, user_language, button_id):
        return cls.all_buttons[user_language].get(button_id)

    @classmethod
    def get_buttons_ids(cls):
        return cls.buttons

    @classmethod
    def get_button_id(cls, user_input, user_language):
        res = None
        for button_id in cls.buttons:
            if user_input == cls.all_buttons[user_language][button_id]:
                res = button_id
        return res

    @classmethod
    def language_change(cls, user_input, user_lang):
        user_button_id = cls.get_button_id(user_input, user_lang)
        if user_button_id == 'en_button':
            return 'en'
        else:
            return 'ru'

    @classmethod
    def get_transition_stage(cls, user_button_id):
        return cls.transition[user_button_id]

class IntroductionSelectLanguage(Stage):
    name = 'introduction_select_language_stage'
    buttons = ['ru_button', 'en_button']
    transition = {
        'ru_button': 'introduction_select_timezone_stage',
        'en_button': 'introduction_select_timezone_stage'
    }
    message = ['introduction_select_language_stage']

class BeginFromStart(Stage):
    name = 'begin_from_start'

class IntroductionSelectTimezone(Stage):
    name = 'introduction_select_timezone_stage'
    buttons = ['ru_button', 'en_button']
    transition = {
        'input': 'introduction_check_stage'
    }
    message = ['introduction_select_timezone_stage']


class IntroductionCheck(Stage):
    name = 'introduction_check_stage'
    buttons = ['approve', 'begin_from_start']
    transition = {
        'approve': 'introduction_confirming_stage',
        'begin_from_start': 'begin_from_start'
    }
    message = ['introduction_check_stage']

class IntroductionConfirming(Stage):
    name = 'introduction_confirming_stage'
    message = ['introduction_confirming_stage']

class Menu(Stage):
    name = 'menu_stage'
    buttons = ['make_note', 'resume', 'settings']
    transition = {
        'make_note': 'shift_stage',
        'resume': 'resume_stage',
        'settings': 'settings_stage'
    }
    message = ['menu_stage']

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
            user.push_stage('introduction_select_language_stage')
        else:
            user.language = user_language
            user.timezone = user_timezone
            user.push_stage('menu_stage')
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

class StageStorage:
    def __init__(self, bot_config):
        self.storage = {}
        self.config = bot_config

    def setup(self):
        for cls in Stage.__subclasses__():
            self.storage[cls.name] = cls(self.config)

    def get_object(self, stage_name):
        return self.storage.get(stage_name)


class MessageBuilder:
    def __init__(self, bot_config):
        self.config = bot_config
        self.pdf_assets = u.load_json(self.config.pdf_assets_path)
        self.stage_messages = u.load_json(self.config.stage_messages_path)
        self.console_messages = u.load_json(self.config.console_messages_path)

    def build_stage_message(self, user):
        try:
            return self.stage_messages.get(user.language).get('stage_messages').get(user.get_stage())
        except AttributeError:
            return self.stage_messages.get(language).get('error_messages').get('unknown_error')

    def build_stage_error(self, code_error, language):
        try:
            return self.stage_messages.get(language).get('error_messages').get(code_error)
        except AttributeError:
            return self.stage_messages.get(language).get('error_messages').get('unknown_error')

    def build_verification_message(self, code_verification, language, data):
        try:
            return self.stage_messages.get(language).get('verification_messages').get(code_verification).format_map(data)
        except AttributeError:
            return self.stage_messages.get(language).get('error_messages').get('unknown_error')

    def console_alert(self, code_error, place):
        template = self.console_messages.get('alerts').get(code_error)
        #print(template.fotmat(place=place, code_error=code_error))
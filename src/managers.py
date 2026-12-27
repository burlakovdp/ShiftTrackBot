import re

import pendulum
from telebot import types
from telebot.apihelper import ApiTelegramException
from telegram_bot_calendar import LSTEP, DetailedTelegramCalendar

from src import database
from src import utils as u
from src.stack import Stack


class BotConfig:
    def __init__(self):
        self.default_language = "en"
        self.default_timezone = "Europe/Paris"
        self.all_languages = ["ru", "en"]
        self.amount_of_messages = (0, 100)
        self.pdf_assets_path = "assets/locales/pdf_assets.json"
        self.stage_messages_path = "assets/locales/stage_messages.json"
        self.console_messages_path = "assets/locales/console_messages.json"
        self.stage_buttons_path = "assets/locales/stage_buttons.json"


class StateMachine:
    def __init__(self):
        pass

    def entrance(self, user, stage, user_input, stage_storage, mode="buttons"):
        try:
            user_lang = user.language
            user_stage = stage_storage.get_object(user.get_stage())
        except AttributeError:
            return False
        if mode == "buttons":
            try:
                user_button_id = user_stage.get_button_id(user_input, user_lang)
                next_user_stage = user_stage.get_transition_stage(user_button_id)
                if (next_user_stage == stage.name) and (next_user_stage is not None):
                    return True
            except:
                return False
        elif mode == "input":
            try:
                next_user_stage = user_stage.get_transition_stage("input")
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
    def setup(cls, conf):
        cls.all_buttons = u.load_json(conf.stage_buttons_path)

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
        for button_id in cls.all_buttons[user_language]:
            if user_input == cls.all_buttons[user_language][button_id]:
                res = button_id
        return res

    @classmethod
    def language_change(cls, user_input, user_lang):
        user_button_id = cls.get_button_id(user_input, user_lang)
        if user_button_id == "en_button":
            return "en"
        else:
            return "ru"

    @classmethod
    def get_transition_stage(cls, user_button_id):
        return cls.transition[user_button_id]

    @classmethod
    def specific_build(cls, user, calendar, bot):
        pass


class IntroductionSelectLanguage(Stage):
    name = "introduction_select_language_stage"
    buttons = ["ru_button", "en_button"]
    transition = {
        "ru_button": "introduction_select_timezone_stage",
        "en_button": "introduction_select_timezone_stage",
    }
    message = ["introduction_select_language_stage"]


class BeginFromStart(Stage):
    name = "begin_from_start"


class IntroductionSelectTimezone(Stage):
    name = "introduction_select_timezone_stage"
    buttons = ["ru_button", "en_button"]
    transition = {
        "input": "introduction_check_stage",
    }
    message = ["introduction_select_timezone_stage"]


class IntroductionCheck(Stage):
    name = "introduction_check_stage"
    buttons = ["approve", "begin_from_start"]
    transition = {
        "approve": "introduction_confirming_stage",
        "begin_from_start": "begin_from_start",
    }
    message = ["introduction_check_stage"]


class IntroductionConfirming(Stage):
    name = "introduction_confirming_stage"
    message = ["introduction_confirming_stage"]


class Menu(Stage):
    name = "menu_stage"
    buttons = ["make_note", "resume", "settings"]
    transition = {
        "make_note": "date_choose_stage",
        "resume": "resume_stage",
        "settings": "settings_stage",
    }
    message = ["menu_stage"]


class Resume(Stage):
    name = "resume_stage"
    message = ["resume_stage"]

    def data_transformer(self, data, user_lang):
        res = []
        counter = 1
        if data is None:
            return res
        for e in data:
            note_time = pendulum.parse(e[0]).format("DD/MM/YYYY")
            day = (
                pendulum.from_format(note_time, "DD/MM/YYYY")
                .format(
                    "dddd",
                    locale=user_lang,
                )
                .title()
            )
            shift = re.sub(
                r"[^a-zA-Zа-яА-ЯёЁ]",
                "",
                self.get_button_name(user_lang, e[1]),
            )
            res.append((counter, note_time, day, shift, e[2], e[3]))
            counter += 1
        return res


class SettingsStage(Stage):
    name = "settings_stage"
    buttons = ["lang_change", "tz_change", "back"]
    transition = {
        "lang_change": "language_choose_stage",
        "tz_change": "tz_input_stage",
        "back": "back",
    }
    message = ["settings_stage"]


class TzInput(Stage):
    name = "tz_input_stage"
    buttons = ["back"]
    transition = {
        "input": "tz_change_stage",
        "back": "back",
    }
    message = ["tz_input_stage"]


class TzChange(Stage):
    name = "tz_change_stage"
    message = ["tz_change_stage"]


class LanguageChoose(Stage):
    name = "language_choose_stage"
    buttons = ["ru_button", "en_button", "back"]
    transition = {
        "ru_button": "language_change_stage",
        "en_button": "language_change_stage",
        "back": "back",
    }
    message = ["language_choose_stage"]


class LanguageChange(Stage):
    name = "language_change_stage"
    message = ["language_change_stage"]


class DateChoose(Stage):
    name = "date_choose_stage"
    buttons = ["back", "main_menu"]
    message = ["date_choose_stage"]
    transition = {"back": "back", "main_menu": "back_to_menu"}

    @classmethod
    def specific_build(cls, user, calendar, bot):
        calendar.create_calendar(user, bot)


class Shift(Stage):
    name = "shift_stage"
    buttons = ["morning", "day", "evening", "night", "back", "main_menu"]
    transition = {
        "morning": "counter_stage_1",
        "day": "counter_stage_1",
        "evening": "counter_stage_1",
        "night": "counter_stage_1",
        "back": "back",
        "main_menu": "back_to_menu",
    }
    message = ["shift_stage"]


class Counter1(Stage):
    name = "counter_stage_1"
    buttons = ["back", "main_menu"]
    transition = {
        "input": "counter_stage_2",
        "back": "back",
        "main_menu": "back_to_menu",
    }
    message = ["counter_stage_1"]


class Counter2(Stage):
    name = "counter_stage_2"
    buttons = ["back", "main_menu"]
    transition = {
        "input": "check_stage",
        "back": "back",
        "main_menu": "back_to_menu",
    }
    message = ["counter_stage_2"]


class Check(Stage):
    name = "check_stage"
    buttons = ["back", "main_menu", "approve"]
    transition = {
        "approve": "approve_stage",
        "main_menu": "back_to_menu",
        "back": "back",
    }
    message = ["check_stage"]


class Approve(Stage):
    name = "approve_stage"
    message = ["approve_stage"]


class BackToMenu(Stage):
    name = "back_to_menu"


class Back(Stage):
    name = "back"


class User:
    def __init__(self):
        self.id = None
        self.stage = Stack()
        self.language = None
        self.timezone = None
        self.answers = {}
        self.shift_date = None
        self.register_status = False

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
        return self.stage.pop()

    def get_answer(self, key):
        return self.answers[key]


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
            user.push_stage("introduction_select_language_stage")
        else:
            user.language = user_language
            user.timezone = user_timezone
            user.register_status = True
            user.push_stage("menu_stage")
        return user

    def restore_user(self, user_id, user_answers, user_stages):
        user = User()
        user.id = user_id
        user_language = database.read_user_language(user.id)
        user_timezone = database.read_user_timezone(user.id)
        user.language = user_language
        user.timezone = user_timezone
        user.register_status = True
        user.answers = user_answers
        user.stage = user_stages
        return user

class UserStorage:
    def __init__(self, user_fabric):
        self.storage = {}
        self.user_fabric = user_fabric

    def add_user(self, user_id, user):
        self.storage[user_id] = user

    def get_or_create_user(self, user_id):
        user = self.get_user(user_id)
        if user is None or not user.register_status:
            self.add_user(user_id, self.user_fabric.create_new_user(user_id))
            return self.get_user(user_id)
        else:
            user.set_to_stage("menu_stage")
            return user

    def restore_user(self, user_id, user_answers, user_stages):
        self.add_user(
            user_id, self.user_fabric.restore_user(user_id, user_answers, user_stages)
        )
        print(self.storage)
        return self.get_user(user_id)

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


class Calendar:
    def __init__(self, bot_config):
        self.config = bot_config
        self.storage = {}

    def create_calendar(self, user, bot):
        calendar, step = DetailedTelegramCalendar(
            locale=user.language, max_date=pendulum.now(user.timezone).date()
        ).build()
        cal_title = "Select " + LSTEP[step]
        message = bot.send_message(
            user.id,
            u.calendar_title_translator(user.language, cal_title),
            reply_markup=calendar,
        )
        self.storage[user.id] = message.message_id

    def get_calendar_id(self, user_id):
        return self.storage.get(user_id)

    def delete_old_calendar(self, user_id, bot, message):
        try:
            bot.delete_message(user_id, message.message_id)
        except ApiTelegramException:
            pass

    def delete_current_calendar(self, user_id, bot):
        if message_id := self.storage.get(user_id):
            try:
                bot.delete_message(user_id, message_id)
            except ApiTelegramException:
                pass
            finally:
                self.storage[user_id] = None

    def process_calendar(self, user, callback_data):
        return DetailedTelegramCalendar(
            locale=user.language, max_date=pendulum.now(user.timezone).date()
        ).process(callback_data)


class MessageBuilder:
    def __init__(self, bot_config):
        self.config = bot_config
        self.pdf_assets = u.load_json(self.config.pdf_assets_path)
        self.stage_messages = u.load_json(self.config.stage_messages_path)
        self.console_messages = u.load_json(self.config.console_messages_path)

    def build_stage_message(self, user_language, user_stage):
        try:
            return (
                self.stage_messages.get(user_language)
                .get("stage_messages")
                .get(user_stage)
            )
        except AttributeError:
            return (
                self.stage_messages.get(user_language)
                .get("error_messages")
                .get("unknown_error")
            )

    def build_stage_error(self, code_error, language):
        try:
            return (
                self.stage_messages.get(language).get("error_messages").get(code_error)
            )
        except AttributeError:
            return (
                self.stage_messages.get(language)
                .get("error_messages")
                .get("unknown_error")
            )

    def build_verification_message(self, code_verification, language, data):
        try:
            return (
                self.stage_messages.get(language)
                .get("verification_messages")
                .get(code_verification)
                .format_map(data)
            )
        except AttributeError:
            return (
                self.stage_messages.get(language)
                .get("error_messages")
                .get("unknown_error")
            )

    def console_alert(self, code_error, place):
        template = self.console_messages.get("alerts").get(code_error)
        # (template.fotmat(place=place, code_error=code_error))

    def get_pdf_head(self, user_language):
        return self.pdf_assets[user_language]["head"]

    def get_pdf_title(self, user_language):
        return self.pdf_assets[user_language]["title"]

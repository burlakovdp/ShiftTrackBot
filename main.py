import os

import logging
import dotenv
import pendulum
import telebot
from telebot import types
from telebot.apihelper import ApiTelegramException
from telebot.handler_backends import BaseMiddleware
from telegram_bot_calendar import LSTEP, DetailedTelegramCalendar

from src import database
from src import utils as u
from src.managers import (
    BotConfig,
    Calendar,
    MessageBuilder,
    Stage,
    StageStorage,
    StateMachine,
    UserFabric,
    UserStorage,
)
from src.pdf_creator import pdf_creator
from src.sessions import Session

dotenv.load_dotenv()
bot = telebot.TeleBot(os.getenv("TOKEN"), use_class_middlewares=True)
#telebot.logger.setLevel(logging.DEBUG)


class Middleware(BaseMiddleware):
    def __init__(self):
        self.update_types = ["message", "callback_query"]

    def pre_process(self, m, data):
        stages = database.read_user_stack(m.from_user.id)
        answers = database.read_user_answers(m.from_user.id)
        print(stages)
        try:
            if stages and not user_storage.get_user(m.from_user.id):
                    print("ICI")
                    user_answers = session_machine.process_answers(answers)
                    user_stage = session_machine.process_stages(stages)
                    print("ICI2.5")
                    user_storage.restore_user(m.from_user.id, user_answers, user_stage)
                    print("ICI2")
        except:
            pass

    def post_process(self, m, data, exception=None):
        try:
            user = user_storage.get_user(m.from_user.id)
            stack_string = session_machine.stack_to_string(user.stage)
            ua = user.answers
            database.save_user_stack(user.id, stack_string)
            database.save_user_answers(
                user.id,
                ua.get("shift"),
                ua.get("counter_stage_1"),
                ua.get("counter_stage_2"),
                ua.get("shift_date"),
            )
        except AttributeError:
            pass

        if exception:  # check for exception
            pass


bot.setup_middleware(Middleware())
config = BotConfig()
Stage.setup(config)
user_fabric = UserFabric(config)
message_builder = MessageBuilder(config)
user_storage = UserStorage(user_fabric)
stage_storage = StageStorage(config)
stage_storage.setup()
state_machine = StateMachine()
calendar = Calendar(config)
session_machine = Session()


@bot.message_handler(commands=["start"])
def init_stage(m):
    user = user_storage.get_or_create_user(m.from_user.id)
    stage = stage_storage.get_object(user.get_stage())
    calendar.delete_current_calendar(user.id, bot)
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("begin_from_start"),
        m.text,
        stage_storage,
    ),
)
def begin_from_start(m):
    user = user_storage.get_user(m.from_user.id)
    user.set_to_stage("introduction_select_language_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("introduction_select_timezone_stage"),
        m.text,
        stage_storage,
    ),
)
def introduction_select_timezone_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("introduction_select_timezone_stage")
    stage = stage_storage.get_object(user.get_stage())
    language = stage.language_change(m.text, user.language)
    user.language = language
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=types.ReplyKeyboardRemove(),
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("introduction_check_stage"),
        m.text,
        stage_storage,
        "input",
    ),
)
def introduction_check_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user_tz = u.input_user_tz_checker(m.text, config.all_languages)

    if user_tz:
        user.timezone = user_tz
    else:
        bot.send_message(
            user.id,
            message_builder.build_stage_error("tz_change_stage_error", user.language),
        )
        return

    user.push_stage("introduction_check_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )

    user_data = {
        "user_language": stage.get_button_name(
            user.language, user.language + "_button"
        ),
        "timezone": user.timezone,
        "utc": "UTC" + pendulum.now(user.timezone).format("Z"),
    }

    bot.send_message(
        user.id,
        message_builder.build_verification_message(
            "introduction_check_stage_info",
            user.language,
            user_data,
        ),
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("introduction_confirming_stage"),
        m.text,
        stage_storage,
    ),
)
def introduction_confirming_stage(m):
    user = user_storage.get_user(m.from_user.id)
    database.user_init(user.id, user.language, user.timezone)
    user.push_stage("introduction_confirming_stage")
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
    )
    user.register_status = True
    back_to_menu(m)


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("menu_stage"),
        m.text,
        stage_storage,
    ),
)
def menu_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("menu_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("back"),
        m.text,
        stage_storage,
    ),
)
def back(m):
    user = user_storage.get_user(m.from_user.id)
    user.pop_stage()
    calendar.delete_current_calendar(user.id, bot)
    stage = stage_storage.get_object(user.get_stage())
    try:
        markup = stage.button_creator(user.language)
    except AttributeError:
        markup = None
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )
    stage.specific_build(user, calendar, bot)


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("back_to_menu"),
        m.text,
        stage_storage,
    ),
)
def back_to_menu(m):
    user = user_storage.get_user(m.from_user.id)
    user.set_to_stage("menu_stage")
    calendar.delete_current_calendar(user.id, bot)
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("resume_stage"),
        m.text,
        stage_storage,
    ),
)
def resume_stage(m):
    user = user_storage.get_user(m.from_user.id)
    stage = stage_storage.get_object("resume_stage")
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, "resume_stage"),
    )

    data = [message_builder.get_pdf_head(user.language)] + stage.data_transformer(
        database.read_summery_data(user.id), user.language
    )

    file_path = pdf_creator(user.id, message_builder.get_pdf_title(user.language), data)

    with open(file_path, "rb") as pdf_file:
        bot.send_document(user.id, pdf_file)


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("settings_stage"),
        m.text,
        stage_storage,
    ),
)
def settings_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("settings_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("tz_input_stage"),
        m.text,
        stage_storage,
    ),
)
def tz_input_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("tz_input_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("tz_change_stage"),
        m.text,
        stage_storage,
        "input",
    ),
)
def tz_change_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("tz_change_stage")
    user_tz = u.input_user_tz_checker(m.text, config.all_languages)
    if user_tz:
        database.update_user_timezone(user.id, user_tz)
        user.timezone = user_tz
        data = {"timezone": user_tz, "utc": "UTC" + pendulum.now(user_tz).format("Z")}
        bot.send_message(
            user.id,
            message_builder.build_verification_message(
                "tz_change_stage_validation",
                user.language,
                data,
            ),
        )
        back_to_menu(m)
    else:
        bot.send_message(
            user.id,
            message_builder.build_stage_error("tz_change_stage_error", user.language),
        )
        back(m)


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("language_choose_stage"),
        m.text,
        stage_storage,
    ),
)
def language_choose_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("language_choose_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("language_change_stage"),
        m.text,
        stage_storage,
    ),
)
def language_change_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("language_change_stage")
    stage = stage_storage.get_object(user.get_stage())
    language = stage.language_change(m.text, user.language)
    user.language = language
    database.update_user_language(user.id, language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
    )
    back_to_menu(m)


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("date_choose_stage"),
        m.text,
        stage_storage,
    ),
)
def date_choose(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("date_choose_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )
    calendar.create_calendar(user, bot)


@bot.callback_query_handler(func=DetailedTelegramCalendar.func())
def cal(c):
    bot.answer_callback_query(c.id)
    user = user_storage.get_user(c.from_user.id)
    if (
        user
        and user.get_stage() == "date_choose_stage"
        and c.message.message_id == calendar.get_calendar_id(user.id)
    ):
        result, key, step = calendar.process_calendar(user, c.data)
        if not result and key:
            try:
                cal_title = "Select " + LSTEP[step]
                bot.edit_message_text(
                    u.calendar_title_translator(user.language, cal_title),
                    c.message.chat.id,
                    c.message.message_id,
                    reply_markup=key,
                )
            except ApiTelegramException:
                pass
        elif result:
            calendar.delete_current_calendar(user.id, bot)
            dt = pendulum.instance(result)
            data = {"shift_date": dt.format("DD/MM/YYYY")}
            bot.send_message(
                user.id,
                message_builder.build_verification_message(
                    "date_choose_stage_validation", user.language, data
                ),
            )
            user.add_answer("shift_date", dt.to_date_string())
            return shift_stage(c)
    else:
        calendar.delete_old_calendar(c.from_user.id, bot, c.message)


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("shift_stage"),
        m.text,
        stage_storage,
    ),
)
def shift_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("shift_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("counter_stage_1"),
        m.text,
        stage_storage,
    ),
)
def counter_stage_1(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage("counter_stage_1")
    stage = stage_storage.get_object(user.get_stage())
    user.add_answer("shift", stage.get_button_id(m.text, user.language))
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("counter_stage_2"),
        m.text,
        stage_storage,
        "input",
    )
)
def counter_stage_2(m):
    user = user_storage.get_user(m.from_user.id)
    stage = stage_storage.get_object(user.get_stage())
    if u.input_digits_checker(m.text, config.amount_of_messages):
        user.add_answer("counter_stage_1", int(m.text))
    else:
        markup = stage.button_creator(user.language)
        bot.send_message(
            user.id,
            message_builder.build_stage_error("counter_stage_error", user.language),
        )
        bot.send_message(
            user.id,
            message_builder.build_stage_message(user.language, user.get_stage()),
            reply_markup=markup,
        )
        return
    user.push_stage("counter_stage_2")
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("check_stage"),
        m.text,
        stage_storage,
        "input",
    ),
)
def check_stage(m):
    user = user_storage.get_user(m.from_user.id)
    if u.input_digits_checker(m.text, config.amount_of_messages):
        user.add_answer("counter_stage_2", int(m.text))
    else:
        stage = stage_storage.get_object(user.get_stage())
        markup = stage.button_creator(user.language)
        bot.send_message(
            user.id,
            message_builder.build_stage_error("counter_stage_error", user.language),
        )
        bot.send_message(
            user.id,
            message_builder.build_stage_message(user.language, user.get_stage()),
            reply_markup=markup,
        )
        return
    user.push_stage("check_stage")
    stage = stage_storage.get_object(user.get_stage())
    markup = stage.button_creator(user.language)
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
        reply_markup=markup,
    )
    dt = pendulum.parse(user.get_answer("shift_date"))
    user_data = {
        "shift_date": dt.format("DD/MM/YYYY"),
        "shift": stage.get_button_name(user.language, user.get_answer("shift")),
        "amo": user.get_answer("counter_stage_1"),
        "tg": user.get_answer("counter_stage_2"),
    }
    bot.send_message(
        user.id,
        message_builder.build_verification_message(
            "check_stage_info",
            user.language,
            user_data,
        ),
    )


@bot.message_handler(
    func=lambda m: state_machine.entrance(
        user_storage.get_user(m.from_user.id),
        stage_storage.get_object("approve_stage"),
        m.text,
        stage_storage,
    ),
)
def approve_stage(m):
    user = user_storage.get_user(m.from_user.id)
    dt = pendulum.parse(user.get_answer("shift_date"))
    database.insert_summary_data(
        user.id,
        dt.isoformat(),
        user.get_answer("shift"),
        user.get_answer("counter_stage_1"),
        user.get_answer("counter_stage_2"),
    )
    user.push_stage("approve_stage")
    bot.send_message(
        user.id,
        message_builder.build_stage_message(user.language, user.get_stage()),
    )
    back_to_menu(m)


@bot.message_handler(func=lambda message: True)
def wrong_input_stage(m):
    user = user_storage.get_user(m.from_user.id)
    print(user)
    if user is not None:
        stage = stage_storage.get_object(user.get_stage())
        bot.send_message(
            user.id,
            message_builder.build_stage_error("wrong_input_stage", user.language),
        )
        markup = stage.button_creator(
            user.language,
        )
        bot.send_message(
            user.id,
            message_builder.build_stage_message(user.language, user.get_stage()),
            reply_markup=markup,
        )
        calendar.delete_current_calendar(user.id, bot)
        stage.specific_build(user, calendar, bot)
    else:
        bot.send_message(
            m.from_user.id,
            message_builder.build_stage_error(
                "wrong_input_stage_no_start",
                config.default_language,
            ),
        )


bot.infinity_polling()

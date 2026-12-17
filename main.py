import os

import logging
import dotenv
import telebot
from telebot import types

from src import database, utils as u

from src.managers import UserFabric, UserStorage, MessageBuilder, BotConfig, Stage

dotenv.load_dotenv()
bot = telebot.TeleBot(os.getenv('TOKEN'))
#telebot.logger.setLevel(logging.DEBUG)

config = BotConfig()
Stage.setup(config)
user_fabric = UserFabric(config)
message_builder = MessageBuilder(config)
user_storage = UserStorage(user_fabric)


chat_data = {}

@bot.message_handler(commands=['start'])
def init_stage(m):
    user = user_storage.get_or_create_user(m.from_user.id)
    stage = user.get_stage()
    markup = stage.button_creator(user.language)
    bot.send_message(user.id, message_builder.build_stage_message(user), reply_markup=markup)

@bot.message_handler(func=lambda message: u.begin_from_start(user_storage.get_user(message.from_user.id),
                                                       message.text))

def begin_from_start(m):
    user = user_storage.get_user(m.from_user.id)
    user.set_to_stage('introduction_select_language_stage')
    markup = u.button_creator(user)
    bot.send_message(user.id, u.message_writer(user), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id),
                                                          message.text, 'introduction_select_timezone_stage'))

def introduction_select_timezone_stage(m):
    user = user_storage.get_user(m.from_user.id)
    language = u.language_change(m.text, user.language)
    user.language = language
    user.push_stage('introduction_select_timezone_stage')
    bot.send_message(user.id, u.message_writer(user), reply_markup=types.ReplyKeyboardRemove())


@bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id),
                                                          message.text, 'introduction_check_stage',
                                                          'input'))
def introduction_check_stage(m):
    user = user_storage.get_user(m.from_user.id)

    user_tz = u.input_user_tz_checker(m.text)
    if user_tz:
        user.timezone = user_tz
    else:
        user.push_stage('tz_change_stage_error')
        bot.send_message(user.id, u.message_writer(user))
        user.pop_stage()
        return
    user.push_stage('introduction_check_stage')
    markup = u.button_creator(user)
    bot.send_message(user.id, u.message_writer(user), reply_markup=markup)
    bot.send_message(user.id, u.introduction_check_writer('introduction_check_stage_info', user.language, user.timezone))


@bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id),
                                                          message.text, 'introduction_confirming_stage'))

def introduction_confirming_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage('introduction_confirming_stage')
    database.user_init(user.get_user_id(), user.language, user.timezone)
    bot.send_message(user.id, u.message_writer(user))
    back_to_menu(message)


@bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id),
                                                          message.text, 'menu_stage'))

def menu_stage(m):
    user = user_storage.get_user(m.from_user.id)
    user.push_stage('menu_stage')
    markup = u.button_creator(user)
    bot.send_message(chat_id, u.message_writer(user), reply_markup=markup)


# @bot.message_handler(func=lambda message: u.back_manager(user_storage.get_user(message.from_user.id)))
# def back(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.pop_stage()
#     try:
#         markup = u.button_creator(user.get_stage(), user.get_language())
#     except:
#         markup = None
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


# @bot.message_handler(func=lambda message: u.back_to_menu_manager(user_storage.get_user(message.from_user.id)))
# def back_to_menu(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.reset_to_stage('menu_stage')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'resume_stage',
#                                     )))
# def resume_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     bot.send_message(chat_id, u.message_writer('resume_stage', user.get_language()))
#
#     data = [storage.get_pdf_head(user.get_language())] + u.data_transformer(database.read_summery_data(user.get_user_id()),
#                                                                             user.get_language(), database.read_user_timezone(user.get_user_id()))
#
#     file_path = pdf_creator(user.get_user_id(), storage.get_pdf_title(user.get_language()),data)
#
#     with open(file_path, "rb") as pdf_file:
#         bot.send_document(chat_id, pdf_file)
#     back_to_menu(message)
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'settings_stage',
#                                     )))
# def settings_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('settings_stage')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'tz_input_stage',
#                                     )))
# def tz_input_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('tz_input_stage')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'tz_change_stage',
#                                     ),
#                                                           'input'))
# def tz_change_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('tz_change_stage')
#     user_tz = u.input_user_tz_checker(message.text)
#     if user_tz:
#         database.update_user_timezone(user.get_user_id(), user_tz)
#         bot.send_message(chat_id, u.tz_change_writer('tz_change_stage_validation', user.get_language(), user_tz))
#         back_to_menu(message)
#     else:
#         bot.send_message(chat_id, u.message_writer('tz_change_stage_error', user.get_language()))
#         back(message)
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'language_choose_stage',
#                                     )))
# def language_choose_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('language_choose_stage')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'language_change_stage',
#                                     )))
# def language_change_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('language_change_stage')
#     language = u.language_change(message.text, user.get_language())
#     user.add_data('language', language)
#     database.update_user_language(user.get_user_id(), language)
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
#     back_to_menu(message)
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'shift_stage',
#                                     )))
# def shift_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('shift_stage')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'counter_stage_1',
#                                     )))
# def counter_stage_1(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('counter_stage_1')
#     user.add_data('shift', storage.get_button_id(message.text, user.get_language()))
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'counter_stage_2',
#                                     ),
#                                                           "input"))
# def counter_stage_2(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     if u.input_digits_checker(message.text):
#         user.add_data('counter_stage_1', int(message.text))
#     else:
#         markup = u.button_creator(user.get_stage(), user.get_language())
#         bot.send_message(chat_id, u.message_writer('counter_stage_error', user.get_language()))
#         bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#         return
#     user.push_stage('counter_stage_2')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'check_stage',
#                                     ),
#                                                           "input"))
# def check_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     if u.input_digits_checker(message.text):
#         user.add_data('counter_stage_2', int(message.text))
#     else:
#         markup = u.button_creator(user.get_stage(), user.get_language())
#         bot.send_message(chat_id, u.message_writer('counter_stage_error', user.get_language()))
#         bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#         return
#     user.push_stage('check_stage')
#     markup = u.button_creator(user.get_stage(), user.get_language())
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
#     bot.send_message(chat_id, u.check_writer('check_stage_info',
#                                              user.get_language(), message.chat.username,
#                                              storage.get_button_name(user.get_language(), user.get_data('shift')),
#                                              user.get_data('counter_stage_1'),
#                                              user.get_data('counter_stage_2')))
#
#
# @bot.message_handler(func=lambda message: u.stage_manager(user_storage.get_user(message.from_user.id)),
#                                                           message.text, 'approve_stage',
#                                     )))
# def approve_stage(message):
#     chat_id = message.chat.id
#     user = chat_data[chat_id]
#     user.push_stage('approve_stage')
#     database.insert_summary_data(user.get_user_id(), user.get_data('shift'),
#                                  user.get_data('counter_stage_1'), user.get_data('counter_stage_2'))
#     bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
#     back_to_menu(message)

@bot.message_handler(func=lambda message: True)
def wrong_input_stage(m):
    user = user_storage.get_user(m.from_user.id)
    if user is not None:
        bot.send_message(user.id, message_builder.build_stage_error('wrong_input_stage', user.language))
        markup = u.button_creator(user)
        bot.send_message(user.id, u.message_writer(user), reply_markup=markup)
    else:
        bot.send_message(m.from_user.id, message_builder.build_stage_error('wrong_input_stage_no_start', config.default_language))

bot.infinity_polling()
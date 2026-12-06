import os

import logging
import dotenv
import telebot
from telebot import types

from src import database, utils as u
from src.managers import UserManager, storage
from src.pdf_creator import pdf_creator

dotenv.load_dotenv()
bot = telebot.TeleBot(os.getenv('TOKEN'))
#telebot.logger.setLevel(logging.DEBUG)

chat_data = {}

@bot.message_handler(commands=['start'])
def init_stage(message):
    chat_id = message.chat.id
    user = UserManager()
    chat_data[chat_id] = user
    user.add_user_id(message.from_user.id)
    if database.read_user_timezone(user.get_user_id()) and database.read_user_language(user.get_user_id()):
        user.add_data('language', database.read_user_language(user.get_user_id()))
        back_to_menu(message)
    else:
        user.push_stage('introduction_select_language_stage')
        user.add_data('language', UserManager.get_default_language())
        markup = u.button_creator(user.get_stage(), user.get_language())
        bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)

@bot.message_handler(func=lambda message: u.begin_from_start(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                                 message.text, u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def begin_from_start(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.reset_to_stage('introduction_select_language_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'introduction_select_timezone_stage',
                                                          u.safe_get(chat_data, message.chat.id, UserManager.get_language),))
def introduction_select_timezone_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]

    language = u.language_change(message.text, user.get_language())
    user.add_data('language', language)

    user.push_stage('introduction_select_timezone_stage')
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=types.ReplyKeyboardRemove())


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'introduction_check_stage',
                                                          u.safe_get(chat_data, message.chat.id, UserManager.get_language),
                                                          'input'))
def introduction_check_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]

    user_tz = u.input_user_tz_checker(message.text)
    if user_tz:
        user.add_data('timezone', user_tz)
    else:
        bot.send_message(chat_id, u.message_writer('tz_change_stage_error', user.get_language()))
        return
    user.push_stage('introduction_check_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
    bot.send_message(chat_id, u.introduction_check_writer('introduction_check_stage_info', user.get_language(), user.get_data('timezone')))


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'introduction_confirming_stage',
                                                          u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def introduction_confirming_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('introduction_confirming_stage')
    database.user_init(user.get_user_id(), user.get_language(), user.get_data('timezone'))
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
    back_to_menu(message)



@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'menu_stage',
                                                          u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def menu_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('menu_stage')

    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(),
                                                user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.back_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def back(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.pop_stage()
    try:
        markup = u.button_creator(user.get_stage(), user.get_language())
    except:
        markup = ''
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.back_to_menu_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                            message.text, u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def back_to_menu(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.reset_to_stage('menu_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'resume_stage',
                                                            u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def resume_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('resume_stage')
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))

    data = [storage.get_pdf_head(user.get_language())] + u.data_transformer(database.read_summery_data(user.get_user_id()),
                                                                            user.get_language(), database.read_user_timezone(user.get_user_id()))

    file_path = pdf_creator(user.get_user_id(), storage.get_pdf_title(user.get_language()),data)

    with open(file_path, "rb") as pdf_file:
        bot.send_document(chat_id, pdf_file)
    back_to_menu(message)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                      message.text, 'settings_stage',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def settings_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('settings_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'tz_input_stage',
                                                          u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def tz_input_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('tz_input_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)

@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'tz_change_stage',
                                                          u.safe_get(chat_data, message.chat.id, UserManager.get_language),
                                                          'input'))
def tz_change_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('tz_change_stage')
    user_tz = u.input_user_tz_checker(message.text)
    if user_tz:
        database.update_user_timezone(user.get_user_id(), user_tz)
        bot.send_message(chat_id, u.tz_change_writer('tz_change_stage_validation', user.get_language(), user_tz))
        back_to_menu(message)
    else:
        bot.send_message(chat_id, u.message_writer('tz_change_stage_error', user.get_language()))
        back(message)

@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'language_choose_stage',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def language_choose_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('language_choose_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'language_change_stage',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def language_change_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('language_change_stage')
    language = u.language_change(message.text, user.get_language())
    user.add_data('language', language)
    database.update_user_language(user.get_user_id(), language)
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
    back_to_menu(message)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'shift_stage',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def shift_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('shift_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)

@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'counter_stage_1',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def counter_stage_1(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('counter_stage_1')
    user.add_data('shift', storage.get_button_id(message.text, user.get_language()))
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'counter_stage_2',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language),
                                                          "input"))
def counter_stage_2(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    if u.input_digits_checker(message.text):
        user.add_data('counter_stage_1', int(message.text))
    else:
        markup = u.button_creator(user.get_stage(), user.get_language())
        bot.send_message(chat_id, u.message_writer('counter_stage_error', user.get_language()))
        bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
        return
    user.push_stage('counter_stage_2')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'check_stage',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language),
                                                          "input"))
def check_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    if u.input_digits_checker(message.text):
        user.add_data('counter_stage_2', int(message.text))
    else:
        markup = u.button_creator(user.get_stage(), user.get_language())
        bot.send_message(chat_id, u.message_writer('counter_stage_error', user.get_language()))
        bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
        return
    user.push_stage('check_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
    bot.send_message(chat_id, u.check_writer('check_stage_info',
                                             user.get_language(), message.chat.username,
                                             storage.get_button_name(user.get_language(), user.get_data('shift')),
                                             user.get_data('counter_stage_1'),
                                             user.get_data('counter_stage_2')))


@bot.message_handler(func=lambda message: u.stage_manager(u.safe_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'approve_stage',
                                                           u.safe_get(chat_data, message.chat.id, UserManager.get_language)))
def approve_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('approve_stage')
    database.insert_summary_data(user.get_user_id(), user.get_data('shift'),
                         user.get_data('counter_stage_1'), user.get_data('counter_stage_2'))
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
    back_to_menu(message)

@bot.message_handler(func=lambda message: True)
def wrong_input_stage(message):
    chat_id = message.chat.id
    user = chat_data.get(chat_id)
    if isinstance(user, UserManager):
        user.push_stage('wrong_input_stage')
        bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
        user.pop_stage()
        markup = u.button_creator(user.get_stage(), user.get_language())
        bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
    else:
        bot.send_message(chat_id, u.message_writer('wrong_input_stage_no_start', UserManager.get_default_language()))

bot.infinity_polling()
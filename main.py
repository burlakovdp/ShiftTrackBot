import os

import dotenv
import telebot
from telebot import types

from src import database, utils as u
from src.managers import UserManager, storage
from src.pdf_creator import pdf_creator

dotenv.load_dotenv()
bot = telebot.TeleBot(os.getenv('TOKEN'))

chat_data = {}

@bot.message_handler(commands=['start'])
def menu_stage(message):
    chat_id = message.chat.id
    user = UserManager()
    chat_data[chat_id] = user
    user.add_user_id(message.from_user.id)
    user.push_stage('menu_stage')

    if not database.read_user_id(user.get_user_id()):
        database.user_init(user.get_user_id(), UserManager.get_default_language(), UserManager.get_default_timezone())

    user_language = database.read_user_language(user.get_user_id())

    user.add_data('language', user_language)
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(),
                                                user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.back_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def back(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.pop_stage()
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.cancel_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                            message.text, u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def cancel(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    while user.get_size_stage() > 1:
        user.pop_stage()
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'resume_stage',
                                                            u.save_get(chat_data, message.chat.id, UserManager.get_language)))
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
    cancel(message)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                      message.text, 'settings_stage',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def settings_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('settings_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'tz_input_stage',
                                                          u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def tz_input_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('tz_input_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)

@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'tz_change_stage',
                                                          u.save_get(chat_data, message.chat.id, UserManager.get_language),
                                                          'input'))
def tz_change_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('tz_change_stage')
    user_tz = u.input_user_tz_checker(message.text)
    if user_tz:
        database.update_user_timezone(user.get_user_id(), user_tz)
        bot.send_message(chat_id, u.tz_change_writer('tz_change_stage_validation', user.get_language(), user_tz))
        cancel(message)
    else:
        bot.send_message(chat_id, u.message_writer('tz_change_stage_error', user.get_language()))
        back(message)

@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'language_choose_stage',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def language_choose_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('language_choose_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    #user.print_stage()
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'language_change_stage',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def language_change_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('language_change_stage')
    #user.print_stage()
    language = u.language_change(message.text, user.get_language())
    user.add_data('language', language)
    database.update_user_language(user.get_user_id(), language)
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
    cancel(message)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                          message.text, 'shift_stage',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def shift_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('shift_stage')
    markup = u.button_creator(user.get_stage(), user.get_language())
    #user.print_stage()
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)

@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'counter_stage_1',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def counter_stage_1(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('counter_stage_1')
    user.add_data('shift', storage.get_button_id(message.text, user.get_language()))
    markup = u.button_creator(user.get_stage(), user.get_language())
    #user.print_stage()
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'counter_stage_2',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def counter_stage_2(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('counter_stage_2')
    user.add_data('counter_stage_1', message.text)
    markup = u.button_creator(user.get_stage(), user.get_language())
    #user.print_stage()
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'check_stage',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def check_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('check_stage')
    user.add_data('counter_stage_2', message.text)
    markup = u.button_creator(user.get_stage(), user.get_language())
    #user.print_stage()
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()), reply_markup=markup)
    bot.send_message(chat_id, u.check_writer('check_stage_info',
                                             user.get_language(), message.chat.username,
                                             storage.get_button_name(user.get_language(), user.get_data('shift')),
                                             user.get_data('counter_stage_1'),
                                             user.get_data('counter_stage_2')))


@bot.message_handler(func=lambda message: u.stage_manager(u.save_get(chat_data, message.chat.id, UserManager.get_stage),
                                                           message.text, 'approve_stage',
                                                           u.save_get(chat_data, message.chat.id, UserManager.get_language)))
def approve_stage(message):
    chat_id = message.chat.id
    user = chat_data[chat_id]
    user.push_stage('approve_stage')
    #user.print_stage()
    database.insert_summery_data(user.get_user_id(), user.get_data('shift'),
                         user.get_data('counter_stage_1'), user.get_data('counter_stage_2'))
    bot.send_message(chat_id, u.message_writer(user.get_stage(), user.get_language()))
    return menu_stage(message)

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
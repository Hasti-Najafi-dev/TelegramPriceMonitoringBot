from aiogram.types.reply_keyboard_markup import ReplyKeyboardMarkup
from aiogram.types.keyboard_button import KeyboardButton

class Keyboards:
    def main_menu(self):
        add_channel_btn = KeyboardButton(text = 'ثبت کانال جدید ➕')
        channels_report_btn = KeyboardButton(text = 'کانال های من 📋')
        markup = ReplyKeyboardMarkup(
            keyboard = [[add_channel_btn , channels_report_btn]],
            resize_keyboard=True)
        return markup

    def back_menu(self):
        back_btn = KeyboardButton(text = 'بازگشت')
        markup = ReplyKeyboardMarkup(
            keyboard=[[back_btn]],
            resize_keyboard=True)
       
        return markup
    
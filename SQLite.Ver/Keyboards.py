from telebot import types

class Keyboards:
    def main_menu(self):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        add_channel_btn = types.KeyboardButton('ثبت کانال جدید ➕')
        channels_report_btn = types.KeyboardButton('کانال های من 📋')
        markup.add(
            add_channel_btn,
            channels_report_btn
        )
        return markup

    def back_menu(self):
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        back_btn = types.KeyboardButton('بازگشت')
        markup.add(back_btn)
        return markup
    
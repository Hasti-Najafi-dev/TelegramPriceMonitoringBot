#%%
import telebot
from telebot import types
import requests
import threading
import time
import os
import dotenv
from SQLiteVer.SQLite import Sqlite
from SQLiteVer.Keyboards import Keyboards
from SQLiteVer.State import State
#%%
dotenv.load_dotenv()

API_TOKEN = os.getenv('API_TOKEN')

bot = telebot.TeleBot(API_TOKEN)

bot_info = bot.get_me()

replyKeyboardMarkup = Keyboards()

db = Sqlite()

#%%
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    state = State.MAIN_MENU.value
    db.set_state(user_id, state)
    bot.send_message(message.chat.id, 
                 """سلام 👋\n
                 خوش اومدید 🌱\n
                از منوی زیر می‌تونید:\n
                ➕ یک کانال جدید ثبت کنید\n
                📋 کانال‌های ثبت‌شده‌تون رو ببینید و مدیریت کنید\n
                لطفاً یکی از گزینه‌های زیر رو انتخاب کنید:""",
                reply_markup= replyKeyboardMarkup.main_menu()
                )
    


@bot.message_handler(func=lambda message : message.text == 'ثبت کانال جدید ➕' )
def add_channel(message):
    user_id = message.from_user.id
    state = State.WAITING_FOR_CHANNEL_ID.value
    db.set_state(user_id, state)
    bot.send_message(
        message.chat.id,
    """
    لطفاً آیدی کانالتون رو ارسال کنید.\n
    مثال:
    @my_channel\n
    ⚠️ توجه: ربات باید در کانال شما ادمین باشد تا بتواند کانال را ثبت و مدیریت کند.
    """,
    reply_markup=replyKeyboardMarkup.back_menu()
    )
    
  
def create_channels_report(user_id):
    

    user_channels = db.get_channels(user_id)

    if not user_channels:
        
        return None
    
    markup = types.InlineKeyboardMarkup()

    text = ''

    for n, channel in enumerate(user_channels, start=1):

        status_text = (
            'در حال انجام 🟢'
            if db.get_status(channel[0])
            else 'متوقف 🔴'
        )

        text += (
            f'{n}.\n'
            f'شناسه کانال: {channel[0]}\n'
            f'وضعیت مانیتورینگ: {status_text}\n\n'
        )

        on_off_text_btn = (
            f'{n} - 🟢'
            if db.get_status(channel[0])
            else f'{n} - 🔴'
        )

        callback_data = f'toggle:{channel[0]}'

        on_off_btn = types.InlineKeyboardButton(
            on_off_text_btn,
            callback_data=callback_data
        )

        
        del_text_btn = (
            f'حذف کانال {n}'
        )

        callback_data = f'delete:{channel[0]}'

        del_btn = types.InlineKeyboardButton(
            del_text_btn,
            callback_data=callback_data
        )

        
        markup.add(on_off_btn, del_btn)

    return text, markup
   
@bot.message_handler(func=lambda message: message.text == 'کانال های من 📋')
def channels_report(message):
    user_id = message.from_user.id
    
    db.set_state(user_id , State.MANAGING_CHANNELS.value)

    report = create_channels_report(user_id)
    if not report :
        bot.send_message(
                message.chat.id,
                'شما هنوز هیچ کانالی ثبت نکرده‌اید.'
            )
        return
    text, markup = report
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith('toggle:'))
def toggle_channel(call):

    user_id = call.from_user.id

    channel_id = call.data.split(':')[1]

    user_channels = db.get_channels(user_id)

    for channel in user_channels:

        if channel[0] == channel_id:

            if db.get_status(channel_id):
                db.status_off(channel_id)
            else:
                db.status_on(channel_id)

            break

   
    text, markup = create_channels_report(user_id)

    bot.edit_message_text(
        text=text,
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=markup
    )

    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('delete:'))
def delete_channel(call):

    user_id = call.from_user.id

    channel_id = call.data.split(':')[1]
    
    db.remove_channel(channel_id)
    
    if len(db.get_channels(user_id)) == 0:
        bot.edit_message_text(
            text='شما کانال ثبت شده دیگری ندارید.\n برای ثبت کانال دکمه ثبت کانال جدید را بزنید ',
            chat_id=call.message.chat.id,
            message_id=call.message.message_id
        )
        return

    text, markup = create_channels_report(user_id)

    bot.edit_message_text(
        text=text,
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        reply_markup=markup
    )

    bot.answer_callback_query(call.id)
    
    

@bot.message_handler(func=lambda message: True)
def message_handler(message):
    user_id = message.from_user.id
    if message.text == 'بازگشت' :
        state = State.MAIN_MENU.value
        db.set_state(user_id, state)
        bot.send_message(message.chat.id,
                         'لطفاً یکی از گزینه‌های زیر رو انتخاب کنید:',
                         reply_markup=replyKeyboardMarkup.main_menu()
                         )
        return
    
    elif db.get_state(user_id) == State.WAITING_FOR_CHANNEL_ID.value:
        get_channel_id(message)
        return
    elif db.get_state(user_id) == State.MAIN_MENU.value:
        bot.send_message(
            message.chat.id,
            'لطفاً یکی از گزینه‌های زیر رو انتخاب کنید:'
        )
        return
    elif db.get_state(user_id) == State.MANAGING_CHANNELS.value:
        if len(db.get_channels(user_id)) > 0:
            bot.send_message(
                message.chat.id,
                'برای مدیریت کانالهات لطفا از دکمه های بالا استفاده کن'
            )
        else:
            bot.send_message(
                message.chat.id,
                'برای ثبت کانال جدید لطفا از کیبورد پایین دکمه ثبت کانال جدید رو بزن'
            )
    

  
def is_admin(channel_id):

    try:
        member = bot.get_chat_member(
            channel_id,
            bot_info.id
        )

        return (
            member.status == "administrator"
            and member.can_post_messages
        )

    except Exception as e:
        print(f"ADMIN CHECK ERROR: {e}")
        return False


def validate_channel_id_format(channel_id):
    if not channel_id:
        return False
    if channel_id.startswith('@'):
        return len(channel_id) > 1 and all(c.isalnum() or c == '_' for c in channel_id[1:])
    return False
 
 
def is_channel_accessible(channel_id):
    try:
        chat = bot.get_chat(channel_id)
        return True

    except Exception as e:
        print("CHANNEL EXISTS ERROR:", e)
        return False

    
def get_channel_id(message):
    text = message.text.split()
    
    channel_id = None
    
    for t in text:
        if t.startswith('@'):
            channel_id = t
            break
            
    if not validate_channel_id_format(channel_id):
        bot.send_message(
            message.chat.id,
            "دوست عزیز دقت کن فرمت ای دی چنلت باید @بلابلابلا باشه"
        )
        
        return

    if not is_channel_accessible(channel_id):
        bot.send_message(
            message.chat.id,
            "دوست عزیز به این چنل دسترسی ندارم"
        )
        return
    
    if not is_admin(channel_id):
        bot.send_message(
            message.chat.id,
            "ادمین نیستم، لطفا ادمینم کن و بعد دوباره شناسه چنلتو برام بفرست")
        return
    
    user_id = message.from_user.id
    check = db.add_channel(user_id, channel_id)
    if type(check) == tuple:
        if user_id == check[1]:
            bot.send_message(
                message.chat.id,
                'این کانالو قبلا ثبت کردی میتونی با رفتن به بخش کانال های من وضعیتشو بررسی کنی\nاگر میخوای از این بخش خارج شی دکمه بازگشت رو بزن اگر میخوای چنل دیگه ای رو ثبت کنی ای دیشو برام بفرست'
            )
        else:
            bot.send_message(
                message.chat.id,
                'این کانال قبلا توسط شخص دیگه ای ثبت شده\nاگر میخوای از این بخش خارج شی دکمه بازگشت رو بزن اگر میخوای چنل دیگه ای رو ثبت کنی ای دیشو برام بفرست'
            )
            
        return
    
    bot.send_message(
        message.chat.id,
        f"چنل {channel_id} با موفقیت ثبت شد\n برای مدیریت شروع و توقف مانیتورینگ به بخش کانال های من برید",
        reply_markup = replyKeyboardMarkup.main_menu()
        
    )
    state = State.MAIN_MENU.value
    db.set_state(user_id, state)
    

def price_monitoring():
    KEY =  os.getenv('MONITORING_API_KEY')
    url = f"https://Api.BrsApi.ir/Market/Gold_Currency.php?key={KEY}"
    headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
    }
    old_geram18 = None
    old_sekee = None
    while True:

        try:

            response = requests.get(
                url,
                headers=headers,
                timeout=10
            )

            if not response.ok:
                print(
                    "Request failed:",
                    response.status_code
                )

                time.sleep(10)
                continue
            
            data = response.json()
            
            geram18 = next(
                item['price']
                for item in data['gold'] 
                if item['symbol'] == "IR_GOLD_18K"
            )
            sekee = next(
                item['price']
                for item in data['gold']
                if item['symbol'] == "IR_COIN_EMAMI"
            )

            if (
                geram18 is None
                or sekee is None
            ):
                print("Price elements not found")

                time.sleep(10)
                continue

            
            # print(f"طلا قدیم: {old_geram18}")
            # print(f"طلا جدید: {geram18}")
            # print('--------------------------')
            # print(f"سکه قدیم: {old_sekee}")
            # print(f"سکه جدید: {sekee}")
            # print('---------------------------')
            

            geram18_increase_flag = False
            geram18_decrease_flag = False
            geram18_no_change_flag = False

            sekee_increase_flag = False
            sekee_decrease_flag = False
            sekee_no_change_flag = False
            
            geram18_price_difference = None
            sekee_price_difference = None


            if old_geram18 is not None and old_sekee is not None:

                if old_geram18 > geram18:
                    geram18_decrease_flag = True

                elif old_geram18 < geram18:
                    geram18_increase_flag = True

                else:
                    geram18_no_change_flag = True


                if old_sekee > sekee:
                    sekee_decrease_flag = True

                elif old_sekee < sekee:
                    sekee_increase_flag = True

                else:
                    sekee_no_change_flag = True
                    
                geram18_price_difference = abs(old_geram18 - geram18)
                sekee_price_difference = abs(old_sekee - sekee)
            else:
                old_geram18 = geram18
                old_sekee = sekee
                time.sleep(100)
                continue
            
            if geram18_no_change_flag and sekee_no_change_flag:
                continue
                #pass
            
            if geram18_increase_flag:
                geram18_status = "📈 افزایش"

            elif geram18_decrease_flag:
                geram18_status = "📉 کاهش"

            else:
                geram18_status = "➖ بدون تغییر"


            if sekee_increase_flag:
                sekee_status = "📈 افزایش"

            elif sekee_decrease_flag:
                sekee_status = "📉 کاهش"

            else:
                sekee_status = "➖ بدون تغییر"
            
            text = f""" 
            طلا 18 عیار \n
            وضعیت قیمت : {geram18_status}\n
            قیمت فعلی : {geram18}\n
            قیمت قدیم : {old_geram18}\n
            تفاوت قیمت : {'+' if geram18_increase_flag else '-'}{geram18_price_difference}\n
            
            سکه امامی \n
            وضعیت قیمت : {sekee_status}\n
            قیمت فعلی : {sekee}\n
            قیمت قدیم : {old_sekee}\n
            تفاوت قیمت : {'+' if sekee_increase_flag else '-'}{sekee_price_difference}
            
            """   
            for channel in db.get_sendable_channels():
                bot.send_message(
                    channel[0],
                    text
                )

            old_geram18 = geram18
            old_sekee = sekee
            
            
            

            time.sleep(100)

        except Exception as e:

            print(f"error: {e}")

            time.sleep(10)
        
        
thread = threading.Thread(target=price_monitoring, daemon=True)
thread .start()

bot.infinity_polling()
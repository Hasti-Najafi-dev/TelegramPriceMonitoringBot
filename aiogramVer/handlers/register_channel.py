from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogramVer.UserState import BotStates
from aiogramVer.SQLite import db
from aiogramVer.Keyboards import Keyboards


router = Router()
replyKeyboardMarkup = Keyboards()

@router.message(F.text == 'ثبت کانال جدید ➕')
async def add_channel(message : Message, state: FSMContext):
    await state.set_state(BotStates.waiting_for_channel_id)
    await message.answer(
        """
        لطفاً آیدی کانالتون رو ارسال کنید.\n
        مثال:
        @my_channel\n
        ⚠️ توجه: ربات باید در کانال شما ادمین باشد تا بتواند کانال را ثبت و مدیریت کند.
        """,
        reply_markup=replyKeyboardMarkup.back_menu()
    )
async def is_admin(channel_id: str, bot : Bot):

    try:
        bot_info = await bot.get_me()
        member = await bot.get_chat_member(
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
 
 
async def is_channel_accessible(channel_id, bot):
    try:
        chat = await bot.get_chat(channel_id)
        return True

    except Exception as e:
        print("CHANNEL EXISTS ERROR:", e)
        return False
    
        
@router.message(BotStates.waiting_for_channel_id)
async def get_channel_id(message: Message, bot : Bot, state: FSMContext):
    if message.text == 'بازگشت':
        await state.set_state(BotStates.main_menue)
        await message.answer(
            'لطفاً یکی از گزینه‌های زیر رو انتخاب کنید:',
            reply_markup=replyKeyboardMarkup.main_menu()
        )
        return
    channel_id = message.text
    if not validate_channel_id_format(channel_id):
        await message.answer(
            "دوست عزیز دقت کن فرمت ای دی چنلت باید @بلابلابلا باشه"
        )
        
        return

    if not await is_channel_accessible(channel_id, bot):
        await message.answer(
            "دوست عزیز به این چنل دسترسی ندارم"
        )
        return
    
    if not await is_admin(channel_id, bot):
        await message.answer(
            "ادمین نیستم، ادمینم کن و بعد دوباره id چنلتو برام بفرست")
        return
    
    user_id = message.from_user.id
    check = db.add_channel(user_id, channel_id)
    if type(check) == tuple:
        if user_id == check[1]:
            await message.answer(
                'این کانالو قبلا ثبت کردی میتونی با رفتن به بخش کانال های من وضعیتشو بررسی کنی\nاگر میخوای از این بخش خارج شی دکمه بازگشت رو بزن اگر میخوای چنل دیگه ای رو ثبت کنی ای دیشو برام بفرست'
            )
        else:
            await message.answer(
                'این کانال قبلا توسط شخص دیگه ای ثبت شده\nاگر میخوای از این بخش خارج شی دکمه بازگشت رو بزن اگر میخوای چنل دیگه ای رو ثبت کنی ای دیشو برام بفرست'
            )
            
        return
    
    await message.answer(
        f"چنل {channel_id} با موفقیت ثبت شد\n برای مدیریت شروع و توقف مانیتورینگ به بخش کانال های من برید",
        reply_markup = replyKeyboardMarkup.main_menu()
        
    )
    
    await state.set_state(BotStates.main_menue)
    
from aiogram import Router , F
from aiogram.types import Message
from aiogramVer.SQLite import db
from aiogramVer.UserState import BotStates
from aiogram.fsm.context import FSMContext
from aiogram.types.inline_keyboard_markup import InlineKeyboardMarkup
from aiogram.types.inline_keyboard_button import InlineKeyboardButton
from aiogram.types.callback_query import CallbackQuery
from aiogramVer.Keyboards import Keyboards

router = Router()
replyKeyboardMarkup = Keyboards()

def create_channels_report(user_id):
    

    user_channels = db.get_channels(user_id)

    if not user_channels:
        
        return None
    

    text = ''
    keyboard = []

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

        on_off_btn = InlineKeyboardButton(
            text= on_off_text_btn,
            callback_data=callback_data
        )

        
        del_text_btn = (
            f'حذف کانال {n}'
        )

        callback_data = f'delete:{channel[0]}'

        del_btn = InlineKeyboardButton(
            text = del_text_btn,
            callback_data=callback_data
        )
        keyboard.append([on_off_btn,del_btn])

    markup = InlineKeyboardMarkup(inline_keyboard = keyboard)

    return text, markup

@router.message(F.text == 'کانال های من 📋')
async def channels_report(message : Message, state: FSMContext):
    user_id = message.from_user.id
    await state.set_state(BotStates.managing_channels)
    
    report = create_channels_report(user_id)
    if not report:
        await message.answer('شما هنوز هیچ کانالی ثبت نکرده‌اید.')
        return
    text, markup = report 
    
    await message.answer(
        text,
        reply_markup=markup
    )
    await message.answer(
        text = "از منوی زیر برای بازگشت استفاده کنید:",
        reply_markup=replyKeyboardMarkup.back_menu()
    )
    
@router.callback_query(F.data.startswith('toggle:'))
async def toggle_channel(call : CallbackQuery):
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
        
    
    await call.message.edit_text(
        text=text,
        reply_markup=markup
    )

    await call.answer()
        
        
@router.callback_query(F.data.startswith('delete:'))
async def delete_channel(call: CallbackQuery):
    user_id = call.from_user.id
    
    channel_id = call.data.split(':')[1]
    
    db.remove_channel(channel_id)
    
    if len(db.get_channels(user_id)) == 0:
        await call.message.edit_text(
            text='شما کانال ثبت شده دیگری ندارید.\n برای ثبت کانال دکمه ثبت کانال جدید را بزنید '
        )
        return

    text, markup = create_channels_report(user_id)

    await call.message.edit_text(
        text = text,
        reply_markup=markup
    )
    await call.answer()
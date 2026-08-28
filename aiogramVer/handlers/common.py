from aiogram import Router, F
from aiogram.types import Message
from aiogramVer.UserState import BotStates
from aiogram.fsm.context import FSMContext
from aiogramVer.Keyboards import Keyboards
from aiogram.filters import StateFilter
from aiogram.fsm.state import any_state

replyKeyboardMarkup = Keyboards()

router = Router()

@router.message(F.text == 'بازگشت', StateFilter(any_state))
async def back_handler(message: Message, state: FSMContext):
    await state.set_state(BotStates.main_menue)
    await message.answer(
        'لطفاً یکی از گزینه‌های زیر رو انتخاب کنید:',
        reply_markup=replyKeyboardMarkup.main_menu()
    )
    
    
@router.message()
async def invalid_message_handler(message: Message):
    await message.answer(
        'دستور نامعتبر است'
        
    )
    
     
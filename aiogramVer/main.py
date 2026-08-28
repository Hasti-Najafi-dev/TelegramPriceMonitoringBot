import dotenv
import os
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
import asyncio
from aiogram.client.session.aiohttp import AiohttpSession
from aiogramVer.Keyboards import Keyboards
from aiogramVer.handlers.register_channel import router as register_channel_router
from aiogramVer.handlers.view_channels import router as view_channels_router
from aiogramVer.handlers.common import router as common_router
from aiogram.fsm.context import FSMContext
from aiogramVer.UserState import BotStates
from aiogramVer.services.PriceMonitoring import PriceMonitoring
from aiogramVer.SQLite import db

dotenv.load_dotenv()

TOKEN = os.getenv('API_TOKEN')
PROXY = os.getenv('PROXY')
KEY = os.getenv('MONITORING_API_KEY')

dp = Dispatcher()

replyKeyboardMarkup = Keyboards()

@dp.message(Command('start'))
async def command_start(message : Message, state: FSMContext):
    await state.set_state(BotStates.main_menue)
    await message.answer(
        """سلام 👋\n
        خوش اومدید 🌱\n
        از منوی زیر می‌تونید:\n
        ➕ یک کانال جدید ثبت کنید\n
        📋 کانال‌های ثبت‌شده‌تون رو ببینید و مدیریت کنید\n
        لطفاً یکی از گزینه‌های زیر رو انتخاب کنید:""",
        reply_markup= replyKeyboardMarkup.main_menu())
    

dp.include_router(register_channel_router)
dp.include_router(view_channels_router)
dp.include_routers(common_router)

async def main():
    session = AiohttpSession(proxy=PROXY)
    bot = Bot(token = TOKEN , session=session)
    asyncio.create_task( PriceMonitoring(KEY, db, bot).start())
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())

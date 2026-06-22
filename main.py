import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import TELEGRAM_TOKEN

from bot.handlers.basic import router as basic_router
from bot.handlers.calendar import router as calendars_router
from services.scheduler import scheduler, check_reminds
from bot.handlers.history import router as history_router

bot = Bot(
    token=TELEGRAM_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher(storage=MemoryStorage())

dp.include_router(basic_router)
dp.include_router(calendars_router)
dp.include_router(history_router)

async def main():

    if not TELEGRAM_TOKEN:
        print("Ошибка TELEGRAM_TOKEN не найден!")
        return

    print("Бот CalendarAlertBot запущен!")
    scheduler.add_job(check_reminds, 'interval', minutes=2, args=(bot,))
    scheduler.start()
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
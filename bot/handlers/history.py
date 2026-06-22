from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
import datetime
from database import get_user_token
from services.google_calendar import GoogleCalendarService
from bot.handlers.basic import get_back_to_main_keyboard

router = Router()

def format_datetime(dt_str: str) -> str:
    if not dt_str:
        return "Неизвестно"
    try:
        if dt_str.endswith('Z'):
            dt = datetime.datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        else:
            dt = datetime.datetime.fromisoformat(dt_str)
        return dt.strftime('%d.%m.%Y %H:%M')
    except:
        return dt_str

@router.message(Command('history'))
async def show_history_command(message: Message):
    await show_history(message)

async def show_history(event: Message | CallbackQuery):
    if isinstance(event, Message):
        user_id = event.from_user.id
        answer_func = event.answer
    else:
        user_id = event.from_user.id
        answer_func = event.message.answer
        await event.answer()

    token_data = get_user_token(user_id)
    if not token_data:
        await answer_func("Сначала подключи Google Calendar через /connect")
        return

    service = GoogleCalendarService(user_id=user_id, token_data=token_data)
    events = service.get_past_events(max_results=10)
    if not events:
        await answer_func("Нет завершённых встреч")
        return

    text = "<b>Последние 10 встреч:</b>\n\n"
    for i, ev in enumerate(events, 1):
        start_raw = ev['start'].get('dateTime', ev['start'].get('date'))
        summary = ev.get('summary', 'Без названия')
        start_formatted = format_datetime(start_raw)
        text += f"{i}. [{start_formatted}] {summary}\n"

    await answer_func(text, parse_mode="HTML", reply_markup=get_back_to_main_keyboard())
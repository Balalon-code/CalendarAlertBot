from urllib.parse import urlparse, parse_qs

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from database import save_user_token
from services.google_calendar import GoogleCalendarService
from bot.handlers.basic import get_back_to_main_keyboard

router = Router()

user_flows = {}

@router.callback_query(lambda c: c.data == "connect_google")
@router.message(Command("connect"))
async def start_google_connect(event: Message | CallbackQuery):
    if isinstance(event, CallbackQuery):
        user_id = event.from_user.id
    else:
        user_id = event.from_user.id

    service = GoogleCalendarService()
    auth_url = service.get_auth_url()

    user_flows[user_id] = service.flow

    print(f"Сохранён flow для user_id={user_id}, flow={service.flow}")

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Авторизоваться через Google", url=auth_url)]
    ])

    text = (
        "<b>🔗 Подключение Google Calendar</b>\n\n"
        "Нажми кнопку ниже, чтобы авторизоваться:\n\n"
        "После разрешения доступа Google перенаправит тебя на страницу localhost.\n"
        "<b>Скопируй полностью весь URL из адресной строки</b> и пришли его мне в чат."
    )

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(
            text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )
        await event.answer()
    else:
        await event.answer(
            text,
            reply_markup=keyboard,
            parse_mode="HTML"
        )

@router.message(F.text.startswith("http://localhost:8080/oauth2callback?"))
async def process_oauth_callback(message: Message):
    print("Получен url с кодом")
    parsed_url = urlparse(message.text)
    query_params = parse_qs(parsed_url.query)
    code_list = query_params.get("code")

    if not code_list:
        await message.answer("Не удалось извлечь код из ссылки, попробуйте заново /connect")
        return

    code = code_list[0]
    user_id = message.from_user.id

    print(f"🔍 Ищем flow для user_id={user_id}, текущие ключи: {list(user_flows.keys())}")
    flow = user_flows.get(user_id)
    if not flow:
        await message.answer("Не найден процесс авторизации, Нажмите кнопку авторизоваться заново.")
        return

    service = GoogleCalendarService()
    service.flow = flow
    try:
        token_data = service.fetch_token(code)
    except Exception as e:
        await message.answer(f"Ошибка авторизации: {str(e)}")
        return

    save_user_token(user_id, token_data)
    user_flows.pop(user_id, None)
    await message.answer(
        "Google Calendar успешно подключён!\nТеперь я буду напоминать о встречах.",
        reply_markup = get_back_to_main_keyboard()
    )
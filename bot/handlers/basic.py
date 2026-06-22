from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from database import set_reminder_minutes

router = Router()

#Клавиатуры

def get_main_inline_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Подключить Google Calendar", callback_data="connect_button")],
            [InlineKeyboardButton(text="Мои события", callback_data="show_history")],
            [InlineKeyboardButton(text="Подробнее", callback_data="info_more")]
        ]
    )

def get_connect_google_inline_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Подключить", callback_data="connect_google")],
            [InlineKeyboardButton(text="Назад в главное меню", callback_data="back_to_start")]
        ]
    )
def get_back_to_main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Назад в главное меню", callback_data="back_to_start")]
        ]
    )

#Хэнлдеры

@router.message(Command('set_reminder'))
async def set_reminder(message: Message):
    args = message.text.split()
    if len(args) != 2:
        await message.answer("Используй: /set_reminder <минуты>\nНапример: /set_reminder 10")
        return
    try:
        minutes = int(args[1])
        if minutes < 1 or minutes > 60:
            await message.answer("Время должно быть от 1 до 60 минут.")
            return
        set_reminder_minutes(message.from_user.id, minutes)
        await message.answer(f"Напоминания будут приходить за {minutes} минут до события.")
    except ValueError:
        await message.answer("Введите число минут (целое число).")

@router.callback_query(lambda c: c.data == "info_more")
async def process_more_info(callback: CallbackQuery):
    await callback.message.edit_text(
        "<b>О боте CalendarAlertBot</b>\n\n"
        "• Напоминает о встречах в Google Calendar\n"
        "• Уведомляет заранее (5-30 минут)\n"
        "• Показывает историю последних встреч\n"
        "• Работает в фоновом режиме\n"
        "• для начала нажмите на кнопку<b>Подключить Google Calendar</b>",
        reply_markup=get_back_to_main_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "connect_button")
async def connect_calendar(callback: CallbackQuery):
    await callback.message.edit_text(
        "<b>Подключение к Google Calendar</b>.\n\n"
        "Сейчас я помогу тебе подключить Google Calendar.\n\n"
        "Напиши команду /connect или используй команду ниже.",
        reply_markup=get_connect_google_inline_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()

@router.callback_query(lambda c: c.data == "show_history")
async def show_history_callback(callback: CallbackQuery):
    await callback.answer()
    from bot.handlers.history import show_history
    await show_history(callback)

@router.message(Command('start'))
@router.message(F.text.lower() == "старт")
@router.callback_query(lambda c: c.data == "back_to_start")
async def start(event: Message | CallbackQuery):
    text = (
        "<b>Привет! Я CalendarAlertBot</b>\n\n"
        "Я помогу тебе не пропускать важные встречи и созвоны!\n"
        "Но для начала нужно подключить твой Google Calendar"
    )

    if isinstance(event, Message):
        await event.answer(
            text,
            reply_markup=get_main_inline_keyboard(),
            parse_mode="HTML"
        )

    else:
        await event.message.edit_text(
            text,
            reply_markup=get_main_inline_keyboard(),
            parse_mode="HTML"
        )
        await event.answer()

@router.message(Command('help'))
@router.message(F.text.lower() == "помощь")
async def help_command(message: Message):
    await message.answer(
        "<b>Доступные команды:</b>\n\n"
        "/start — Запуск бота\n"
        "/help — Этот список\n"
        "/connect — Подключить Google Calendar",
        reply_markup=get_main_inline_keyboard()
    )
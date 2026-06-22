import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from database import get_all_users_with_tokens, is_reminder_sent, save_sent_reminder
from services.google_calendar import GoogleCalendarService
from database import get_reminder_minutes

scheduler = AsyncIOScheduler()

async def check_reminds(bot: Bot):
    users = get_all_users_with_tokens()
    if not users:
        return

    now = datetime.datetime.now(datetime.timezone.utc)
    remind_interval_seconds = 900

    for user_id, token_data in users:
        service = GoogleCalendarService(user_id=user_id, token_data=token_data)
        service.refresh_token_if_needed()

        reminder_minutes = get_reminder_minutes(user_id)
        remind_interval_seconds = reminder_minutes * 60

        events = service.get_upcoming_events(max_results=10)
        if not events:
            continue

        for event in events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            if not start:
                continue

            try:
                if isinstance(start, str):
                    if start.endswith('Z'):
                        start_dt = datetime.datetime.fromisoformat(start.replace('Z', '+00:00'))
                    else:
                        start_dt = datetime.datetime.fromisoformat(start)
                else:
                    continue
            except (ValueError, TypeError):
                continue

            delta = (start_dt - now).total_seconds()
            if 0 <= delta < remind_interval_seconds:
                event_id = event.get('id', start)
                if is_reminder_sent(user_id, event_id):
                    continue

                summary = event.get('summary', 'Без названия')
                message = (
                    f"Напоминание о событии:\n"
                    f"{summary}\n"
                    f"Начало: {start_dt.strftime('%d.%m.%Y %H:%M')}"
                )
                try:
                    await bot.send_message(user_id, message)
                    save_sent_reminder(user_id, event_id)
                except Exception as e:
                    print(f"шибка отправки пользователю {user_id}: {e}")
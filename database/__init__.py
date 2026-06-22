import json
import datetime
from .models import SessionLocal, UserToken, SentReminder
from .models import UserSettings

def get_reminder_minutes(user_id: str) -> str:
    session = SessionLocal()
    settings = session.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    session.close()
    if settings:
        return settings.reminder_minutes
    return 15

def set_reminder_minutes(user_id: str, minutes: str):
    session = SessionLocal()
    settings = session.query(UserSettings).filter(UserSettings.user_id == user_id).first()
    if settings:
        settings.reminder_minutes = minutes
    else:
        settings = UserSettings(user_id=user_id, reminder_minutes=minutes)
        session.add(settings)
    session.commit()
    session.close()

def is_reminder_sent(user_id: int, event_id: int) -> bool:
    session = SessionLocal()
    exists = session.query(SentReminder).filter_by(user_id=user_id, event_id=event_id).first() is not None
    session.close()
    return exists

def save_sent_reminder(user_id: int, event_id: int):
    session = SessionLocal()
    reminder = SentReminder(user_id=user_id, event_id=event_id, sent_at = datetime.datetime.utcnow())
    session.add(reminder)
    session.commit()
    session.close()

def save_user_token(user_id: int, token_dict: dict):
    session = SessionLocal()
    existing = session.query(UserToken).filter(UserToken.user_id == user_id).first()
    if existing:
        existing.token_json = json.dumps(token_dict)
    else:
        new_token = UserToken(user_id=user_id, token_json=json.dumps(token_dict))
        session.add(new_token)
    session.commit()
    session.close()

def get_user_token(user_id: int):
    session = SessionLocal()
    entry = session.query(UserToken).filter(UserToken.user_id == user_id).first()
    session.close()
    if entry:
        return json.loads(entry.token_json)
    return None

def get_all_users_with_tokens():
    session = SessionLocal()
    users = session.query(UserToken.user_id, UserToken.token_json).all()
    session.close()
    return [(u[0], json.loads(u[1])) for u in users]
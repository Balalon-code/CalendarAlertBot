import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import datetime

from config import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, REDIRECT_URI

SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

class GoogleCalendarService:

    def __init__(self, user_id: int = None, token_data: dict = None):
        self.user_id = user_id
        self.creds = None
        self.service = None
        self.flow = None
        if token_data:
            self.creds = Credentials.from_authorized_user_info(token_data, SCOPES)

    def get_auth_url(self):
        self.flow = InstalledAppFlow.from_client_config(
            {
                "installed": {
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "redirect_uris": [REDIRECT_URI],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            SCOPES
        )
        self.flow.redirect_uri = REDIRECT_URI
        auth_url, _ = self.flow.authorization_url(prompt="consent")
        return auth_url

    def fetch_token(self, code: str):
        print(f"DEBUG: self.flow = {self.flow}")   # отладка
        if not self.flow:
            raise Exception("Сначала вызовите get_auth_url()")
        self.flow.fetch_token(code=code)          # используем сохранённый flow
        self.creds = self.flow.credentials
        return {
            "token": self.creds.token,
            "refresh_token": self.creds.refresh_token,
            "token_uri": self.creds.token_uri,
            "client_id": self.creds.client_id,
            "client_secret": self.creds.client_secret,
            "scopes": self.creds.scopes
        }

    def get_calendar_service(self):
        if self.creds:
            self.service = build("calendar", "v3", credentials=self.creds)
            return self.service
        return None

    def refresh_token_if_needed(self):
        if self.creds and self.creds.expired and self.creds.refresh_token:
            self.creds.refresh(Request())
            return self.get_calendar_service()
        return None

    def get_upcoming_events(self, max_results = 10):
        if not self.creds:
            return []

        if not self.service:
            self.service = self.get_calendar_service()
            if not self.service:
                return []

        now = datetime.datetime.utcnow().isoformat() + 'Z'
        events_result = self.service.events().list(
            calendarId='primary',
            timeMin=now,
            maxResults=max_results,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        events = events_result.get('items', [])
        return events

    def get_past_events(self, max_results=10):
        if not self.creds:
            return []
        if not self.service:
            self.service = self.get_calendar_service()
            if not self.service:
                return []

        now = datetime.datetime.utcnow().isoformat() + 'Z'
        events_result = self.service.events().list(
            calendarId='primary',
            timeMax=now,
            maxResults=50,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        events = events_result.get('items', [])

        past_events = []
        for ev in events:
            end_str = ev.get('end', {}).get('dateTime', ev.get('end', {}).get('date'))
            if not end_str:
                continue
            try:
                if end_str.endswith('Z'):
                    end_dt = datetime.datetime.fromisoformat(end_str.replace('Z', '+00:00'))
                else:
                    end_dt = datetime.datetime.fromisoformat(end_str)
                if end_dt < datetime.datetime.now(datetime.timezone.utc):
                    past_events.append(ev)
            except (ValueError, TypeError):
                continue

        past_events.sort(
            key=lambda e: e.get('end', {}).get('dateTime', e.get('end', {}).get('date')),
            reverse=True
        )
        return past_events[:max_results]
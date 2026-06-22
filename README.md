# CalendarAlertBot

Telegram-бот для автоматических напоминаний о событиях из Google Calendar.

## Возможности

- Подключение к Google Calendar через OAuth 2.0.
- Автоматические уведомления за указанное время до события (по умолчанию 15 минут).
- Просмотр последних 10 предстоящих событий.
- Настройка времени оповещения для каждого пользователя.
- Поддержка нескольких пользователей.

## Команды

- `/start` – главное меню
- `/help` – список команд
- `/connect` – подключить Google Calendar
- `/history` – показать последние 10 завершённых встреч
- `/set_reminder <минуты>` – установить время напоминания (от 1 до 60)

## Установка и запуск

1. **Клонируйте репозиторий**  
   `https://github.com/Balalon-code/CalendarAlertBot.git`

2. **Создайте виртуальное окружение**  
   `python -m venv .venv`

3. **Активируйте окружение и установите зависимости**  
   - Windows: `.venv\Scripts\activate`  
   - Linux/Mac: `source .venv/bin/activate`  
   Затем: `pip install -r requirements.txt`

4. **Настройте переменные окружения**  
   Создайте файл `.env` в корне проекта и добавьте:

TELEGRAM_TOKEN=ваш_токен_бота
GOOGLE_CLIENT_ID=ваш_google_client_id
GOOGLE_CLIENT_SECRET=ваш_google_client_secret
REDIRECT_URI=http://localhost:8080/oauth2callback

5. **Настройте Google Cloud Console**  
- Создайте проект и включите Google Calendar API.
- Создайте OAuth 2.0 Client ID (тип "Desktop app").
- Добавьте `http://localhost:8080/oauth2callback` в список разрешённых URI перенаправления.

6. **Запустите бота**  
`python main.py`

## Примечания

- Все токены и настройки хранятся в SQLite базе данных (`database.db`), которая создаётся автоматически.
- Для работы OAuth необходим доступ к интернету и разрешение на чтение календаря.
- Бот работает в фоновом режиме, проверяя события каждые 2 минуты.

## Лицензия

Проект создан в учебных целях.
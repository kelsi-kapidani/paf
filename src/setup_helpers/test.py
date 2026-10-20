from telegram_notifier import send_telegram_notification

test_slots = [
    {"date": "21.10.2026", "time": "11:55"},
    {"date": "22.10.2026", "time": "09:30"},
    {"date": "22.10.2026", "time": "10:15"},
    {"date": "23.10.2026", "time": "08:45"},
    {"date": "23.10.2026", "time": "11:30"},
    {"date": "24.10.2026", "time": "12:00"}
]

send_telegram_notification(test_slots)
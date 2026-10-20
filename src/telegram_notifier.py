import os
import requests

BASE_URL = "https://termine.staedteregion-aachen.de/auslaenderamt/"


def send_telegram_notification(slots):
    if not slots:
        return

    bot_token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    # Display at most 5 appointments
    displayed_slots = slots[:5]

    if len(slots) > 5:
        message += f"\n... and {len(slots) - 5} more appointments.\n"

    message = (
        "🚨 APPOINTMENTS AVAILABLE!\n\n"
        "RWTH Studenten - Aachen\n\n"
        f"Found {len(slots)} available appointments!\n\n"
    )

    for index, slot in enumerate(displayed_slots, start=1):
        message += (
            f"{index}. 📅 {slot['date']} "
            f"🕒 {slot['time']}\n"
        )

    if len(slots) > 5:
        message += f"\nAnd {len(slots) - 5} more appointments!\n"

    message += f"\n🔗 Book here:\n{BASE_URL}"

    response = requests.post(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        data={
            "chat_id": chat_id,
            "text": message
        },
        timeout=15
    )

    response.raise_for_status()

    if not response.json().get("ok"):
        raise RuntimeError("Telegram message failed")

    print("Telegram notification sent!")
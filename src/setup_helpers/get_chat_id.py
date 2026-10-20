import os
import requests

token = os.environ["TELEGRAM_BOT_TOKEN"]

response = requests.get(
    f"https://api.telegram.org/bot{token}/getUpdates",
    timeout=15
)

response.raise_for_status()

for update in response.json()["result"]:
    message = update.get("message")

    if message:
        print("Chat ID:", message["chat"]["id"])

for update in response.json()["result"]:
    post = update.get("channel_post")

    if post:
        print("Channel:", post["chat"]["title"])
        print("Channel ID:", post["chat"]["id"])
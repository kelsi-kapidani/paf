import json
import time
from pathlib import Path
from check_available import check_once
from telegram_notifier import send_telegram_notification


NORMAL_INTERVAL = 60       # 1 minute
AVAILABLE_INTERVAL = 600   # 10 minutes
ERROR_INTERVAL = 300       # 5 minutes

HISTORY_FILE = Path(__file__).with_name("last_slots.json")


def load_history():
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return []


def save_history(slots):
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(slots, file, indent=2)


def main():
    previous_slots = load_history()

    try:
        while True:
            try:
                status, slots = check_once()

                if status == "AVAILABLE":

                    # Sort to prevent different ordering from triggering false notifications
                    current_slots = sorted(
                        slots,
                        key=lambda x: (x["date"], x["time"])
                    )

                    if current_slots != previous_slots:
                        print("Appointment list changed!")

                        send_telegram_notification(current_slots)

                        save_history(current_slots)
                        previous_slots = current_slots

                    else:
                        print("Same appointments as before.")

                    wait_time = AVAILABLE_INTERVAL

                elif status == "UNAVAILABLE":
                    print("No appointments available.")

                    if previous_slots:
                        previous_slots = []
                        save_history([])

                    wait_time = NORMAL_INTERVAL

                else:
                    print("Unknown website response.")
                    wait_time = ERROR_INTERVAL

            except Exception as error:
                print(f"Error: {error}")
                wait_time = ERROR_INTERVAL

            print(f"Next check in {wait_time} seconds.")
            time.sleep(wait_time)

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


if __name__ == "__main__":
    main()

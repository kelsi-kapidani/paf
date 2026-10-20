import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urlparse


BASE_URL = "https://termine.staedteregion-aachen.de/auslaenderamt/"

LOCATION_URL = (
    BASE_URL + "location?"
    "mdt=95&select_cnc=1"
    "&cnc-341=0&cnc-361=0&cnc-372=0&cnc-373=0"
    "&cnc-359=0&cnc-353=0&cnc-367=0&cnc-342=0"
    "&cnc-368=0&cnc-345=0&cnc-344=1&cnc-347=0"
    "&cnc-350=0&cnc-346=0&cnc-338=0&cnc-339=0"
    "&cnc-354=0&cnc-355=0&cnc-362=0&cnc-358=0"
)

POST_URL = (
    BASE_URL + "location?"
    "mdt=95&select_cnc=1&cnc-344=1"
)


# Extract all available appointments
def extract_available_slots(soup):
    available_slots = []

    forms = soup.select("form.suggestion_form")

    for form in forms:

        button = form.select_one(
            "button.suggest_btn[type='submit']"
        )

        if button is None or button.has_attr("disabled"):
            continue

        date_input = form.find("input", {"name": "date"})

        if date_input is None:
            continue

        raw_date = date_input.get("value")
        appointment_time = button.get_text(strip=True)

        try:
            date = datetime.strptime(raw_date, "%Y%m%d")
        except (TypeError, ValueError):
            continue

        available_slots.append({
            "date": date.strftime("%d.%m.%Y"),
            "time": appointment_time
        })

    return available_slots


# Determine the availability status
def is_available(soup):
    page_text = soup.get_text(" ", strip=True)

    if "Kein gültiger Mandant gefunden" in page_text:
        return "UNKNOWN"

    if "Schritt 4 von 6" not in page_text:
        return "UNKNOWN"

    if "Kein freier Termin verfügbar" in page_text:
        return "UNAVAILABLE"

    slots = extract_available_slots(soup)

    if slots:
        return "AVAILABLE"

    return "UNKNOWN"


# Run one complete appointment check
def check_once():

    with requests.Session() as session:

        # Step 1: Visit starting page
        response = session.get(BASE_URL, timeout=15)
        response.raise_for_status()

        # Step 2: Navigate to category selection
        response = session.get(
            BASE_URL + "select2?md=1",
            timeout=15
        )
        response.raise_for_status()

        # Step 3: Request selected location page
        response = session.get(LOCATION_URL, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        page_text = soup.get_text(" ", strip=True)

        if (
            "Schritt 3 von 6" not in page_text
            or "Standortauswahl" not in page_text
        ):
            raise ValueError("Unexpected location page")

        # Step 4: Extract form data
        button = soup.find("input", id="WeiterButton")

        if button is None:
            raise ValueError("Weiter button not found")

        form = button.find_parent("form")

        if form is None:
            raise ValueError("Location form not found")

        payload = {}

        for field in form.find_all("input"):
            name = field.get("name")
            field_type = field.get("type", "").lower()

            if name and field_type in ("hidden", "submit"):
                payload[name] = field.get("value", "")

        # Step 5: Submit location selection
        suggest_response = session.post(
            POST_URL,
            data=payload,
            timeout=15
        )

        suggest_response.raise_for_status()

        if not urlparse(suggest_response.url).path.endswith("/suggest"):
            raise ValueError("Did not reach appointment page")

        # Step 6: Parse availability page
        suggest_soup = BeautifulSoup(
            suggest_response.text,
            "html.parser"
        )

        # Step 7: Detect availability
        status = is_available(suggest_soup)

        slots = []

        if status == "AVAILABLE":
            slots = extract_available_slots(suggest_soup)

        # Return results to monitor.py
        return status, slots


if __name__ == "__main__":

    status, slots = check_once()

    print("Status:", status)
    print("Appointments found:", len(slots))

    for slot in slots[:5]:
        print(f"Date: {slot['date']} | Time: {slot['time']}")
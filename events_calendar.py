import datetime
import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]
CREDENTIALS_FILE = os.path.join(os.path.dirname(__file__), "credentials.json")
TOKEN_FILE = os.path.join(os.path.dirname(__file__), "token.json")

# Confirmed 2026 events with fixed dates
# Annual events without a fixed date use date=None and month= for seasonal display
EVENTS = [
    {
        "name": "Wind of Hope 5K",
        "date": datetime.date(2026, 6, 28),
        "month": 6,
        "type": "Corrida 5k",
        "url": "https://racecaribbean.com/events",
        "annual": True,
    },
    {
        "name": '"More Than An Athlete" Charity 5K',
        "date": datetime.date(2026, 7, 4),
        "month": 7,
        "type": "Corrida 5k",
        "url": "https://racecaribbean.com/events",
        "annual": True,
    },
    {
        "name": "Robert Hamaty Memorial 5K",
        "date": datetime.date(2026, 9, 27),
        "month": 9,
        "type": "Corrida 5k",
        "url": "https://racecaribbean.com/events",
        "annual": True,
    },
    {
        "name": "LASCO Adventist 10K",
        "date": datetime.date(2026, 11, 8),
        "month": 11,
        "type": "Corrida 10k",
        "url": "https://caymanactive.com/events/",
        "annual": True,
    },
    {
        "name": "Cayman Islands Marathon & Half Marathon",
        "date": datetime.date(2026, 12, 6),
        "month": 12,
        "type": "Maratona / Meia maratona",
        "url": "https://www.caymanislandsmarathon.com/",
        "annual": True,
    },
    # Annual recurring — date TBD each year
    {
        "name": "Stride Against Cancer Half Marathon",
        "date": None,
        "month": 2,
        "type": "Meia maratona",
        "url": "https://racecaribbean.com/events",
        "annual": True,
    },
    {
        "name": "Deputy Governor's 5K Challenge",
        "date": None,
        "month": 3,
        "type": "Corrida 5k",
        "url": "https://racecaribbean.com/events",
        "annual": True,
    },
    {
        "name": "Flowers Sea Swim",
        "date": None,
        "month": 5,
        "type": "Natação aberta",
        "url": "https://racecaribbean.com/events",
        "annual": True,
    },
    {
        "name": "Mercuryman Triathlon (half iron distance)",
        "date": None,
        "month": 9,
        "type": "Triatlon",
        "url": "https://mercurymantri.com/",
        "annual": True,
    },
    {
        "name": "OGIER Stroke & Stride",
        "date": None,
        "month": 10,
        "type": "Natação + corrida",
        "url": "https://www.triathlon.ky/events",
        "annual": True,
    },
    {
        "name": "McGrath Tonner Duathlon",
        "date": None,
        "month": 11,
        "type": "Duatlon",
        "url": "https://www.triathlon.ky/events",
        "annual": True,
    },
    {
        "name": "MUFG Investor Services Triathlon",
        "date": None,
        "month": 11,
        "type": "Triatlon",
        "url": "https://www.triathlon.ky/events",
        "annual": True,
    },
]


def get_upcoming_events(days: int = 30) -> list:
    today = datetime.date.today()
    cutoff = today + datetime.timedelta(days=days)
    upcoming = []
    for event in EVENTS:
        if event["date"] is not None and today <= event["date"] <= cutoff:
            days_away = (event["date"] - today).days
            upcoming.append({**event, "days_away": days_away})
    return sorted(upcoming, key=lambda e: e["date"])


def _get_calendar_credentials():
    from google_auth_oauthlib.flow import InstalledAppFlow
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
    return creds


def add_event_to_calendar(event: dict) -> bool:
    if event.get("date") is None:
        return False
    creds = _get_calendar_credentials()
    if not creds:
        return False
    service = build("calendar", "v3", credentials=creds)
    date_str = event["date"].isoformat()
    body = {
        "summary": f"🏆 {event['name']}",
        "description": f"{event['type']}\nInscrições: {event['url']}",
        "start": {"date": date_str},
        "end": {"date": date_str},
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "email", "minutes": 14 * 24 * 60},
                {"method": "popup", "minutes": 14 * 24 * 60},
            ],
        },
    }
    service.events().insert(calendarId="primary", body=body).execute()
    return True


if __name__ == "__main__":
    upcoming = get_upcoming_events(90)
    if upcoming:
        print("Próximos eventos (90 dias):")
        for e in upcoming:
            print(f"  {e['date']} — {e['name']} ({e['type']}) — {e['days_away']} dias")
    else:
        print("Nenhum evento confirmado nos próximos 90 dias.")

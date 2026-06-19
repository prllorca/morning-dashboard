# Sports & Weather Widget — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a 7-day sports recommendation widget to Pedro's Morning Dashboard that uses Windy API for wind/wave data, recommends activities per day, and alerts for kitesurf/dive conditions and upcoming Cayman race events with Google Calendar integration.

**Architecture:** Two new Python modules (`events_calendar.py` for the curated event list + GCal integration, `sports_widget.py` for the Windy API fetch + recommendation engine) feed data to an updated `preview.html` that renders an alert banner at the top and two new cards ("Esportes da Semana" and "Próximos Eventos"). Existing `weather.py` and `calendar_module.py` are not modified.

**Tech Stack:** Python 3.12, `requests` library (already installed), Windy Point Forecast API (free tier), Google Calendar API v3 (existing credentials), vanilla HTML/CSS/JS (no new frameworks).

## Global Constraints

- Python 3.12, Windows 11 PowerShell environment
- All paths relative to `C:\Users\pedro\projects\ClaudeCode\morning-dashboard\`
- Windy API base URL: `https://api.windy.com/api/point-forecast/v2`
- Cayman Islands coordinates: lat `19.2869`, lon `-81.3674`
- Google Calendar uses existing `credentials.json` + `token.json` — no new OAuth
- Dashboard dark theme: background `#0f1117`, card `#1e2130`, border `#2d3148`
- Alert banner color: `#f59e0b` (amber)
- Weekend = Saturday + Sunday only (kitesurf, diving, wakeboard)
- All prices/distances in spec are for reference only — not rendered in dashboard

---

### Task 0: Get Windy API Key

**Files:**
- Create: `windy_api_key.txt` (gitignored — for reference only; key goes in `sports_widget.py`)

**Interfaces:**
- Produces: `WINDY_API_KEY` string used in Task 2

- [ ] **Step 1: Register for Windy API**

  Open your browser and go to: `https://api.windy.com/keys`

  - Sign up for a free account (or log in if you already have one)
  - Click **"New Key"**
  - Give it a name like `morning-dashboard`
  - Select plan: **Free** (500 calls/day — more than enough)
  - Copy the API key shown on screen (looks like: `AbCd1234EfGh5678IjKl`)

- [ ] **Step 2: Verify the key works**

  Run this in PowerShell (replace `YOUR_KEY_HERE` with your actual key):

  ```powershell
  $body = '{"lat":19.2869,"lon":-81.3674,"model":"gfs","parameters":["wind","waves","ptype"],"levels":["surface"],"key":"YOUR_KEY_HERE"}'
  Invoke-RestMethod -Uri "https://api.windy.com/api/point-forecast/v2" -Method POST -Body $body -ContentType "application/json" | ConvertTo-Json
  ```

  Expected: JSON response with arrays of forecast data (not an error message).

- [ ] **Step 3: Save key for implementation**

  Keep the key handy — you'll paste it into `sports_widget.py` in Task 2.

---

### Task 1: Create `events_calendar.py`

**Files:**
- Create: `events_calendar.py`

**Interfaces:**
- Produces:
  - `EVENTS: list[dict]` — each dict has keys: `name` (str), `date` (datetime.date or None), `month` (int), `type` (str), `url` (str), `annual` (bool)
  - `get_upcoming_events(days: int) -> list[dict]` — returns events within `days` days from today, sorted by date
  - `add_event_to_calendar(event: dict) -> bool` — creates Google Calendar all-day event, returns True on success

- [ ] **Step 1: Create the file with the events list**

  Create `events_calendar.py` with this content:

  ```python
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
          "name": "\"More Than An Athlete\" Charity 5K",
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
      creds = None
      if os.path.exists(TOKEN_FILE):
          creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
      if not creds or not creds.valid:
          if creds and creds.expired and creds.refresh_token:
              creds.refresh(Request())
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
  ```

- [ ] **Step 2: Run to verify events list works**

  ```powershell
  python events_calendar.py
  ```

  Expected output (today is 2026-06-19, so Wind of Hope in 9 days should appear):
  ```
  Próximos eventos (90 dias):
    2026-06-28 — Wind of Hope 5K (Corrida 5k) — 9 dias
    2026-07-04 — "More Than An Athlete" Charity 5K (Corrida 5k) — 15 dias
    2026-09-27 — Robert Hamaty Memorial 5K (Corrida 5k) — 100 dias
  ```
  (Events beyond 90 days won't appear — that's correct.)

- [ ] **Step 3: Fix Google Calendar scope — update `token.json`**

  The existing `token.json` was created with `calendar.readonly` scope. We now need write access to create events. Delete the old token so it regenerates with the new scope:

  ```powershell
  Remove-Item "C:\Users\pedro\projects\ClaudeCode\morning-dashboard\token.json"
  python events_calendar.py
  ```

  A browser window will open asking you to sign in to Google again. Complete the flow. The new `token.json` will have write access.

- [ ] **Step 4: Test Google Calendar event creation**

  Open a Python shell:
  ```powershell
  python
  ```

  Then paste:
  ```python
  from events_calendar import add_event_to_calendar, EVENTS
  # Test with the Marathon (Dec 6)
  marathon = next(e for e in EVENTS if "Marathon" in e["name"] and e["date"] is not None)
  result = add_event_to_calendar(marathon)
  print("Created:", result)
  exit()
  ```

  Expected: `Created: True`

  Then open Google Calendar in your browser and verify the event "🏆 Cayman Islands Marathon & Half Marathon" appears on December 6, 2026 with a 14-day reminder.

  After confirming, delete that test event from Google Calendar manually (so you don't have a duplicate when the dashboard adds it later).

---

### Task 2: Create `sports_widget.py`

**Files:**
- Create: `sports_widget.py`

**Interfaces:**
- Consumes:
  - `WINDY_API_KEY` (str) — paste your key from Task 0
  - `get_upcoming_events(days=30)` from `events_calendar.py`
- Produces:
  - `get_sports_data() -> dict` with keys:
    - `"forecast"`: list of 7 dicts, one per day, each with: `date` (datetime.date), `day_name` (str), `is_weekend` (bool), `temp_max` (float), `wind_kmh` (float), `wave_height` (float), `rain_pct` (float), `weather_icon` (str emoji), `sports` (list of str emoji + name)
    - `"alerts"`: list of str messages (may be empty)
    - `"upcoming_events"`: list of dicts from `get_upcoming_events(30)`

- [ ] **Step 1: Create `sports_widget.py`**

  Paste your Windy API key where it says `YOUR_WINDY_API_KEY_HERE`:

  ```python
  import datetime
  import requests
  from events_calendar import get_upcoming_events

  WINDY_API_KEY = "YOUR_WINDY_API_KEY_HERE"
  WINDY_URL = "https://api.windy.com/api/point-forecast/v2"
  LAT = 19.2869
  LON = -81.3674

  WEATHER_ICONS = {
      "rain": "🌧️",
      "snow": "❄️",
      "wind": "💨",
      "clear": "☀️",
      "clouds": "⛅",
  }

  DAYS_PT = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


  def _fetch_windy() -> dict:
      payload = {
          "lat": LAT,
          "lon": LON,
          "model": "gfs",
          "parameters": ["wind", "windGust", "ptype", "waves", "temp"],
          "levels": ["surface"],
          "key": WINDY_API_KEY,
      }
      response = requests.post(WINDY_URL, json=payload, timeout=10)
      response.raise_for_status()
      return response.json()


  def _kmh(ms: float) -> float:
      return round(ms * 3.6, 1)


  def _aggregate_days(data: dict) -> list:
      """Aggregate hourly Windy data into daily summaries for 7 days."""
      timestamps = data.get("ts", [])
      wind_u = data.get("wind_u-surface", [])
      wind_v = data.get("wind_v-surface", [])
      waves = data.get("waves_height-surface", [0] * len(timestamps))
      ptype = data.get("ptype-surface", [0] * len(timestamps))
      temp = data.get("temp-surface", [])

      today = datetime.date.today()
      days = {}

      for i, ts in enumerate(timestamps):
          dt = datetime.datetime.utcfromtimestamp(ts / 1000)
          day = dt.date()
          if day < today or (day - today).days >= 7:
              continue
          if day not in days:
              days[day] = {"wind_speeds": [], "wave_heights": [], "rain_counts": 0, "total": 0, "temps": []}
          speed_ms = (wind_u[i] ** 2 + wind_v[i] ** 2) ** 0.5 if i < len(wind_u) else 0
          days[day]["wind_speeds"].append(_kmh(speed_ms))
          days[day]["wave_heights"].append(waves[i] if i < len(waves) else 0)
          days[day]["rain_counts"] += 1 if (ptype[i] > 0 if i < len(ptype) else False) else 0
          days[day]["total"] += 1
          if i < len(temp):
              days[day]["temps"].append(temp[i] - 273.15)

      result = []
      for offset in range(7):
          day = today + datetime.timedelta(days=offset)
          d = days.get(day, {})
          wind_speeds = d.get("wind_speeds", [0])
          wave_heights = d.get("wave_heights", [0])
          total = d.get("total", 1) or 1
          rain_pct = round(d.get("rain_counts", 0) / total * 100)
          wind_avg = round(sum(wind_speeds) / len(wind_speeds), 1)
          wave_avg = round(sum(wave_heights) / len(wave_heights), 2)
          temp_max = round(max(d.get("temps", [29])))

          if rain_pct > 50:
              icon = "🌧️"
          elif wind_avg > 25:
              icon = "💨"
          elif rain_pct > 20:
              icon = "⛅"
          else:
              icon = "☀️"

          result.append({
              "date": day,
              "day_name": DAYS_PT[day.weekday()],
              "is_weekend": day.weekday() >= 5,
              "temp_max": temp_max,
              "wind_kmh": wind_avg,
              "wave_height": wave_avg,
              "rain_pct": rain_pct,
              "weather_icon": icon,
          })
      return result


  def _recommend_sports(day: dict) -> list:
      sports = []
      wind = day["wind_kmh"]
      waves = day["wave_height"]
      rain = day["rain_pct"]
      weekend = day["is_weekend"]

      # Weekend-only sports
      if weekend:
          if 18 <= wind <= 35 and rain <= 50:
              sports.append("🪁 Kitesurf")
          if waves <= 0.5 and rain <= 30:
              sports.append("🤿 Mergulho")
          if waves <= 0.3 and wind <= 20:
              sports.append("🏄 Wakeboard")

      # Any-day sports
      if rain <= 40 and wind <= 25:
          sports.append("🏃 Corrida")
      if rain <= 40 and wind <= 30:
          sports.append("🚴 Pedal")
      if waves <= 0.8 and rain <= 50:
          sports.append("🏊 Natação")

      return sports


  def _build_alerts(forecast: list, upcoming_events: list) -> list:
      alerts = []

      # Kitesurf alert — any day this week with ideal wind
      kite_days = [d for d in forecast if 18 <= d["wind_kmh"] <= 35 and d["rain_pct"] <= 50]
      if kite_days:
          best = max(kite_days, key=lambda d: d["wind_kmh"])
          alerts.append(f"🪁 Vento {best['wind_kmh']} km/h previsto {best['day_name']} — condições de kitesurf em Barkers!")

      # Dive/wakeboard alert — calm sea on weekend
      calm_weekends = [d for d in forecast if d["is_weekend"] and d["wave_height"] <= 0.5]
      if calm_weekends:
          day = calm_weekends[0]
          alerts.append(f"🤿 Mar calmo no {day['day_name']} — ótimo para mergulho ou wakeboard!")

      # Event alerts
      for event in upcoming_events:
          alerts.append(f"🏆 {event['name']} em {event['days_away']} dias — {event['url']}")

      return alerts


  def get_sports_data() -> dict:
      raw = _fetch_windy()
      forecast = _aggregate_days(raw)
      for day in forecast:
          day["sports"] = _recommend_sports(day)
      upcoming = get_upcoming_events(30)
      alerts = _build_alerts(forecast, upcoming)
      return {
          "forecast": forecast,
          "alerts": alerts,
          "upcoming_events": upcoming,
      }


  if __name__ == "__main__":
      data = get_sports_data()
      print("=== ALERTAS ===")
      for a in data["alerts"]:
          print(" ", a)
      print("\n=== PREVISÃO 7 DIAS ===")
      for d in data["forecast"]:
          we = " [FDS]" if d["is_weekend"] else ""
          print(f"  {d['day_name']} {d['date']}{we}: {d['weather_icon']} {d['temp_max']}°C  💨{d['wind_kmh']}km/h  🌊{d['wave_height']}m  🌧{d['rain_pct']}%")
          print(f"    → {', '.join(d['sports']) if d['sports'] else 'Sem recomendação'}")
  ```

- [ ] **Step 2: Run to verify forecast and recommendations work**

  ```powershell
  python sports_widget.py
  ```

  Expected: 7 lines of forecast with weather data and sport recommendations. If you see `401 Unauthorized`, the Windy API key is wrong — double-check Task 0 Step 2.

  Example of healthy output:
  ```
  === ALERTAS ===
    🪁 Vento 22.3 km/h previsto Sábado — condições de kitesurf em Barkers!
    🏆 Wind of Hope 5K em 9 dias — https://racecaribbean.com/events

  === PREVISÃO 7 DIAS ===
    Quinta 2026-06-19: ☀️ 30°C  💨19.2km/h  🌊0.3m  🌧10%
      → 🏃 Corrida, 🚴 Pedal, 🏊 Natação
    Sexta 2026-06-20: ⛅ 29°C  💨22.1km/h  🌊0.4m  🌧25%
      → 🏃 Corrida, 🚴 Pedal, 🏊 Natação
    Sábado 2026-06-21 [FDS]: ☀️ 30°C  💨23.5km/h  🌊0.2m  🌧5%
      → 🪁 Kitesurf, 🤿 Mergulho, 🏄 Wakeboard, 🏃 Corrida, 🚴 Pedal, 🏊 Natação
  ```

---

### Task 3: Update `preview.html`

**Files:**
- Modify: `preview.html`

**Interfaces:**
- Consumes: `get_sports_data()` from `sports_widget.py` (data embedded as JSON in the HTML via a Python script, or loaded inline for now as static demo)

**Note:** At this stage `preview.html` is a static file. We'll embed the sports data as a hardcoded JSON block inside a `<script>` tag for the preview, then in a future task wire it to a Python server. The HTML + JS will be written to handle real data when the server is ready.

- [ ] **Step 1: Add CSS styles for the new components**

  In `preview.html`, find the closing `</style>` tag (line 221) and insert these styles just before it:

  ```css
      /* Alert Banner */
      .alert-banner {
        margin-bottom: 20px;
      }
      .alert-item {
        background: #f59e0b;
        color: #1a1200;
        border-radius: 10px;
        padding: 12px 18px;
        font-size: 0.9rem;
        font-weight: 500;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .alert-item a {
        color: #1a1200;
        text-decoration: underline;
        margin-left: auto;
        font-size: 0.8rem;
        white-space: nowrap;
      }

      /* Sports Week Card */
      .sports-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 8px;
        margin-top: 4px;
      }
      .sports-day {
        background: #161b2e;
        border-radius: 10px;
        padding: 10px 6px;
        text-align: center;
        border: 1px solid #2d3148;
        min-width: 0;
      }
      .sports-day.weekend {
        background: #1a2040;
        border-color: #3b4268;
      }
      .sports-day-name {
        font-size: 0.6rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #64748b;
        margin-bottom: 4px;
      }
      .sports-day-date {
        font-size: 0.65rem;
        color: #475569;
        margin-bottom: 6px;
      }
      .sports-weather-icon {
        font-size: 1.2rem;
        margin-bottom: 2px;
      }
      .sports-temp {
        font-size: 0.75rem;
        font-weight: 600;
        color: #60a5fa;
        margin-bottom: 2px;
      }
      .sports-wind {
        font-size: 0.65rem;
        color: #64748b;
        margin-bottom: 6px;
      }
      .sports-icons {
        font-size: 0.85rem;
        line-height: 1.6;
      }
      .no-sport {
        font-size: 0.65rem;
        color: #374151;
        margin-top: 4px;
      }

      /* Events Card */
      .event-list-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
        border-bottom: 1px solid #2d3148;
      }
      .event-list-item:last-child { border-bottom: none; }
      .event-badge {
        font-size: 0.65rem;
        padding: 2px 7px;
        border-radius: 99px;
        background: #1e3a5f;
        color: #60a5fa;
        white-space: nowrap;
      }
      .event-list-name {
        font-size: 0.88rem;
        flex: 1;
      }
      .event-list-date {
        font-size: 0.75rem;
        color: #64748b;
        white-space: nowrap;
      }
      .event-cal-btn {
        background: #1e3a5f;
        color: #60a5fa;
        border: none;
        border-radius: 6px;
        padding: 4px 8px;
        font-size: 0.7rem;
        cursor: pointer;
        white-space: nowrap;
      }
      .event-cal-btn:hover { background: #2a4f7a; }
      .events-footer {
        margin-top: 12px;
        font-size: 0.72rem;
        color: #475569;
      }
      .events-footer a { color: #60a5fa; text-decoration: none; }
  ```

- [ ] **Step 2: Add the alert banner and sports cards to the HTML body**

  In `preview.html`, find the line `<!-- DAILY DIGEST -->` (line 230) and insert this block ABOVE it:

  ```html
  <!-- SPORTS ALERTS BANNER -->
  <div class="alert-banner" id="alert-banner"></div>

  ```

  Then find the closing `</div>` of the grid (the last `</div>` before `</body>`, currently line 431) and insert these two new cards INSIDE the grid div, after the News card:

  ```html
    <!-- SPORTS WEEK -->
    <div class="card" style="grid-column: 1 / -1;">
      <h2>🏄 Esportes da Semana</h2>
      <div class="sports-grid" id="sports-grid">
        <div style="color:#475569;font-size:0.8rem;">Carregando previsão...</div>
      </div>
    </div>

    <!-- UPCOMING EVENTS -->
    <div class="card">
      <h2>🏆 Próximos Eventos</h2>
      <div id="events-list">
        <div style="color:#475569;font-size:0.8rem;">Carregando eventos...</div>
      </div>
      <div class="events-footer">
        Ver calendário completo:
        <a href="https://racecaribbean.com/events" target="_blank">racecaribbean.com</a> ·
        <a href="https://caymanactive.com/events/" target="_blank">caymanactive.com</a>
      </div>
    </div>
  ```

- [ ] **Step 3: Add the JavaScript data block and renderer**

  Just before the closing `</body>` tag, insert:

  ```html
  <script>
  // ── Static demo data — replace with Python-generated JSON in production ──
  const SPORTS_DATA = {
    alerts: [
      "🪁 Vento 22 km/h previsto Sábado — condições de kitesurf em Barkers!",
      "🤿 Mar calmo no Domingo — ótimo para mergulho ou wakeboard!",
      "🏆 Wind of Hope 5K em 9 dias — https://racecaribbean.com/events"
    ],
    forecast: [
      { day_name: "Quinta",  date: "2026-06-19", is_weekend: false, temp_max: 30, wind_kmh: 19.2, wave_height: 0.3, rain_pct: 10,  weather_icon: "☀️",  sports: ["🏃 Corrida", "🚴 Pedal", "🏊 Natação"] },
      { day_name: "Sexta",   date: "2026-06-20", is_weekend: false, temp_max: 29, wind_kmh: 22.1, wave_height: 0.4, rain_pct: 25,  weather_icon: "⛅",  sports: ["🏃 Corrida", "🚴 Pedal", "🏊 Natação"] },
      { day_name: "Sábado",  date: "2026-06-21", is_weekend: true,  temp_max: 30, wind_kmh: 23.5, wave_height: 0.2, rain_pct: 5,   weather_icon: "☀️",  sports: ["🪁 Kitesurf", "🤿 Mergulho", "🏄 Wakeboard", "🏃 Corrida", "🚴 Pedal", "🏊 Natação"] },
      { day_name: "Domingo", date: "2026-06-22", is_weekend: true,  temp_max: 31, wind_kmh: 18.0, wave_height: 0.2, rain_pct: 5,   weather_icon: "☀️",  sports: ["🤿 Mergulho", "🏄 Wakeboard", "🏃 Corrida", "🚴 Pedal", "🏊 Natação"] },
      { day_name: "Segunda", date: "2026-06-23", is_weekend: false, temp_max: 29, wind_kmh: 15.0, wave_height: 0.5, rain_pct: 40,  weather_icon: "⛅",  sports: ["🏃 Corrida", "🚴 Pedal"] },
      { day_name: "Terça",   date: "2026-06-24", is_weekend: false, temp_max: 27, wind_kmh: 12.0, wave_height: 0.6, rain_pct: 60,  weather_icon: "🌧️", sports: ["🚴 Pedal"] },
      { day_name: "Quarta",  date: "2026-06-25", is_weekend: false, temp_max: 28, wind_kmh: 14.0, wave_height: 0.4, rain_pct: 30,  weather_icon: "⛅",  sports: ["🏃 Corrida", "🚴 Pedal", "🏊 Natação"] }
    ],
    upcoming_events: [
      { name: "Wind of Hope 5K", date: "2026-06-28", type: "Corrida 5k", url: "https://racecaribbean.com/events", days_away: 9 },
      { name: '"More Than An Athlete" Charity 5K', date: "2026-07-04", type: "Corrida 5k", url: "https://racecaribbean.com/events", days_away: 15 }
    ]
  };

  function renderAlerts(alerts) {
    const banner = document.getElementById("alert-banner");
    if (!alerts.length) { banner.style.display = "none"; return; }
    banner.innerHTML = alerts.map(a => {
      const urlMatch = a.match(/https?:\/\/\S+/);
      const text = urlMatch ? a.replace(urlMatch[0], "").trim() : a;
      const link = urlMatch ? `<a href="${urlMatch[0]}" target="_blank">Ver / Inscrever →</a>` : "";
      return `<div class="alert-item">${text}${link}</div>`;
    }).join("");
  }

  function renderSportsGrid(forecast) {
    const grid = document.getElementById("sports-grid");
    grid.innerHTML = forecast.map(d => `
      <div class="sports-day ${d.is_weekend ? "weekend" : ""}">
        <div class="sports-day-name">${d.day_name.slice(0,3)}</div>
        <div class="sports-day-date">${d.date.slice(5)}</div>
        <div class="sports-weather-icon">${d.weather_icon}</div>
        <div class="sports-temp">${d.temp_max}°C</div>
        <div class="sports-wind">💨 ${d.wind_kmh}</div>
        <div class="sports-icons">
          ${d.sports.length ? d.sports.map(s => s.split(" ")[0]).join("<br>") : '<span class="no-sport">—</span>'}
        </div>
      </div>
    `).join("");
  }

  function renderEvents(events) {
    const list = document.getElementById("events-list");
    if (!events.length) {
      list.innerHTML = '<div style="color:#475569;font-size:0.85rem;">Nenhum evento confirmado nos próximos 30 dias.</div>';
      return;
    }
    list.innerHTML = events.map(e => `
      <div class="event-list-item">
        <span class="event-badge">${e.type}</span>
        <span class="event-list-name">${e.name}</span>
        <span class="event-list-date">${e.date} · ${e.days_away}d</span>
        <button class="event-cal-btn" onclick="window.open('${e.url}','_blank')">📅 Inscrever</button>
      </div>
    `).join("");
  }

  renderAlerts(SPORTS_DATA.alerts);
  renderSportsGrid(SPORTS_DATA.forecast);
  renderEvents(SPORTS_DATA.upcoming_events);
  </script>
  ```

- [ ] **Step 4: Open the dashboard and verify it renders correctly**

  ```powershell
  Start-Process "C:\Users\pedro\projects\ClaudeCode\morning-dashboard\preview.html"
  ```

  Verify:
  - Amber alert banners appear at the top with kitesurf and event alerts
  - 7-day sports grid shows all days with weather icons, temperature, and sport emoji
  - Weekend days (Sábado/Domingo) have a lighter background
  - "Próximos Eventos" card shows the Wind of Hope 5K and Charity 5K with "📅 Inscrever" buttons
  - Footer links to racecaribbean.com and caymanactive.com are clickable

---

### Task 4: End-to-End Integration Test

**Files:**
- No new files — testing the full pipeline

**Interfaces:**
- Consumes: `get_sports_data()` from `sports_widget.py`

- [ ] **Step 1: Run the full pipeline and verify live data flows**

  ```powershell
  python sports_widget.py
  ```

  Confirm: real wind speed, wave height, and rain percentages appear (not zeros). Real sports recommendations based on live Cayman conditions.

- [ ] **Step 2: Confirm Google Calendar write access**

  ```powershell
  python
  ```
  ```python
  from events_calendar import get_upcoming_events
  events = get_upcoming_events(30)
  print(f"Found {len(events)} events in next 30 days")
  for e in events:
      print(f"  {e['date']} — {e['name']}")
  exit()
  ```

  Expected: lists upcoming events without errors.

- [ ] **Step 3: Final visual check**

  Open `preview.html` in the browser. Confirm:
  - All 4 original cards still display correctly (no regressions)
  - Alert banner is visible
  - Sports grid spans full width
  - Events card shows correctly

  If anything looks broken, check the browser console (F12 → Console) for JavaScript errors.

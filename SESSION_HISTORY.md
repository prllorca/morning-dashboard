# Morning Dashboard — Session History

## Project
Building Pedro's Personal Morning Dashboard — a single-page app showing weather, calendar, news, market data, and sports recommendations.

**GitHub:** https://github.com/prllorca/morning-dashboard
**Stack:** Python 3.12, vanilla HTML/CSS/JS, Windows 11 PowerShell

---

## Completed Modules

### Module 1: Weather (`weather.py`) ✅
- Fetches live weather from Open-Meteo API (free, no API key needed)
- Shows both **Cayman Islands** and **São Paulo**
- Displays: conditions, temperature, feels-like, humidity, wind speed
- Run with: `python weather.py`

### Module 2: Google Calendar (`calendar_module.py`) ✅
- Fetches today's events from Google Calendar API
- Uses OAuth2 with `credentials.json` + `token.json`
- SCOPE: `calendar.readonly`
- Run with: `python calendar_module.py`

### Module 3: Sports & Weather Widget ✅ (completed 2026-06-19)

**New files created:**
- `sports_widget.py` — 7-day forecast via Windy API + sport recommendations per day
- `events_calendar.py` — 12 Cayman sports events + Google Calendar write integration
- `.env` — Windy API key (gitignored)
- `.gitignore` — excludes .env, token.json, credentials.json

**`preview.html` updated with:**
- Alert banner (amber #f59e0b) — fires for kitesurf conditions, calm sea weekends, upcoming events
- Card "Esportes da Semana" — 7-day grid with weather icon, temp, wind, sport emoji recommendations
- Card "Próximos Eventos" — events within 90 days, "📅 Inscrever" button adds to Google Calendar

**Sport recommendation rules (intermediary/advanced):**
| Sport | Condition | Days |
|---|---|---|
| 🪁 Kitesurf (Barkers) | Wind 18–35 km/h, rain ≤50% | Weekends only |
| 🤿 Diving | Waves ≤0.5m, rain ≤30% | Weekends only |
| 🏄 Wakeboard | Waves ≤0.3m, wind ≤20 km/h | Weekends only |
| 🏃 Running | Rain ≤40%, wind ≤25 km/h | Any day |
| 🚴 Cycling | Rain ≤40%, wind ≤30 km/h | Any day |
| 🏊 Swimming | Waves ≤0.8m, rain ≤50% | Any day |

**Data sources:**
- Windy API (Point Forecast v2) — wind (gfs model) + waves (gfsWave model, dual call)
- API key in `.env` as `WINDY_API_KEY`

**Cayman events in events_calendar.py:**
- 5 confirmed 2026 dates (Wind of Hope 5K Jun 28, Charity 5K Jul 4, Hamaty 5K Sep 27, LASCO 10K Nov 8, Cayman Marathon Dec 6)
- 7 annual recurring events (Mercuryman Triathlon, Duathlon, Triathlon, Flowers Sea Swim, etc.)
- Sources: racecaribbean.com, caymanactive.com, caymanislandsmarathon.com, triathlon.ky, mercurymantri.com

**Google Calendar integration:**
- `add_event_to_calendar(event)` creates all-day event with 14-day reminder (email + popup)
- SCOPE: `calendar` (read/write) — token.json regenerated 2026-06-19
- Credentials: existing credentials.json + token.json

---

## Google Cloud Setup — Completed Steps
1. ✅ Project created: `Morning Dashboard` on console.cloud.google.com
2. ✅ Google Calendar API enabled
3. ✅ OAuth 2.0 credentials created (Desktop app type)
4. ✅ Consent screen configured (External, test user: Pedro's Gmail added)
5. ✅ `credentials.json` downloaded and saved in `morning-dashboard` folder
6. ✅ `token.json` regenerated with calendar write scope (2026-06-19)

---

## External APIs
| API | Key location | Notes |
|---|---|---|
| Open-Meteo | None (free, no key) | weather.py |
| Google Calendar | credentials.json + token.json | calendar_module.py, events_calendar.py |
| Windy Point Forecast v2 | .env → WINDY_API_KEY | sports_widget.py |

---

## Key Files

| File | Purpose | Status |
|------|---------|--------|
| `weather.py` | Weather module — Cayman + São Paulo | ✅ |
| `calendar_module.py` | Google Calendar — today's events | ✅ |
| `sports_widget.py` | 7-day sport recommendations via Windy API | ✅ |
| `events_calendar.py` | Cayman events calendar + GCal integration | ✅ |
| `preview.html` | Full dashboard with all cards | ✅ |
| `.env` | Windy API key (gitignored) | ✅ |
| `credentials.json` | Google OAuth credentials (do not delete) | ✅ |
| `token.json` | Google auth token with write scope (do not delete) | ✅ |

---

## Roadmap

| # | Module | Status |
|---|--------|--------|
| 1 | Weather (Cayman + São Paulo) | ✅ Done |
| 2 | Google Calendar — today's events | ✅ Done |
| 3 | Sports & Weather Widget | ✅ Done |
| 4 | Market data (rates, FX, indices) | Pending |
| 5 | News digest | Pending |
| 6 | Python backend server (serve live data to HTML) | Pending |
| 7 | Baby care log integration | Pending (Sep 2026) |
| 8 | Garmin/fitness integration | Pending |

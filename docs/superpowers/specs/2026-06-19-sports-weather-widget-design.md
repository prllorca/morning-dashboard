# Sports & Weather Widget — Design Spec
**Date:** 2026-06-19  
**Project:** Morning Dashboard — Pedro Llorca  
**Status:** Approved for implementation

---

## Overview

Add a sports activity recommendation widget to the Morning Dashboard. The widget fetches a 7-day weather and sea conditions forecast for the Cayman Islands, applies sport-specific rules to recommend the best activities each day, and surfaces alerts for ideal kitesurf/dive conditions and upcoming race events. Events can be added directly to Google Calendar from the dashboard.

---

## Architecture

Three new files, zero changes to existing modules:

```
morning-dashboard/
├── weather.py              ← unchanged
├── calendar_module.py      ← unchanged
├── sports_widget.py        ← NEW: forecast fetch + recommendation engine
├── events_calendar.py      ← NEW: curated event list + Google Calendar integration
└── preview.html            ← UPDATED: banner + sports card
```

`sports_widget.py` is the main module. It imports `events_calendar.py` for the events list. The dashboard HTML calls both and renders results.

---

## Data Source

**Windy API** (free tier, requires API key registration at windy.com/api)

Data fetched per day for 7 days, for Cayman Islands coordinates (19.2869, -81.3674):

| Field | Used for |
|---|---|
| Wind speed (km/h) | Kitesurf, running, cycling thresholds |
| Wind direction | Barkers beach kitesurf suitability |
| Wave height (m) | Diving, wakeboard, open water swim |
| Rain probability (%) | All sports |
| Water temperature (°C) | Dive comfort context |

---

## Sport Recommendation Rules

### Thresholds (intermediary/advanced level)

| Sport | Ideal Conditions | Do Not Recommend |
|---|---|---|
| 🪁 Kitesurf (Barkers) | Wind 18–35 km/h | Rain >50% OR wind >40 km/h |
| 🤿 Diving | Waves <0.5m + rain <30% | Waves >1m |
| 🏄 Wakeboard | Waves <0.3m (glass) + wind <20 km/h | Waves >0.5m OR wind >20 km/h |
| 🏃 Running | Rain <40% + wind <25 km/h | Rain >70% |
| 🚴 Cycling | Rain <40% + wind <30 km/h | Rain >70% |
| 🏊 Swimming (open water) | Rain <50% + waves <0.8m | Waves >1.2m |

### Weekend vs weekday logic
- Kitesurf, diving, and wakeboard are only recommended on **weekends** (Saturday/Sunday) — these require more time and travel to Barkers or the west side.
- Running, cycling, and open water swimming can be recommended any day of the week.

---

## Alert Banner Rules

The banner appears at the top of the dashboard only when at least one condition is met. Multiple alerts stack vertically.

| Trigger | Message |
|---|---|
| Any weekday has wind 18–35 km/h | 🪁 "Vento [X] km/h previsto [dia] — condições de kitesurf em Barkers!" |
| Saturday or Sunday has waves <0.5m | 🤿 "Mar calmo no [sábado/domingo] — ótimo para mergulho ou wakeboard" |
| Event within 30 days | 🏆 "[Nome do evento] em [X dias] — [botão: Adicionar ao Google Calendar]" |

---

## Events Calendar

Stored as a Python list in `events_calendar.py`. Each entry has: name, month, day (or None if date TBD), type, registration URL, and notes.

### Confirmed 2026 events

| Date | Event | Type | Source |
|---|---|---|---|
| 28 Jun 2026 | Wind of Hope 5K | Corrida 5k | racecaribbean.com ✅ |
| 4 Jul 2026 | "More Than An Athlete" Charity 5K | Corrida 5k | racecaribbean.com ✅ |
| 27 Set 2026 | Robert Hamaty Memorial 5K | Corrida 5k | racecaribbean.com ✅ |
| 8 Nov 2026 | LASCO Adventist 10K | Corrida 10k | caymanactive.com ✅ |
| 6 Dez 2026 | Cayman Islands Marathon & Half Marathon | Maratona/Meia | caymanislandsmarathon.com ✅ |

### Annual recurring events (date TBD each year)

| Época | Event | Type | Source |
|---|---|---|---|
| Fev (anual) | Stride Against Cancer Half Marathon | Meia maratona | racecaribbean.com |
| Mar (anual) | Deputy Governor's 5K Challenge | Corrida 5k | racecaribbean.com |
| Mar–Abr | Silversides Season (Tarpon feeding) | 🤿 Mergulho — melhor época do ano | Seasonal |
| Mai (anual) | Flowers Sea Swim | Natação aberta | racecaribbean.com |
| Jun (anual) | Open Water Swim — Public Beach | Natação aberta | caymanactive.com |
| Set (anual) | Mercuryman Triathlon (half iron) | Triatlon | mercurymantri.com |
| Out (anual) | OGIER Stroke & Stride | Natação + corrida | triathlon.ky |
| Nov (anual) | McGrath Tonner Duathlon | Duatlon | triathlon.ky |
| Nov (anual) | MUFG Investor Services Triathlon | Triatlon | triathlon.ky |

### Seasonal dive windows (informational, no registration)

| Period | Note |
|---|---|
| Mar–Mai | Best dive season — Silversides + Tarpon aggregation |
| Dez–Fev | Excellent visibility, cooler water, fewer tourists |
| Jun–Ago | Hurricane season — check conditions before planning |

### Reference links
- https://racecaribbean.com/events
- https://caymanactive.com/events/
- https://www.caymanislandsmarathon.com/
- https://mercurymantri.com/
- https://www.triathlon.ky/events

---

## Google Calendar Integration

When the user clicks "Adicionar ao Google Calendar" on an event alert, `events_calendar.py` uses the existing `token.json` (already authorized) to create a Google Calendar event:

- **Title:** `🏆 [Event name]`
- **Date:** Event date (all-day event)
- **Description:** Event type + registration URL
- **Reminder:** 14 days before (email + pop-up)

The existing `calendar_module.py` credentials infrastructure is reused — no new OAuth setup required.

---

## Dashboard Layout Changes (`preview.html`)

### 1. Alert banner (above all cards)
- Hidden when no alerts are active
- Amber/orange background (`#f59e0b`)
- One row per active alert
- Stacks vertically if multiple alerts

### 2. New card: "Esportes da Semana"
- 7-column grid (Mon → Sun)
- Weekend columns (Sat/Sun) have a distinct background (slightly lighter)
- Each day cell shows:
  - Day name + date
  - Weather icon + temperature + wind speed
  - Sport emoji icons for recommended activities
- Follows existing dark theme (`#1e2130` card, `#0f1117` background)

### 3. New card: "Próximos Eventos"
- List of events within the next 90 days
- Each row: date + event name + type badge + "📅 Adicionar" button
- Link to racecaribbean.com and caymanactive.com for full calendar

---

## Out of Scope

- Push notifications / mobile alerts (future phase)
- Automatic scraping of racecaribbean.com (site blocks bots; manual calendar kept up to date)
- Training plan generation (separate future feature)
- Strava/Garmin integration (separate future feature)

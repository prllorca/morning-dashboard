# Morning Dashboard — Session History

## Project
Building Pedro's Personal Morning Dashboard — a single-page app showing weather, calendar, news, and market data.

---

## Completed So Far

### Environment
- Python 3.12.10 installed and working
- `requests` library installed
- `google-auth-oauthlib` and `google-api-python-client` installed
- Project folder: `C:\Users\pedro\projects\ClaudeCode\morning-dashboard\`
- Startup script created: opens a terminal with Claude Code in this folder on every Windows login
  - Location: `C:\Users\pedro\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\open-claude.bat`

### Module 1: Weather (`weather.py`) ✅
- Fetches live weather from Open-Meteo API (free, no API key needed)
- Shows both **Cayman Islands** and **São Paulo**
- Displays: conditions, temperature, feels-like, humidity, wind speed
- Run with: `python weather.py`

### Module 2: Google Calendar (`calendar_module.py`) ⏳ — ALMOST DONE
- File written and ready at `calendar_module.py`
- `credentials.json` confirmed present in the `morning-dashboard` folder
- **Blocked**: user interrupted the run before the OAuth browser flow completed — likely saw a Google warning screen
- **Next step**: run `python calendar_module.py` and complete the browser authorization
  - A browser window will open asking Pedro to sign in with his Google account
  - May show a warning: "Google hasn't verified this app" → click **Advanced** → **Go to Morning Dashboard (unsafe)**
  - After approving, a `token.json` file is created — authorization never needs to be repeated
  - The terminal will then print today's calendar events

---

## Google Cloud Setup — Completed Steps
1. ✅ Project created: `Morning Dashboard` on console.cloud.google.com
2. ✅ Google Calendar API enabled
3. ✅ OAuth 2.0 credentials created (Desktop app type)
4. ✅ Consent screen configured (External, test user: Pedro's Gmail added)
5. ✅ `credentials.json` downloaded and saved in `morning-dashboard` folder

---

## Key Files

| File | Purpose |
|------|---------|
| `weather.py` | Weather module — Cayman + São Paulo ✅ |
| `calendar_module.py` | Google Calendar — today's events ⏳ |
| `credentials.json` | Google OAuth credentials (do not delete) |
| `token.json` | Created after first login — stores session (do not delete) |
| `SESSION_HISTORY.md` | This file — conversation context and progress |

---

## Pedro's News Interests (for digest feed)

| Categoria | Tópicos |
|-----------|---------|
| Tecnologia | Gadgets, reviews, canais como MKBHD |
| Inteligência Artificial | Novos modelos, ferramentas, indústria |
| Mercado Financeiro | Macro, juros, FX, crédito, ALM |
| Derivativos | Mercado de opções, futuros, estruturas |
| Games (PS5) | Lançamentos e updates — Crimson Desert, GTA VI |

---

## Roadmap

| # | Module | Status |
|---|--------|--------|
| 1 | Weather (Cayman + São Paulo) | ✅ Done |
| 2 | Google Calendar — today's events | ⏳ Almost done |
| 3 | Market data (rates, FX, indices) | Pending |
| 4 | News digest | Pending |
| 5 | Wrap into a webpage (HTML dashboard) | Pending |

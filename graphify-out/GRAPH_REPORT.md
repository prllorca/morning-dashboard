# Graph Report - .  (2026-06-18)

## Corpus Check
- 6 files · ~2,326 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 20 nodes · 28 edges · 4 communities (3 shown, 1 thin omitted)
- Extraction: 68% EXTRACTED · 32% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.92)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]

## God Nodes (most connected - your core abstractions)
1. `Morning Dashboard Architecture` - 5 edges
2. `get_news()` - 4 edges
3. `get_credentials()` - 3 edges
4. `get_calendar_events()` - 3 edges
5. `format_news_for_telegram()` - 3 edges
6. `send_message()` - 3 edges
7. `get_weather_for()` - 3 edges
8. `print_news()` - 2 edges
9. `get_weather()` - 2 edges
10. `Open-Meteo API` - 1 edges

## Surprising Connections (you probably didn't know these)
- `format_news_for_telegram()` --shares_data_with--> `send_message()`  [INFERRED]
  news_module.py → telegram_bot.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Morning Dashboard Core Python Modules** — morning_dashboard_weather, morning_dashboard_calendar_module, morning_dashboard_news_module, morning_dashboard_telegram_bot [INFERRED 0.95]
- **External API Integrations** — concept_open_meteo_api, concept_google_calendar_api, concept_telegram_bot_api, concept_rss_feed_aggregation [INFERRED 0.85]

## Communities (4 total, 1 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.38
Nodes (5): get_calendar_events(), get_credentials(), Google Calendar API, Morning Dashboard Architecture, OAuth 2.0 Authorization Flow

### Community 1 - "Community 1"
Cohesion: 0.50
Nodes (3): Open-Meteo API, get_weather(), get_weather_for()

### Community 2 - "Community 2"
Cohesion: 0.60
Nodes (4): RSS Feed Aggregation, format_news_for_telegram(), get_news(), print_news()

## Knowledge Gaps
- **4 isolated node(s):** `Open-Meteo API`, `Google Calendar API`, `Telegram Bot API`, `RSS Feed Aggregation`
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Morning Dashboard Architecture` connect `Community 0` to `Community 1`, `Community 2`, `Community 3`?**
  _High betweenness centrality (0.399) - this node is a cross-community bridge._
- **Why does `send_message()` connect `Community 3` to `Community 2`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Morning Dashboard Architecture` (e.g. with `calendar_module.py` and `news_module.py`) actually correct?**
  _`Morning Dashboard Architecture` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `format_news_for_telegram()` (e.g. with `get_news()` and `send_message()`) actually correct?**
  _`format_news_for_telegram()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Open-Meteo API`, `Google Calendar API`, `Telegram Bot API` to the rest of the system?**
  _5 weakly-connected nodes found - possible documentation gaps or missing edges._
import feedparser

# RSS feeds por categoria
FEEDS = {
    "🤖 Inteligência Artificial": [
        "https://techcrunch.com/category/artificial-intelligence/feed/",
        "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
    ],
    "💻 Tecnologia": [
        "https://www.theverge.com/rss/index.xml",
        "https://feeds.arstechnica.com/arstechnica/index.xml",
    ],
    "📈 Mercado Financeiro": [
        "https://feeds.content.dowjones.io/public/rss/mw_realtimeheadlines",
        "https://www.ft.com/rss/home",
    ],
    "🎮 Games (PS5)": [
        "https://feeds.ign.com/ign/ps5",
        "https://www.polygon.com/rss/index.xml",
    ],
}

# Palavras-chave para filtrar notícias relevantes (por categoria)
KEYWORDS = {
    "🤖 Inteligência Artificial": ["ai", "model", "gpt", "claude", "gemini", "openai", "anthropic", "llm", "artificial intelligence", "machine learning"],
    "💻 Tecnologia": ["apple", "google", "samsung", "iphone", "android", "chip", "gadget", "mkbhd", "review", "tech"],
    "📈 Mercado Financeiro": ["fed", "interest rate", "inflation", "market", "bond", "yield", "dollar", "euro", "derivatives", "hedge", "alm", "bank"],
    "🎮 Games (PS5)": ["ps5", "playstation", "gta", "gta vi", "crimson desert", "release", "update", "game", "launch"],
}

MAX_PER_CATEGORY = 3  # Quantas notícias mostrar por categoria

def get_news():
    all_news = {}

    for category, feed_urls in FEEDS.items():
        keywords = KEYWORDS.get(category, [])
        found = []

        for url in feed_urls:
            if len(found) >= MAX_PER_CATEGORY:
                break
            try:
                feed = feedparser.parse(url)
                for entry in feed.entries:
                    if len(found) >= MAX_PER_CATEGORY:
                        break
                    title = entry.get("title", "")
                    summary = entry.get("summary", "")
                    text = (title + " " + summary).lower()

                    # Verifica se alguma palavra-chave aparece no texto
                    if any(kw in text for kw in keywords):
                        link = entry.get("link", "")
                        found.append({"title": title.strip(), "link": link})
            except Exception:
                continue

        all_news[category] = found

    return all_news

def print_news():
    news = get_news()
    for category, items in news.items():
        print(f"\n{category}")
        print("-" * 40)
        if items:
            for item in items:
                print(f"  • {item['title']}")
                print(f"    {item['link']}")
        else:
            print("  Nenhuma notícia encontrada.")

def format_news_for_telegram(news):
    lines = []
    for category, items in news.items():
        if items:
            lines.append(f"\n<b>{category}</b>")
            for item in items:
                title = item["title"]
                link = item["link"]
                if link:
                    lines.append(f'  • <a href="{link}">{title}</a>')
                else:
                    lines.append(f"  • {title}")
    return "\n".join(lines)

if __name__ == "__main__":
    print_news()

from datetime import datetime

import feedparser


class NewsFetcher:
    def fetch(self, feed_urls: list[str], city: str = "", country: str = "") -> list[dict]:
        items = []
        for feed_url in feed_urls:
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries:
                    published = getattr(entry, "published_parsed", None)
                    published_at = None
                    if published:
                        published_at = datetime(*published[:6])
                    items.append({
                        "city": city,
                        "country": country,
                        "title": entry.get("title", "").strip(),
                        "summary": entry.get("summary", "").strip(),
                        "url": entry.get("link", ""),
                        "source": entry.get("feed", {}).get("title", feed_url),
                        "published_at": published_at,
                        "sentiment": "neu",
                        "tags": [],
                    })
            except Exception:
                continue
        return items

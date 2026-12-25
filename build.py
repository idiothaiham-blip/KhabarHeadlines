import html, os, urllib.request
import xml.etree.ElementTree as ET
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime

FEED = "https://www.panthalassanews.com/feed/"
IST = timezone(timedelta(hours=5, minutes=30))

def render(xml):
    cards = []
    for item in ET.fromstring(xml).iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link.startswith("https://www.panthalassanews.com/"):
            continue
        try:
            date = parsedate_to_datetime(item.findtext("pubDate")).astimezone(IST).strftime("%d-%m-%Y %H:%M")
        except (TypeError, ValueError):
            date = ""
        cat = item.findtext("category") or ""
        cards.append(f'<article><small>{html.escape(cat)} {date}</small>'
                     f'<h2><a href="{html.escape(link)}">{html.escape(title)}</a></h2>'
                     f'<small>Source: Panthalassa News</small></article>')
    if not cards:
        raise SystemExit("Feed mein koi article nahi mila")
    return ('<!DOCTYPE html><html lang="hi"><head><meta charset="UTF-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Khabar Headlines</title><style>'
            'body{font-family:system-ui,sans-serif;max-width:700px;margin:auto;padding:16px;background:#f5f3ee}'
            'article{background:#fff;padding:12px;margin:12px 0;border-radius:8px;border-left:4px solid #14532d}'
            'h2{font-size:1.1rem;margin:6px 0}a{color:#14532d}</style></head><body>'
            '<h1>Khabar Headlines</h1><p>Headline reader. Poori khabar panthalassanews.com par padhein.</p>'
            + "".join(cards) + '</body></html>')

if __name__ == "__main__":
    req = urllib.request.Request(FEED, headers={"User-Agent": "KhabarHeadlines/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        page = render(r.read())
    os.makedirs("public", exist_ok=True)
    with open("public/index.html", "w", encoding="utf-8") as f:
        f.write(page)

import html, json, os, re, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser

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
            '<meta name="google-site-verification" content="3FpLwGGQkCwTyadw36JbuolYVeLEg1smlzgbrBzkKkQ" />'
            '<title>Khabar Headlines</title><style>'
            'body{font-family:system-ui,sans-serif;max-width:700px;margin:auto;padding:16px;background:#f5f3ee}'
            'article{background:#fff;padding:12px;margin:12px 0;border-radius:8px;border-left:4px solid #14532d}'
            'h2{font-size:1.1rem;margin:6px 0}a{color:#14532d}</style></head><body>'
            '<h1>Khabar Headlines</h1><p>Headline reader. Poori khabar panthalassanews.com par padhein.</p>'
            + "".join(cards) + '</body></html>')

SITE = "https://www.panthalassanews.com/"
SITEMAP = SITE + "news-sitemap.xml"
PUBLISHED = "https://idiothaiham-blip.github.io/KhabarHeadlines/news.json"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9",
      "n": "http://www.google.com/schemas/sitemap-news/0.9",
      "i": "http://www.google.com/schemas/sitemap-image/1.1"}
NAMES = {"entertainment": "मनोरंजन", "local-news": "लोकल", "crime": "क्राइम", "latest": "ताज़ा",
         "gold-silver-rate": "सोना-चांदी", "breaking-news-2": "ब्रेकिंग", "finance": "फाइनेंस",
         "automobile-2": "ऑटोमोबाइल", "tourist-places": "पर्यटन", "jobs": "नौकरी", "religion": "धर्म",
         "cricket": "क्रिकेट", "lifestyle": "लाइफस्टाइल", "education": "शिक्षा", "politics": "राजनीति",
         "jharkhand": "झारखंड", "international": "विदेश", "bhojpuri": "भोजपुरी"}


def entry(link, title, date, image="", text=""):
    slug = link[len(SITE):].split("/")[0]
    return {"link": link, "title": title.strip(), "pubDate": date, "thumbnail": image,
            "description": text, "categories": [NAMES.get(slug, slug.replace("-", " ").title())]}


def from_rss(xml):
    out = []
    for item in ET.fromstring(xml).iter("item"):
        link = (item.findtext("link") or "").strip()
        try:
            date = parsedate_to_datetime(item.findtext("pubDate")).isoformat()
        except (TypeError, ValueError):
            continue
        media = item.find("{http://search.yahoo.com/mrss/}content")
        image = media.get("url", "") if media is not None else ""
        if link.startswith(SITE):
            out.append(entry(link, item.findtext("title") or "", date, image,
                             (item.findtext("description") or "")[:600]))
    return out


def from_sitemap(xml):
    out = []
    for url in ET.fromstring(xml).findall("s:url", NS):
        link = (url.findtext("s:loc", "", NS)).strip()
        title = url.findtext("n:news/n:title", "", NS)
        date = url.findtext("n:news/n:publication_date", "", NS).strip()
        if link.startswith(SITE) and title and date:
            out.append(entry(link, title, date, url.findtext("i:image/i:loc", "", NS).strip()))
    return out


ARTICLE = re.compile(r'href=["\'](?:https://www\.panthalassanews\.com)?/([a-z0-9-]+)/([a-z0-9-]{15,})/?["\']')
NOT_NEWS = {"tag", "locations", "location", "date", "editor", "celeb", "filmography", "assets"}


class Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        key = a.get("property") or a.get("name")
        if tag == "meta" and key and a.get("content"):
            self.tags.setdefault(key, a["content"])


def from_article(link, page, day):
    meta = Meta()
    meta.feed(page)
    t = meta.tags
    found = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page)
    date = t.get("article:published_time") or (found.group(1) if found else day + "T00:00:00+05:30")
    title = t.get("og:title", "").strip()
    if not title:
        return None
    return entry(link, title, date, t.get("og:image", ""), t.get("og:description", "")[:300])


def from_date_pages(known, days=7, limit=120):
    out, seen = [], set(known)
    today = datetime.now(IST).date()
    for back in range(days):
        day = (today - timedelta(days=back)).isoformat()
        try:
            page = get(SITE + "date/" + day).decode("utf-8", "replace")
        except Exception as error:
            print("Skipped date page", day, error)
            continue
        links = [SITE + c + "/" + slug for c, slug in ARTICLE.findall(page) if c not in NOT_NEWS]
        print("Date page", day, "links", len(links))
        for link in links:
            if link in seen or link + "/" in seen or len(out) >= limit:
                continue
            seen.add(link)
            try:
                item = from_article(link, get(link).decode("utf-8", "replace"), day)
            except Exception as error:
                print("Skipped", link, error)
                continue
            if item:
                out.append(item)
    print("From date pages", len(out))
    return out


def merge(*lists, total=1000):
    seen = {}
    for items in lists:  # later lists win, but never erase a value with an empty one
        for item in items:
            seen[item["link"]] = {**seen.get(item["link"], {}), **{k: v for k, v in item.items() if v}}

    def stamp(item):
        try:
            d = datetime.fromisoformat(item["pubDate"].replace("Z", "+00:00"))
        except ValueError:
            return 0
        return (d if d.tzinfo else d.replace(tzinfo=IST)).timestamp()

    ordered = sorted(seen.values(), key=stamp, reverse=True)[:total]
    return [{**i, "description": i.get("description", "")[:300]} for i in ordered]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "KhabarHeadlines/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def published():
    """Saved articles. Stop the run on any error but "not there yet", so the archive is never overwritten."""
    try:
        return json.loads(get(PUBLISHED))
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return []
        raise


def attempt(url, parse):
    try:
        items = parse(get(url))
        print(url, len(items))
        return items
    except Exception as error:  # one failing source must not stop the others
        print("Skipped", url, error)
        return []


if __name__ == "__main__":
    old = published()
    print("Saved", len(old))
    sitemap = attempt(SITEMAP, from_sitemap)
    feed = get(FEED)
    page = render(feed)
    rss = from_rss(feed)
    known = [i["link"].rstrip("/") for i in old + sitemap + rss]
    news = merge(old, from_date_pages(known), sitemap, rss)
    print("Total", len(news))
    os.makedirs("public", exist_ok=True)
    with open("public/index.html", "w", encoding="utf-8") as f:
        f.write(page)
    with open("public/news.json", "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False)

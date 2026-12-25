import html, json, os, re, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser

FEED = "https://www.panthalassanews.com/feed/"
IST = timezone(timedelta(hours=5, minutes=30))

CSS = ''':root{--main:#7a1f1f;--accent:#e8a317;--bg:#fff;--fg:#1b1b1b;--mut:#6b6b6b;--line:#e3e3e3;--sub:#f0ece6}body.dark{--bg:#151515;--fg:#eee;--mut:#aaa;--line:#333;--sub:#222}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,"Noto Sans Devanagari",sans-serif;line-height:1.5}a{color:inherit;text-decoration:none}.wrap{max-width:1200px;margin:auto;padding:0 14px}.top{background:var(--main);color:#fff}.top .wrap{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding-top:12px;padding-bottom:12px}.logo{font-size:28px;font-weight:800;margin-right:auto}.logo span{color:var(--accent)}.top input{padding:8px 12px;border:0;border-radius:4px;font:inherit;max-width:220px}.top button{background:none;border:1px solid #fff6;color:#fff;border-radius:4px;padding:6px 12px;cursor:pointer;font:inherit}.cats{background:var(--sub);border-bottom:3px solid var(--accent)}.cats .wrap{display:flex;gap:4px;overflow-x:auto;white-space:nowrap}.cats button{background:none;border:0;color:var(--fg);padding:10px 12px;cursor:pointer;font:inherit;font-weight:600}.cats button.on{background:var(--main);color:#fff}.lead{display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:16px;margin-top:16px}.item{cursor:pointer}.item img,.item .noimg{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:6px;background:var(--sub)}.item h3{margin:0 0 4px;font-size:16px;line-height:1.4}.item h3:hover{color:var(--main)}body.dark .item h3:hover{color:var(--accent)}.item small{color:var(--mut)}.item p{margin:6px 0 0;color:var(--mut);font-size:14px}.hero{position:relative;border-radius:6px;overflow:hidden}.hero img,.hero .noimg{aspect-ratio:4/3}.hero .noimg{background:#8a8178}.hero .txt{position:absolute;left:0;right:0;bottom:0;padding:40px 14px 14px;background:linear-gradient(transparent,#000d);color:#fff}.hero h3{font-size:21px;color:#fff!important}.hero small{color:#ddd}.col{display:flex;flex-direction:column;gap:14px}.row{display:grid;grid-template-columns:115px 1fr;gap:10px;align-items:start}.head{border-bottom:3px solid var(--line);margin:26px 0 14px}.head h2{display:inline-block;margin:0 0 -3px;padding-bottom:4px;border-bottom:3px solid var(--main);font-size:23px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.grid .item{display:grid;grid-template-columns:200px 1fr;gap:12px;align-items:start}dialog{max-width:620px;width:92%;border:0;border-radius:10px;padding:20px;background:var(--bg);color:var(--fg)}dialog::backdrop{background:#000a}dialog img{width:100%;border-radius:6px}.go{display:inline-block;background:var(--main);color:#fff;padding:10px 16px;border-radius:6px;margin-right:8px}.post{margin-bottom:28px}.post-title{font-size:24px;margin:6px 0}.post-body{line-height:1.8;overflow-wrap:anywhere}.post-body img,.post-body iframe{max-width:100%;height:auto}.blog-pager{display:flex;justify-content:space-between;margin:20px 0}.feed-links,.post-footer .post-icons{display:none}footer{background:var(--main);color:#fff;text-align:center;padding:22px;margin-top:30px}@media(max-width:900px){.lead{grid-template-columns:1fr}.grid{grid-template-columns:1fr}}@media(max-width:500px){.grid .item{grid-template-columns:115px 1fr}.grid .item p{display:none}.top input{max-width:none;flex:1}}.src{display:none}.grid .item{content-visibility:auto;contain-intrinsic-size:auto 140px}button.go{border:0;cursor:pointer;font:inherit;display:block;margin:18px auto}button.go[hidden]{display:none}@media(max-width:600px){.grid .item{contain-intrinsic-size:auto 320px}body{background:var(--sub)}.wrap{padding:0 10px}.cats .wrap{gap:8px;padding-top:8px;padding-bottom:8px;scrollbar-width:none}.cats button{border:1px solid var(--line);border-radius:20px;background:var(--bg);padding:6px 14px}.lead,.col,.grid{display:flex;flex-direction:column;gap:12px}.lead{margin-top:8px}.item,.row,.grid .item,.hero{display:block;background:var(--bg);border-radius:16px;overflow:hidden}.item img,.item .noimg,.hero img,.hero .noimg{aspect-ratio:16/9;border-radius:0}.item .txt,.hero .txt{position:static;background:none;color:var(--fg);padding:12px 14px 14px}.item h3,.hero h3{font-size:18px;line-height:1.45;color:var(--fg)!important}.grid .item p{display:none}.src{display:block;margin-bottom:4px;font-size:12px;font-weight:700;color:var(--mut)}.item .txt>small,.hero small{font-size:12px;color:var(--mut)}.item .noimg,.hero .noimg{background:var(--line)}.head{border:0;margin:18px 0 10px}.post-outer,.mobile-post-outer{background:var(--bg);border-radius:16px;padding:14px;margin-bottom:12px}.mobile-index-thumbnail img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:12px}.mobile-index-arrow{display:none}}.logo{margin:0 auto 0 0;line-height:1.3}#news{min-height:100vh}.crumb{font-size:13px;color:var(--mut)}footer nav{display:flex;flex-wrap:wrap;gap:16px;justify-content:center}.top .wrap a.source{font-weight:700;text-decoration:underline}a.item{color:inherit}.grid .item{content-visibility:auto}footer a{text-decoration:underline}[hidden]{display:none!important}'''
SCRIPT = '''
(function () {
  var main = document.getElementById("main"), result = document.getElementById("result"), box = document.getElementById("search");
  var cards = Array.prototype.slice.call(main.querySelectorAll(".item")), cat = "";
  function show() {
    var q = box.value.toLowerCase(), active = cat || q;
    main.hidden = !!active;
    result.hidden = !active;
    result.textContent = "";
    if (!active) return;
    cards.forEach(function (c) {
      if ((!cat || c.dataset.cat === cat) && c.querySelector("h3").textContent.toLowerCase().indexOf(q) > -1) {
        var copy = c.cloneNode(true);
        copy.className = "item";
        result.append(copy);
      }
    });
    if (!result.children.length) result.textContent = "Koi khabar nahi mili.";
  }
  box.oninput = show;
  document.getElementById("dark").onclick = function () { document.body.classList.toggle("dark"); };
  document.querySelectorAll(".cats button").forEach(function (b) {
    b.onclick = function () {
      cat = b.dataset.cat;
      document.querySelectorAll(".cats button").forEach(function (x) { x.classList.toggle("on", x === b); });
      show();
    };
  });
})();
'''


def card(item, kind="", eager=False):
    esc = html.escape
    try:
        date = datetime.fromisoformat(item["pubDate"].replace("Z", "+00:00")).strftime("%d-%m-%Y")
    except ValueError:
        date = ""
    image = item.get("thumbnail", "")
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    picture = (f'<img src="{esc(image)}" alt="" {loading} decoding="async">'
               if image.startswith("https://") else '<div class="noimg"></div>')
    return (f'<a class="item {kind}" href="{esc(item["link"])}" data-cat="{esc(item["categories"][0])}">{picture}'
            f'<div class="txt"><span class="src">Panthalassa News</span><h3>{esc(item["title"])}</h3>'
            f'<small>{date}</small></div></a>')


def render(news, shown=100):
    if not news:
        raise SystemExit("Koi article nahi mila")
    news = news[:shown]
    home = "https://www.panthalassanews.com/"
    cats = "".join(f'<button type="button" data-cat="{html.escape(c)}">{html.escape(c)}</button>'
                   for c in dict.fromkeys(i["categories"][0] for i in news))
    lead = ('<div class="lead"><div class="col">' + card(news[0], "hero", True) + '</div><div class="col">'
            + "".join(card(i, "row") for i in news[1:4]) + '</div><div class="col">'
            + "".join(card(i, "row") for i in news[4:7]) + '</div></div>')
    more = ""
    if news[7:]:
        more = ('<div class="head"><h2>और खबरें</h2></div><div class="grid">'
                + "".join(card(i) for i in news[7:]) + '</div>')
    description = "Anaya Media पर पढ़ें आज की ताज़ा खबरें। पूरी खबर Panthalassa News पर।"
    return ('<!DOCTYPE html><html lang="hi"><head><meta charset="UTF-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="google-site-verification" content="3FpLwGGQkCwTyadw36JbuolYVeLEg1smlzgbrBzkKkQ" />'
            '<title>Anaya Media: आज की ताज़ा खबरें</title>'
            f'<meta name="description" content="{description}">'
            '<meta name="robots" content="max-image-preview:large">'
            '<link rel="canonical" href="https://idiothaiham-blip.github.io/KhabarHeadlines/">'
            f'<style>{CSS}</style></head><body>'
            '<header class="top"><div class="wrap"><h1 class="logo">Anaya <span>Media</span></h1>'
            f'<a class="source" href="{home}">Panthalassa News</a>'
            '<input id="search" type="search" placeholder="खबर खोजें" aria-label="Khabar khojein">'
            '<button id="dark" type="button" aria-label="Dark mode">&#9790;</button></div></header>'
            '<nav class="cats"><div class="wrap"><button type="button" class="on" data-cat="">होम</button>'
            + cats + '</div></nav><main class="wrap"><div class="head"><h2>आज की ताज़ा खबरें</h2></div>'
            '<div id="main">' + lead + more + '</div><div id="result" class="grid" hidden></div></main>'
            f'<footer><p>खबरों का स्रोत: <a href="{home}">Panthalassa News</a></p><p>&#169; 2026 Anaya Media</p></footer>'
            f'<script>{SCRIPT}</script></body></html>')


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
    rss = attempt(FEED, from_rss)
    known = [i["link"].rstrip("/") for i in old + rss if i.get("description")]
    news = merge(old, from_date_pages(known), sitemap, rss)
    print("Total", len(news))
    page = render(news)
    os.makedirs("public", exist_ok=True)
    with open("public/index.html", "w", encoding="utf-8") as f:
        f.write(page)
    with open("public/news.json", "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False)

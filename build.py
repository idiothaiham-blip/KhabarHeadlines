import hashlib, html, json, os, re, shutil, subprocess, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser

FEED = "https://www.panthalassanews.com/rss/"
IST = timezone(timedelta(hours=5, minutes=30))

CSS = '''
:root{--bg:#f4f7fb;--card:#fff;--fg:#14213d;--mut:#5b6478;--main:#0f4c81;--line:#dde3ee}
body.dark{--bg:#0f1420;--card:#1a2130;--fg:#eef1f7;--mut:#a7b0c2;--line:#2c3549}
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,"Noto Sans Devanagari",sans-serif;line-height:1.6}
a{color:inherit;text-decoration:none}
.wrap{max-width:1100px;margin:auto;padding:0 14px}
header{background:var(--card);border-top:5px solid var(--main);border-bottom:1px solid var(--line)}
header .wrap{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding-top:14px;padding-bottom:14px}
.logo{margin:0 auto 0 0;font-size:26px;letter-spacing:1px;color:var(--main)}
body.dark .logo{color:#8cc4ff}
input,button{font:inherit;color:var(--fg);background:var(--card);border:1px solid var(--line);border-radius:6px;padding:7px 12px}
button{cursor:pointer}
nav{display:flex;gap:8px;overflow-x:auto;white-space:nowrap;padding:14px 0}
nav .navlink{border:1px solid var(--line);border-radius:6px;padding:7px 12px;background:var(--card);font-weight:700}
.card.bio img{aspect-ratio:1/1;height:auto;object-fit:contain;background:var(--line)}
nav a.on{background:var(--main);color:#fff;border-color:var(--main)}
nav button.on{background:var(--main);color:#fff;border-color:var(--main)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column;content-visibility:auto;contain-intrinsic-size:auto 340px}
.card img{width:100%;aspect-ratio:16/9;object-fit:cover}
.card div{padding:12px 14px}
.card h2,.card h3{font-size:18px;line-height:1.45;margin:4px 0}
small{color:var(--mut)}.tag{color:var(--main);font-weight:700}
body.dark .tag{color:#8cc4ff}
article{max-width:720px;margin:20px auto;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px}
article img{width:100%;border-radius:8px}
article h1{font-size:clamp(21px,5.2vw,30px);line-height:1.4;margin:6px 0 10px}
article h2{font-size:21px;line-height:1.4;margin:24px 0 8px;color:var(--main)}body.dark article h2{color:#8cc4ff}
.table{overflow-x:auto;margin:10px 0 16px}table{width:100%;border-collapse:collapse;font-size:15px}th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{background:var(--main);color:#fff}
.meta{color:var(--mut);font-size:14px;margin:2px 0}.meta b{color:var(--main)}body.dark .meta b{color:#8cc4ff}
.lead{font-size:18px;line-height:1.65;color:var(--mut);margin:12px 0 16px}
.ad{display:block;margin-top:18px;text-align:center}.ad img{display:block;width:100%;height:auto;margin-top:4px}
figure{margin:0 0 16px}figure img{display:block}figcaption{color:var(--mut);font-size:13px;line-height:1.5;padding:6px 2px 0}
.quiz{margin:18px 0}.quiz p{margin:0 0 8px;font-weight:700}
.opt{display:block;width:100%;text-align:left;margin:6px 0}
body .opt.right{background:#1b7f3b;border-color:#1b7f3b;color:#fff}body .opt.wrong{background:#c62828;border-color:#c62828;color:#fff}
.score{position:sticky;bottom:8px;background:var(--main);color:#fff;border-radius:6px;padding:8px 12px;font-weight:700;text-align:center}
.read{display:inline-block;background:var(--main);color:#fff;padding:12px 20px;border-radius:6px;font-weight:700}
footer{text-align:center;color:var(--mut);padding:28px 14px}footer a{text-decoration:underline}
'''
HOME = "https://www.panthalassanews.com/"
BASE = "https://idiothaiham-blip.github.io/KhabarHeadlines/"
NEW = 'target="_blank" rel="noopener"'
SCRIPT = '''
(function () {
  var cards = document.querySelectorAll(".card"), box = document.getElementById("search"), cat = "";
  var buttons = document.querySelectorAll("nav button");
  function show() {
    var q = box.value.toLowerCase(), found = 0;
    cards.forEach(function (c) {
      var ok = (!cat || c.dataset.cat === cat) && c.querySelector("h2").textContent.toLowerCase().indexOf(q) > -1;
      c.hidden = !ok;
      if (ok) found++;
    });
    document.getElementById("none").hidden = found > 0;
  }
  if (box) box.oninput = show;
  var params = new URLSearchParams(location.search);
  if (box) {
    box.value = params.get("q") || "";
    cat = params.get("cat") || "";
    buttons.forEach(function (x) { x.classList.toggle("on", x.dataset.cat === cat); });
    show();
  }
  buttons.forEach(function (b) {
    b.onclick = function () {
      cat = b.dataset.cat;
      buttons.forEach(function (x) { x.classList.toggle("on", x === b); });
      show();
    };
  });
})();
(function () {
  var quiz = document.querySelectorAll(".quiz"), score = document.getElementById("score"), done = 0, right = 0;
  quiz.forEach(function (q) {
    var options = q.querySelectorAll(".opt");
    options.forEach(function (o) {
      o.onclick = function () {
        if (q.dataset.done) return;
        q.dataset.done = "1";
        done++;
        if (o.dataset.ok) right++;
        else o.classList.add("wrong");
        options.forEach(function (x) { if (x.dataset.ok) x.classList.add("right"); });
        score.textContent = "Score: " + right + " / " + done + " (Total questions: " + quiz.length + ")";
      };
    });
  });
})();
document.getElementById("dark").onclick = function () { document.body.classList.toggle("dark"); };
'''


def slug(item):
    return item.get("slug") or hashlib.sha1(item["link"].encode()).hexdigest()[:12]


def details(item):
    try:
        date = datetime.fromisoformat(item["pubDate"].replace("Z", "+00:00")).strftime("%d-%m-%Y")
    except ValueError:
        date = ""
    image = item.get("thumbnail", "")
    return date, image if image.startswith("https://") else ""


def excerpt(item, length=220):
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", item.get("description", ""))).split())
    return text if len(text) <= length else text[:length].rsplit(" ", 1)[0] + "..."


ME = {"@type": "Organization", "name": "Anaya Media", "url": BASE}
SITE_REF = {"@type": "WebSite", "name": "Anaya Media", "url": BASE}
SITE_NODE = {**SITE_REF, "inLanguage": "hi-IN", "publisher": ME,
             "potentialAction": {"@type": "SearchAction", "target": BASE + "?q={search_term_string}",
                                 "query-input": "required name=search_term_string"}}
SOURCE_REF = {"@type": "Organization", "name": "Panthalassa News", "url": HOME}
SOURCE_ORG = {
    "@type": "NewsMediaOrganization", "name": "Panthalassa News", "url": HOME,
    "logo": {"@type": "ImageObject", "url": HOME + "assets/images/logo.webp"},
    "sameAs": ["https://www.facebook.com/PanthalassaNews", "https://x.com/panthalassanews",
               "https://www.instagram.com/panthalassanews/", "https://www.youtube.com/@PanthalassaNews"],
    "address": {"@type": "PostalAddress", "addressLocality": "Aurangabad", "addressRegion": "Bihar",
                "postalCode": "824101", "addressCountry": "IN"},
    "contactPoint": {"@type": "ContactPoint", "contactType": "editorial",
                     "email": "info@panthalassa.in", "telephone": "+91-9898369388"}}


MDLINK = re.compile(r"\[([^\]\n]+)\]\((https://[^\s)]+)\)")  # [word](https://...)


def own_articles(folder="articles"):
    """Own articles: one .md file each. Title first, optional श्रेणी: / फोटो: lines, a blank line, then the text."""
    out = []
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md") or name == "README.md":
            continue
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8-sig") as f:
            head, _, text = f.read().replace("\r\n", "\n").strip().partition("\n\n")
        lines = head.split("\n")
        title = lines[0].lstrip("# ").strip()
        extra = dict((k.strip(), v.strip()) for k, _, v in (x.partition(":") for x in lines[1:]))
        text = text.strip()
        if not title or not text:
            print("Skipped own article (title or text missing)", path)
            continue
        # the date the file was first added; a file not committed yet counts as now
        added = subprocess.run(["git", "log", "--diff-filter=A", "--format=%aI", "--", path],
                               capture_output=True, text=True).stdout.split()
        date = datetime.fromisoformat(added[0]) if added else datetime.now(IST)
        image = extra.get("फोटो", "")
        out.append({"own": True, "link": BASE + "own/" + urllib.parse.quote(name), "title": title,
                    "pubDate": date.astimezone(IST).isoformat(timespec="seconds"),
                    "thumbnail": image if image.startswith("https://") else "",
                    "description": " ".join(html.escape(MDLINK.sub(r"\1", text)).split()), "text": text,
                    "categories": [extra.get("श्रेणी") or "लेख"],
                    # optional lines for articles in another language and for search engines
                    "slug": re.sub(r"[^a-z0-9-]", "", extra.get("slug", "").lower()),
                    "lang": extra.get("lang", ""), "keywords": extra.get("keywords", ""),
                    "about": extra.get("about", ""), "summary": extra.get("description", "")})
    return out


def linked(text):
    return MDLINK.sub(r'<a href="\2" target="_blank" rel="noopener"><u>\1</u></a>', html.escape(text))


def block(text):
    """One part of an own article: "## heading", a | table | (first row is the header) or a paragraph."""
    lines = text.strip().split("\n")
    if lines[0].startswith("### "):
        return "<h3>" + linked(lines[0][4:]) + "</h3>" + (block("\n".join(lines[1:])) if lines[1:] else "")
    if len(lines) == 1 and lines[0].startswith("## "):
        return "<h2>" + linked(lines[0][3:]) + "</h2>"
    if lines[0].startswith("? "):  # quiz question: "- " is a wrong option, "+ " the right one
        options = "".join(f'<button type="button" class="opt"{" data-ok=\"1\"" if x.startswith("+ ") else ""}>'
                          f'{chr(65 + n)}. {html.escape(x[2:])}</button>' for n, x in enumerate(lines[1:]))
        return f'<div class="quiz"><p>{html.escape(lines[0][2:])}</p>{options}</div>'
    if all(x.startswith("|") and x.endswith("|") for x in lines):
        rows = [[c.strip() for c in x[1:-1].split("|")] for x in lines]
        rows = [r for r in rows if not all(c and set(c) <= set("-: ") for c in r)]
        out = ""
        for number, row in enumerate(rows):
            tag = "th" if number == 0 else "td"
            out += "<tr>" + "".join(f"<{tag}>{linked(c)}</{tag}>" for c in row) + "</tr>"
        return f'<div class="table"><table>{out}</table></div>'
    return "<p>" + linked(text).replace(chr(10), "<br>") + "</p>"


def json_ld(*nodes):
    """One script per schema, so validators list each type separately."""
    out = ""
    for node in nodes:
        data = json.dumps({"@context": "https://schema.org", **node}, ensure_ascii=False)
        out += '<script type="application/ld+json">' + data.replace("<", "\\u003c") + '</script>'
    return out


def crumbs(url, *steps):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": name, "item": link}
        for n, (name, link) in enumerate(steps, 1)]}


def account_meta():
    """Verification tag of the service account, written by site_verify.py before the build."""
    if not os.path.exists("verify_meta.txt"):
        return ""
    with open("verify_meta.txt", encoding="utf-8") as f:
        return f.read().strip()


def home_schema(news):
    page = {"@type": "CollectionPage", "url": BASE,
            "name": "Anaya Media: आज की ताज़ा खबरें",
            "description": "आज की ताज़ा खबरें। पूरी खबर Panthalassa News पर पढ़ें।",
            "inLanguage": "hi-IN", "isPartOf": SITE_REF, "about": ME,
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(news), "itemListElement": [
                {"@type": "ListItem", "position": n, "url": f"{BASE}n/{slug(i)}.html", "name": i["title"]}
                for n, i in enumerate(news, 1)]}}
    return json_ld(SITE_NODE, SOURCE_ORG, page, crumbs(BASE, ("Home", BASE)))


def article_schema(item):
    url = f"{BASE}n/{slug(item)}.html"
    _, image = details(item)
    category, title, text = item["categories"][0], item["title"], excerpt(item)
    page = {"@type": "WebPage", "url": url, "name": title,
            "description": text, "inLanguage": "hi-IN", "isPartOf": SITE_REF,
            "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["article h1", "article p"]}}
    article = {"@type": "NewsArticle", "url": url,
               "mainEntityOfPage": url, "headline": title, "description": text,
               "inLanguage": "hi-IN", "articleSection": category, "keywords": category,
               "datePublished": item["pubDate"], "isBasedOn": item["link"],
               "author": {"@type": "Organization", "name": "Panthalassa Team",
                          "url": HOME + "news/editor/panthalassa-team"},
               "publisher": ME, "sourceOrganization": SOURCE_REF}
    if image:
        article["image"] = [image]
    if item.get("own"):
        article.update(author=ME, sourceOrganization=ME)
        del article["isBasedOn"]
        if item.get("lang"):
            page["inLanguage"] = article["inLanguage"] = item["lang"]
        if item.get("summary"):
            page["description"] = article["description"] = item["summary"]
        if item.get("keywords"):
            article["keywords"] = item["keywords"]
        if item.get("about"):
            article["about"] = [{"@type": "Thing", "name": n.strip()} for n in item["about"].split(",")]
    trail = crumbs(url, ("Home", BASE), (category, BASE + "?cat=" + urllib.parse.quote(category)), (title, url))
    author = article["author"]
    profile = {"@type": "ProfilePage", "mainEntity": author,
               "hasPart": {"@type": "Article", "headline": title, "url": url,
                           "datePublished": item["pubDate"], "author": author}}
    if item.get("own"):
        return json_ld(page, article, trail, SITE_NODE)
    return json_ld(page, SOURCE_ORG, article, trail, profile, SITE_NODE)


def layout(title, head, header, body, lang="hi"):
    return (f'<!DOCTYPE html><html lang="{html.escape(lang)}"><head><meta charset="UTF-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{html.escape(title)}</title>{head}<style>{CSS}</style></head><body>'
            f'<header><div class="wrap">{header}<button id="dark" type="button" aria-label="Dark mode">&#9790;</button></div></header>'
            f'<main class="wrap">{body}</main>'
            f'<footer>खबरों का स्रोत: <a href="{HOME}" {NEW}>Panthalassa News</a><br>&#169; 2026 Anaya Media</footer>'
            f'<script>{SCRIPT}</script></body></html>')


def render(news, shown=100):
    if not news:
        raise SystemExit("Koi article nahi mila")
    news = news[:shown]
    esc = html.escape
    cards = []
    for number, item in enumerate(news):
        date, image = details(item)
        loading = 'fetchpriority="high"' if number == 0 else 'loading="lazy"'
        picture = f'<img src="{esc(image)}" alt="" {loading} decoding="async">' if image else ""
        cat = esc(item["categories"][0])
        cards.append(f'<a class="card" href="n/{slug(item)}.html" {NEW} data-cat="{cat}">{picture}'
                     f'<div><small class="tag">{cat}</small><h2>{esc(item["title"])}</h2><small>{date}</small></div></a>')
    buttons = "".join(f'<button type="button" data-cat="{esc(c)}">{esc(c)}</button>'
                      for c in dict.fromkeys(i["categories"][0] for i in news))
    head = ('<meta name="google-site-verification" content="3FpLwGGQkCwTyadw36JbuolYVeLEg1smlzgbrBzkKkQ" />'
            + account_meta() +
            '<meta name="description" content="आज की ताज़ा खबरें। पूरी खबर Panthalassa News पर पढ़ें।">'
            f'<link rel="canonical" href="{BASE}">'
            '<meta name="robots" content="index, follow, max-image-preview:large">'
            '<meta property="og:type" content="website"><meta property="og:title" content="Anaya Media: आज की ताज़ा खबरें">'
            f'<meta property="og:url" content="{BASE}">'
            + home_schema(news))
    header = ('<h1 class="logo">Anaya Media</h1>'
              f'<a href="{HOME}" {NEW}><b>Panthalassa News</b></a>'
              '<input id="search" type="search" placeholder="खबर खोजें" aria-label="Khabar khojein">')
    body = ('<p>Anaya Media पर देश, बिहार, झारखंड, क्राइम, नौकरी, शिक्षा और मनोरंजन की ताज़ा सुर्खियां एक जगह पढ़ें। '
            'हर खबर का छोटा सार यहां है और पूरी खबर Panthalassa News पर।</p>'
            f'<nav><button type="button" class="on" data-cat="">सभी</button><a class="navlink" href="biography.html">Biography</a>{buttons}</nav>'
            f'<div class="cards">{"".join(cards)}</div><p id="none" hidden>Koi khabar nahi mili.</p>'
            f'<p>ज़रूर पढ़ें: <a href="{HOME}technology/whatsapp-username-feature-update-no-phone-number-chat" {NEW}>'
            '<u>WhatsApp Username Feature: अब नंबर शेयर किए बिना करें चैट</u></a></p>')
    return layout("Anaya Media: आज की ताज़ा खबरें", head, header, body)


CHANNEL = "https://whatsapp.com/channel/0029VaoVHaO7DAX2iicbRT00"
BANNER = (f'<a class="ad" href="{CHANNEL}" {NEW}><small>विज्ञापन</small>'
          '<img src="../whatsapp-banner.jpg" width="728" height="90" loading="lazy" '
          'alt="Panthalassa News का WhatsApp Channel फॉलो करें"></a>')


def menu(news, root, active=""):
    """Category links for pages other than the home page. root is the way back to it."""
    esc = html.escape
    links = [(root, "सभी", ""), (root + "biography.html", "Biography", "biography")]
    links += [(f"{root}?cat={urllib.parse.quote(c)}", c, c)
              for c in dict.fromkeys(i["categories"][0] for i in news[:100])]
    return "<nav>" + "".join(
        f'<a class="navlink{" on" if key and key == active else ""}" href="{esc(href)}">{esc(name)}</a>'
        for href, name, key in links) + "</nav>"


def related(item, news, count=4):
    """Other articles for the foot of a page: same category first, then the newest."""
    others = [i for i in news if i["link"] != item["link"]]
    others.sort(key=lambda i: i["categories"][0] != item["categories"][0])  # stable: stays newest first
    cards = ""
    for other in others[:count]:
        esc = html.escape
        date, image = details(other)
        picture = f'<img src="{esc(image)}" alt="{esc(other["title"])}" loading="lazy">' if image else ""
        cards += (f'<a class="card" href="{slug(other)}.html">{picture}<div>'
                  f'<small class="tag">{esc(other["categories"][0])}</small>'
                  f'<h3>{esc(other["title"])}</h3><small>{date}</small></div></a>')
    return f'<section><h2>और खबरें पढ़ें</h2><div class="cards">{cards}</div></section>' if cards else ""


def published_at(item):
    """Like "Dec 26, 2026 05:56 pm IST"."""
    try:
        d = datetime.fromisoformat(item["pubDate"].replace("Z", "+00:00"))
    except ValueError:
        return ""
    d = d.astimezone(IST) if d.tzinfo else d
    return d.strftime("%b %d, %Y %I:%M ") + d.strftime("%p").lower() + " IST"


def preview(item, news=()):
    esc = html.escape
    date, image = details(item)
    title, text, link = esc(item["title"]), esc(excerpt(item)), esc(item["link"])
    picture = (f'<figure><img src="{esc(image)}" alt="{title}">'
               f'<figcaption>{title} (फोटो: Panthalassa News)</figcaption></figure>') if image else ""
    url = f"{BASE}n/{slug(item)}.html"
    summary = esc(item.get("summary") or excerpt(item, 160)) or title
    social = f'<meta property="og:image" content="{esc(image)}">' if image else ""
    # canonical points to the original, so these short pages don't compete with it
    own = item.get("own")
    head = (f'<link rel="canonical" href="{url if own else link}"><meta name="description" content="{summary}">'
            '<meta name="robots" content="index, follow, max-image-preview:large">'
            '<meta property="og:type" content="article"><meta property="og:site_name" content="Anaya Media">'
            f'<meta property="og:title" content="{title}"><meta property="og:description" content="{summary}">'
            f'<meta property="og:url" content="{url}">{social}'
            '<meta name="twitter:card" content="summary_large_image">') + article_schema(item)
    text = esc(excerpt(item, 300))
    header = f'<a class="logo" href="../" {NEW}>Anaya Media</a>'
    if own:
        paragraphs = "".join(block(p) for p in re.split(r"\n\s*\n", item["text"]))
        picture = f'<figure><img src="{esc(image)}" alt="{title}"></figure>' if image else ""
        if 'class="quiz"' in paragraphs:
            paragraphs += '<div class="score" id="score">Tap an option to check your answer</div>'
        body = (menu(news, "../", item["categories"][0]) + f'<article><small class="tag">{esc(item["categories"][0])}</small>'
                f'<h1>{title}</h1><p class="meta">Written By: <b>Anaya Media</b></p>'
                f'<p class="meta">Published : {published_at(item)}</p>{picture}{paragraphs}{BANNER}</article>'
                + related(item, news))
        return layout(item["title"] + " | Anaya Media", head, header, body, item.get("lang") or "hi")
    body = (menu(news, "../", item["categories"][0]) + f'<article><small class="tag">{esc(item["categories"][0])}</small><h1>{title}</h1>'
            f'<p class="meta">Written By: <b>Panthalassa Team</b></p>'
            f'<p class="meta">Published : {published_at(item)} | Source: Panthalassa News</p>'
            f'<p class="lead">{text}</p>{picture}'
            f'<a class="read" href="{link}" {NEW}>पूरी खबर पढ़ें</a>{BANNER}</article>' + related(item, news))
    return layout(item["title"] + " | Anaya Media", head, header, body)


def sitemap_xml(news):
    """Home page and every article page."""
    pages = [(BASE, news[0]["pubDate"][:10]), (BASE + "biography.html", news[0]["pubDate"][:10])] + [(f"{BASE}n/{slug(i)}.html", i["pubDate"][:10]) for i in news]
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{url}</loc><lastmod>{day}</lastmod></url>" for url, day in pages)
            + '</urlset>')


def news_sitemap_xml(news, now=None):
    """Google News format: only articles from the last 2 days, at most 1000."""
    now = now or datetime.now(IST)
    urls = []
    for item in news:
        try:
            date = datetime.fromisoformat(item["pubDate"].replace("Z", "+00:00"))
        except ValueError:
            continue
        if not date.tzinfo:
            date = date.replace(tzinfo=IST)
        if now - date > timedelta(days=2):
            continue
        urls.append(f'<url><loc>{BASE}n/{slug(item)}.html</loc><news:news>'
                    '<news:publication><news:name>Anaya Media</news:name><news:language>{html.escape(item.get("lang") or "hi")}</news:language></news:publication>'
                    f'<news:publication_date>{date.isoformat(timespec="seconds")}</news:publication_date>'
                    f'<news:title>{html.escape(item["title"])}</news:title></news:news></url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">'
            f'{"".join(urls[:1000])}</urlset>')


def new_urls(old, news, manual=False, limit=20):
    """Article pages to report to Google: ones not published before. A manual run sends the newest 5."""
    if manual:
        picked = news[:5]
    else:
        seen = {i["link"] for i in old}
        picked = [i for i in news if i["link"] not in seen][:limit]
    return [f"{BASE}n/{slug(i)}.html" for i in picked]


def from_bio_sitemap(xml):
    """Biography links with photo. The sitemap has no names, so the name comes from the address."""
    out = []
    for url in ET.fromstring(xml).findall("s:url", NS):
        link = url.findtext("s:loc", "", NS).strip()
        if not link.startswith(SITE + "celeb/"):
            continue
        name = link.rstrip("/").rsplit("/", 1)[1].replace("-", " ").title()
        image = url.findtext("i:image/i:loc", "", NS).strip()
        out.append({"link": link, "name": name, "image": image if image.startswith("https://") else "",
                    "date": url.findtext("s:lastmod", "", NS).strip()})
    return out


def biographies(files=8):
    """All biography sitemaps, newest first. Saved ones are kept, so a failed fetch loses nothing."""
    try:
        found = {b["link"]: b for b in json.loads(get(BASE + "biography.json"))}
    except Exception as error:
        print("No saved biographies", error)
        found = {}
    for number in range(1, files + 1):  # later files appear on their own as the site grows
        for bio in attempt(f"{SITE}sitemap-biography-{number}.xml", from_bio_sitemap):
            found[bio["link"]] = bio
    return sorted(found.values(), key=lambda b: b["date"], reverse=True)


def biography_page(bios, news=()):
    esc = html.escape
    cards = ""
    for bio in bios:
        picture = (f'<img src="{esc(bio["image"])}" alt="{esc(bio["name"])}" loading="lazy" decoding="async">'
                   if bio["image"] else "")
        cards += f'<a class="card bio" href="{esc(bio["link"])}" {NEW}>{picture}<div><h2>{esc(bio["name"])}</h2></div></a>'
    url = BASE + "biography.html"
    title = "Biography: फिल्मी और चर्चित हस्तियों की जीवनी | Anaya Media"
    summary = "फिल्म, संगीत और सोशल मीडिया से जुड़ी चर्चित हस्तियों की biography। पूरी जानकारी Panthalassa News पर।"
    head = (f'<link rel="canonical" href="{url}"><meta name="description" content="{summary}">'
            '<meta name="robots" content="index, follow, max-image-preview:large">')
    header = (f'<a class="logo" href="./">Anaya Media</a>'
              '<input id="search" type="search" placeholder="नाम खोजें" aria-label="Naam khojein">')
    body = (menu(news, "./", "biography") + f'<h1>Biography</h1><p>{summary}</p><div class="cards">{cards}</div>'
            '<p id="none" hidden>Koi naam nahi mila.</p>')
    return layout(title, head, header, body)


def add_text(news, limit=80):
    """Fetch the short description for articles that came without one (sitemap entries)."""
    for item in [i for i in news if not i.get("description")][:limit]:
        try:
            meta = Meta()
            meta.feed(get(item["link"]).decode("utf-8", "replace"))
            item["description"] = meta.tags.get("og:description", meta.tags.get("description", ""))[:300]
        except Exception as error:
            print("No text for", item["link"], error)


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
    # feeds send quotes as codes like &#039; ; decode them, saved articles included
    return [{**i, "title": html.unescape(html.unescape(i["title"])),
             "description": i.get("description", "")[:300]} for i in ordered]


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
    # own articles are read from the folder every time, so a deleted file disappears
    news = merge([i for i in old if not i.get("own")], from_date_pages(known), sitemap, rss)
    print("Total", len(news))
    add_text(news)
    print("Without text", sum(not i.get("description") for i in news))
    own = own_articles()
    print("Own articles", len(own))
    news = sorted(own + news, key=lambda i: datetime.fromisoformat(i["pubDate"].replace("Z", "+00:00")).replace(tzinfo=None), reverse=True)
    page = render(news)
    with open("new_urls.json", "w", encoding="utf-8") as f:
        json.dump(new_urls(old, news, os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"), f)
    os.makedirs("public", exist_ok=True)
    with open("public/index.html", "w", encoding="utf-8") as f:
        f.write(page)
    shutil.copy("assets/whatsapp-banner.jpg", "public/whatsapp-banner.jpg")
    bios = biographies()
    print("Biographies", len(bios))
    with open("public/biography.html", "w", encoding="utf-8") as f:
        f.write(biography_page(bios, news))
    with open("public/biography.json", "w", encoding="utf-8") as f:
        json.dump(bios, f, ensure_ascii=False)
    os.makedirs("public/n", exist_ok=True)
    for item in news:
        with open(f"public/n/{slug(item)}.html", "w", encoding="utf-8") as f:
            f.write(preview(item, news))
    with open("public/sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap_xml(news))
    with open("public/news-sitemap.xml", "w", encoding="utf-8") as f:
        f.write(news_sitemap_xml(news))
    with open("public/news.json", "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False)

"""Put every page at its final folder URL and stamp the site-wide SEO bits.

Run it after any build script (they write flat name.html files at the root):

    python3 scripts/build_posts.py && python3 scripts/build_cases.py
    python3 scripts/finalize.py

It is safe to re-run. It:
  - moves flat pages to folder URLs: case-*.html -> /work/<slug>/,
    posts -> /resources/<slug>/, work/about/contact/resources/authors -> /<name>/
  - rewrites relative links and asset paths to root-relative ones
  - adds the Google tag, Microsoft Clarity, a self-referencing canonical tag and a
    plain HTML main nav to every page
  - makes small WebP copies of images and points srcset at them (the .jpg stays as
    src, for feeds, social cards and image search); lazy-loads images below the fold
  - loads Google Fonts without blocking the first paint
  - adds JSON-LD to pages that have none (case studies, lists, contact, legal)
  - warns about any <title> Google is likely to cut off (over 60 characters)
  - writes sitemap.xml, robots.txt and vercel.json (301s from the old .html URLs)
  - writes /resources/seo-zombie/feed.xml (RSS, newest 50 SEO Zombie posts) and
    links it from every page's <head> so feed readers and Flipboard find it
  - writes llms.txt: every sitemap page, grouped by section, with its title and
    meta description (edit LLMS_INTRO below to change the summary at the top)

The live domain lives in SITE_URL below. When you get your own domain, change
that one line (or run with SITE_URL=https://yourdomain.com), add the old host to
OLD_HOSTS, and re-run.
"""
import datetime
import hashlib
import html as html_lib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

SITE_URL = os.environ.get("SITE_URL", "https://www.misherwebmaster.com").rstrip("/")
# Hosts the site used to live on. Absolute links to them are rewritten to SITE_URL,
# and vercel.json 301s any request that arrives on them to the same path on SITE_URL.
OLD_HOSTS = ["misher-portfolio.vercel.app"]

ROOT = Path(__file__).resolve().parent.parent
CORE = {"work", "about", "contact", "resources", "authors"}
# Case study file slug -> URL slug, where they differ.
WORK_SLUGS = {"imagineart-programmatic": "imagineart-programmatic-seo"}
NAV = [("tools", "/seo-tools/", "Free SEO tools"), ("home", "/", "Home"), ("work", "/work/", "Work"), ("about", "/about/", "About"),
       ("services", "/seo-services/", "SEO services"), ("resources", "/resources/", "Resources"), ("contact", "/contact/", "Contact")]
# Pages that were live at a folder URL and then moved: old path -> new path.
MOVED = {"/resources/seo-is-dead/": "/resources/seo-zombie/"}
# The first ad landing page, renamed before its ads ran.
MOVED["/lp/aeo-geo/"] = "/lp/aeo-geo-services-in-pakistan/"
# The free tools launched at /tools/ and moved to /seo-tools/ the same week.
MOVED.update({f"/tools/{t}": f"/seo-tools/{t}" for t in (
    "", "ai-readiness-checker/", "ai-crawler-checker/", "llms-txt-generator/", "schema-generator/", "serp-preview/")})
# News posts (SEO Zombie) live under this folder; blog posts sit directly under /resources/.
# News posts first published at /resources/<slug>/ get a 301 to their SEO Zombie URL.
NEWS_DIR = "/resources/seo-zombie/"
# lp/ holds noindex ad landing pages: no canonical, sitemap or llms.txt entry.
SKIP_DIRS = {"lp", "news-desk", "scripts", "assets", "node_modules", ".git", ".claude"}
# Source folders under a served folder: the free tools pages are pages, Crawl Lens is not.
SKIP_PATHS = {"tools/crawl-lens"}


def url_for(name, html):
    """Final URL path for a flat page called name.html."""
    if name == "index":
        return "/"
    if name in CORE:
        return f"/{name}/"
    if name.startswith("case-"):
        slug = name[5:]
        return f"/work/{WORK_SLUGS.get(slug, slug)}/"
    if 'data-page="post"' in html and '"@type": "NewsArticle"' in html:
        return f"{NEWS_DIR}{name}/"
    if 'data-page="post"' in html or 'data-page="news"' in html:
        return f"/resources/{name}/"
    sys.exit(f"Don't know where {name}.html belongs: add a rule to url_for().")


def file_for(url):
    return ROOT / url.strip("/") / "index.html" if url != "/" else ROOT / "index.html"


# sitemap lastmod: the date a page's own content last changed. Template edits that
# touch every page (nav, footer, scripts, contact buttons) don't count,
# so Google can trust the dates. Posts carry their content date as dateModified;
# other pages are fingerprinted, and the date of each fingerprint is kept in
# scripts/lastmod.json (seeded from git history by scripts/seed_lastmod.py).
LASTMOD_DB = ROOT / "scripts" / "lastmod.json"
_BOILERPLATE = [re.compile(p, re.S | re.I) for p in (
    r"<script\b.*?</script>", r"<style\b.*?</style>", r"<noscript\b.*?</noscript>", r"<svg\b.*?</svg>",
    r"<nav\b.*?</nav>", r"<footer\b.*?</footer>",
    r'<a class="btn [^"]*cta-btn[^"]*"[^>]*>.*?</a>')]


def content_fingerprint(html):
    """Hash of the page's visible text, minus site-wide boilerplate."""
    for rx in _BOILERPLATE:
        html = rx.sub(" ", html)
    m = re.search(r"<body\b[^>]*>(.*)</body>", html, re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", m.group(1) if m else html)
    text = " ".join(html_lib.unescape(text).split())
    return hashlib.sha1(text.encode()).hexdigest()[:16]


def load_lastmod_db():
    try:
        return json.loads(LASTMOD_DB.read_text())
    except (OSError, ValueError):
        return {}


def lastmod(url, path, db):
    """Date the page's content last changed (see LASTMOD_DB above)."""
    html = path.read_text()
    m = re.search(r'"dateModified": "(\d{4}-\d{2}-\d{2})', html)
    if m:
        return m.group(1)
    fp = content_fingerprint(html)
    entry = db.get(url)
    if not entry or entry.get("fp") != fp:
        entry = db[url] = {"fp": fp, "date": datetime.date.today().isoformat()}
    return entry["date"]


# Google tag (GTM container), placed right after <head> on every page, as Google asks.
GOOGLE_TAG = """<!-- Google tag -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-PTXSNM7Q"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
<!-- End Google tag -->"""

# Microsoft Clarity (heatmaps and session recordings), placed right after the Google tag.
CLARITY_TAG = """<!-- Microsoft Clarity -->
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "zuqv2eaqau");
</script>
<!-- End Microsoft Clarity -->"""


def all_pages():
    for p in sorted(ROOT.rglob("index.html")):
        rel = p.relative_to(ROOT)
        if not SKIP_DIRS & set(rel.parts) and not any(rel.as_posix().startswith(x + "/") for x in SKIP_PATHS):
            yield p


# llms.txt (https://llmstxt.org): a markdown map of the site for AI assistants.
LLMS_INTRO = """# Misher Webmaster

> Misher Webmaster is the SEO and content strategy practice of Zahida Misher, based in Islamabad, Pakistan. It helps brands grow organic traffic in Google and get cited in AI search (ChatGPT, Gemini, Perplexity, Google AI Overviews and AI Mode). Services cover SEO audits, keyword research, content strategy, technical SEO, link building, digital PR, conversion rate optimization and generative engine optimization (AEO/GEO).

The site has five parts: SEO services, free SEO tools for AI search, case studies (Work), Search Notes (guides and tool comparisons) and SEO Zombie (news on algorithm updates, AI search and SEO tools, newest first below).
"""
# Fixed link text for hub pages, so their <title> (often a keyword title) isn't used.
LLMS_NAMES = {"/": "Home", "/about/": "About", "/authors/": "Authors", "/contact/": "Contact",
              "/work/": "Work: all case studies", "/resources/": "Search Notes: all guides",
              "/seo-services/": "SEO services", "/seo-tools/": "Free SEO tools: all tools", NEWS_DIR: "SEO Zombie: all news"}
# Search Notes posts whose slug matches this go under tool comparisons, not guides.
LLMS_TOOL_POST = re.compile(r"ahrefs|semrush|moz|similarweb|-tools$")
LLMS_SECTIONS = ["About", "SEO services", "Free SEO tools", "Case studies", "Search Notes: guides",
                 "Search Notes: tool comparisons", "SEO Zombie: news", "Optional"]


def llms_section(url):
    if "/page/" in url or url in ("/privacy/", "/terms/"):
        return "Optional"
    if url.startswith("/seo-services/"):
        return "SEO services"
    if url.startswith("/seo-tools/"):
        return "Free SEO tools"
    if url.startswith("/work/"):
        return "Case studies"
    if url.startswith(NEWS_DIR):
        return "SEO Zombie: news"
    if url.startswith("/resources/"):
        slug = url.strip("/").split("/")[-1]
        return "Search Notes: tool comparisons" if LLMS_TOOL_POST.search(slug) else "Search Notes: guides"
    return "About"


# Google News sitemap: SEO Zombie posts first published in the last two days, as
# Google asks. https://developers.google.com/search/docs/crawling-indexing/sitemaps/news-sitemap
# It is rebuilt on every run, so older posts drop out as the site is rebuilt.
NEWS_PUBLICATION = "Misher Webmaster"


def news_time(iso):
    """datePublished as an aware datetime; a bare date counts as midnight UTC."""
    t = datetime.datetime.fromisoformat(iso if "T" in iso else iso + "T00:00:00+00:00")
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def write_news_sitemap(pages):
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=48)
    entries = []
    for url, path in pages:
        if not url.startswith(NEWS_DIR) or url == NEWS_DIR or url.startswith(NEWS_DIR + "page/"):
            continue
        s = path.read_text()
        pub = re.search(r'"datePublished": "([^"]+)"', s)
        head = re.search(r'"headline": "((?:[^"\\]|\\.)*)"', s)
        if not pub or not head or news_time(pub.group(1)) < cutoff:
            continue
        title = html_lib.escape(json.loads(f'"{head.group(1)}"'), quote=False)
        entries.append((pub.group(1), url, title))
    entries.sort(reverse=True)
    (ROOT / "news-sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
        + "".join(f"  <url>\n    <loc>{SITE_URL}{url}</loc>\n    <news:news>\n"
                  f"      <news:publication><news:name>{NEWS_PUBLICATION}</news:name>"
                  f"<news:language>en</news:language></news:publication>\n"
                  f"      <news:publication_date>{pub}</news:publication_date>\n"
                  f"      <news:title>{title}</news:title>\n    </news:news>\n  </url>\n"
                  for pub, url, title in entries[:1000])
        + "</urlset>\n")


# RSS feed for SEO Zombie, newest first: Flipboard, feed readers (Feedly, Inoreader)
# and newsletter tools read it to pick up new posts on their own.
FEED_PATH = NEWS_DIR + "feed.xml"
FEED_TITLE = "SEO Zombie by Misher Webmaster"
FEED_DESC = ("What really died in SEO, what is still walking and what works now: "
             "algorithm updates, AI search and SEO tool news, with what to do next.")
FEED_LIMIT = 50


def news_article(s):
    """The page's NewsArticle JSON-LD as a dict, or None."""
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for node in data.get("@graph", [data]):
            if node.get("@type") == "NewsArticle":
                return node
    return None


FEED_SUMMARY_MIN, FEED_SUMMARY_MAX = 300, 700  # Flipboard asks for 300+ characters


def feed_summary(s, fallback):
    """Opening paragraphs of the article as plain text, cut at a sentence once it
    passes FEED_SUMMARY_MIN characters; the meta description if there are none."""
    body = re.search(r'<article\b[^>]*>(.*?)</article>', s, re.S)
    text = ""
    for para in re.findall(r'<p\b[^>]*>(.*?)</p>', body.group(1) if body else "", re.S):
        if para.strip().startswith("<em>"):  # "This is a developing story" notes
            continue
        plain = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", para))).strip()
        if plain:
            text = f"{text} {plain}".strip()
        if len(text) >= FEED_SUMMARY_MIN:
            break
    if len(text) < len(fallback):
        return fallback
    if len(text) > FEED_SUMMARY_MAX:
        cut = text.rfind(". ", FEED_SUMMARY_MIN, FEED_SUMMARY_MAX)
        text = text[:cut + 1] if cut > 0 else text[:FEED_SUMMARY_MAX].rsplit(" ", 1)[0] + "…"
    return text


def image_enclosure(url):
    """(url, bytes, MIME type) for a cover image this site serves, else None."""
    if not url.startswith(SITE_URL + "/"):
        return None
    path = ROOT / url[len(SITE_URL) + 1:]
    types = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
    if not path.is_file() or path.suffix.lower() not in types:
        return None
    return url, path.stat().st_size, types[path.suffix.lower()]


def write_rss_feed(pages):
    esc = lambda v: html_lib.escape(v, quote=True)
    items = []
    for url, path in pages:
        if not url.startswith(NEWS_DIR) or url == NEWS_DIR or url.startswith(NEWS_DIR + "page/"):
            continue
        page = path.read_text()
        art = news_article(page)
        if not art or not art.get("datePublished") or not art.get("headline"):
            continue
        images = art.get("image") or []
        image = images[0].get("url") if images and isinstance(images[0], dict) else None
        art["summary"] = feed_summary(page, art.get("description", ""))
        items.append((news_time(art["datePublished"]), url, art, image))
    items.sort(key=lambda i: i[0], reverse=True)
    items = items[:FEED_LIMIT]
    rfc = lambda t: t.strftime("%a, %d %b %Y %H:%M:%S %z")
    built = items[0][0] if items else datetime.datetime.now(datetime.timezone.utc)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
           'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:media="http://search.yahoo.com/mrss/">',
           "  <channel>",
           f"    <title>{esc(FEED_TITLE)}</title>",
           f"    <link>{SITE_URL}{NEWS_DIR}</link>",
           f"    <description>{esc(FEED_DESC)}</description>",
           "    <language>en</language>",
           f"    <lastBuildDate>{rfc(built)}</lastBuildDate>",
           f'    <atom:link href="{SITE_URL}{FEED_PATH}" rel="self" type="application/rss+xml"/>']
    for when, url, art, image in items:
        link = f"{SITE_URL}{url}"
        out += ["    <item>",
                f"      <title>{esc(art['headline'])}</title>",
                f"      <link>{link}</link>",
                f'      <guid isPermaLink="true">{link}</guid>',
                f"      <pubDate>{rfc(when)}</pubDate>"]
        author = (art.get("author") or {}).get("name") if isinstance(art.get("author"), dict) else None
        if author:
            out.append(f"      <dc:creator>{esc(author)}</dc:creator>")
        if art.get("summary"):
            out.append(f"      <description>{esc(art['summary'])}</description>")
        if art.get("articleSection"):
            out.append(f"      <category>{esc(art['articleSection'])}</category>")
        if image:
            enc = image_enclosure(image)
            if enc:
                out.append(f'      <enclosure url="{esc(enc[0])}" length="{enc[1]}" type="{enc[2]}"/>')
            out.append(f'      <media:content url="{esc(image)}" medium="image"/>')
        out.append("    </item>")
    out += ["  </channel>", "</rss>", ""]
    (ROOT / FEED_PATH.strip("/")).write_text("\n".join(out))


def write_llms(pages):
    groups = {name: [] for name in LLMS_SECTIONS}
    for url, path in pages:
        s = path.read_text()
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        title = html_lib.unescape(t.group(1).strip()) if t else url
        title = re.sub(r"\s+[|—–]\s+(Misher Webmaster|Zahida Misher|Case study|Research)$", "", title)
        title = LLMS_NAMES.get(url, title).replace("[", "(").replace("]", ")")
        desc = html_lib.unescape(d.group(1).strip()) if d else ""
        pub = re.search(r'"datePublished": "([^"]+)"', s)
        groups[llms_section(url)].append((url, title, desc, pub.group(1) if pub else ""))
    out = [LLMS_INTRO]
    for name, items in groups.items():
        if not items:
            continue
        # Hub page first, then by URL (keeps service sub-pages under their category);
        # news newest first.
        items.sort(key=lambda i: i[0])
        if name == "SEO Zombie: news":
            items.sort(key=lambda i: i[3], reverse=True)
        items.sort(key=lambda i: i[0] not in LLMS_NAMES)
        out.append(f"## {name}\n")
        out += [f"- [{title}]({SITE_URL}{url})" + (f": {desc}" if desc and name != "Optional" else "")
                for url, title, desc, _ in items]
        out.append("")
    (ROOT / "llms.txt").write_text("\n".join(out))


# Responsive images. Widths to make per assets/ folder; the full width is always added.
IMG_WIDTHS = {"covers": (400, 640, 960), "authors": (256,), "services": (160, 480)}
IMG_DEFAULT_WIDTHS = (640, 960)
_IMG = re.compile(r'<img\b[^>]*\bsrc="(/assets/[^"\x27\s]+\.(?:jpe?g|png))"[^>]*>')
_ART = re.compile(r'<img class="art"[^>]*>')


def webp_variants(src):
    """[(url, width)] of WebP copies of an image, making the missing or outdated ones."""
    path = ROOT / src.lstrip("/")
    with Image.open(path) as im:
        full = im.width
        folder = path.parent.name
        out = []
        for w in [w for w in IMG_WIDTHS.get(folder, IMG_DEFAULT_WIDTHS) if w < full] + [full]:
            dest = path.with_name(f"{path.stem}-{w}w.webp")
            if not dest.exists() or dest.stat().st_mtime < path.stat().st_mtime:
                small = im.convert("RGBA" if im.mode in ("RGBA", "P") else "RGB")
                small = small.resize((w, round(im.height * w / full)), Image.LANCZOS)
                small.save(dest, "WEBP", quality=78, method=6)
            out.append(("/" + dest.relative_to(ROOT).as_posix(), w))
    return out


def img_sizes(tag, src, lead):
    """The sizes attribute: how wide the image is drawn."""
    width = re.search(r'\bwidth="(\d+)"', tag)
    width = int(width.group(1)) if width else None
    if "/authors/" in src:
        return f"{width}px" if width and width < 200 else "(max-width: 700px) 90vw, 420px" if width else "72px"
    if width and width < 200:
        return f"{width}px"
    if "/covers/" in src:
        return "(max-width: 900px) 82vw, 640px" if lead else "(max-width: 700px) 82vw, 400px"
    if re.fullmatch(r"/assets/hero-[a-z]+\.jpg", src):
        return "96px"
    return "(max-width: 900px) 92vw, 800px"


def responsive_images(s, cache={}):
    """srcset for every raster image; first art image high priority, art after the 4th lazy."""
    # Drop what an earlier run added (not on tags written inside scripts).
    s = re.sub(r'<img\b[^>\x27]*>', lambda m: re.sub(r' (?:srcset|sizes|fetchpriority)="[^"]*"', "", m[0]), s)
    arts = [m.start() for m in _ART.finditer(s)]
    order = {pos: i for i, pos in enumerate(arts)}

    def fix(m):
        tag, n = m.group(0), order.get(m.start())
        src = _IMG.fullmatch(tag)
        extra = ""
        if n is not None and n >= 4 and "loading=" not in tag:
            extra += ' loading="lazy"'
        if src:
            v = cache.setdefault(src.group(1), webp_variants(src.group(1)))
            extra += f' srcset="{", ".join(f"{u} {w}w" for u, w in v)}" sizes="{img_sizes(tag, src.group(1), n == 0)}"'
        if n == 0:
            extra += ' fetchpriority="high"'
        return re.sub(r"\s*/?>$", "", tag) + extra + ">" if extra else tag
    return re.sub(r"<img\b[^>]*>", fix, s)


# Google Fonts: fetched as a print stylesheet, switched on once loaded, so text shows
# right away in the fallback font. The noscript copy covers visitors without JavaScript.
_FONT = re.compile(r'<link href="(https://fonts\.googleapis\.com/css2[^"]+)" rel="stylesheet">')


def async_fonts(s):
    s = re.sub(r'<!-- Fonts -->.*?href="(https://fonts[^"]+)".*?<!-- End fonts -->',
               r'<link href="\1" rel="stylesheet">', s, flags=re.S)
    return _FONT.sub(lambda m: '<!-- Fonts --><link href="%s" rel="stylesheet" media="print" onload="this.media=\'all\'">'
                     '<noscript><link href="%s" rel="stylesheet"></noscript><!-- End fonts -->' % (m[1], m[1]), s)


# JSON-LD for pages whose builder doesn't write any.
def auto_schema(s, url):
    s = re.sub(r"\n?<!-- Page schema -->.*?<!-- End page schema -->", "", s, flags=re.S)
    if "application/ld+json" in s:
        return s
    text = lambda h: " ".join(html_lib.unescape(re.sub(r"<[^>]+>", " ", h)).split())
    abs_ = lambda u: SITE_URL + u
    title = text(re.search(r"<title>(.*?)</title>", s, re.S)[1])
    h1 = text(re.search(r"<h1\b[^>]*>(.*?)</h1>", s, re.S)[1])
    desc = html_lib.unescape(re.search(r'<meta name="description" content="([^"]*)"', s)[1])
    person = {"@type": "Person", "@id": abs_("/about/#person"), "name": NEWS_PUBLICATION, "url": abs_("/about/")}
    site = {"@id": abs_("/#website")}
    page = {"@type": "WebPage", "@id": abs_(url) + "#webpage", "url": abs_(url), "name": title,
            "description": desc, "inLanguage": "en", "isPartOf": site}
    crumbs = [("Home", "/")]
    graph = [page]
    parts = url.strip("/").split("/")
    if parts[0] == "work" and len(parts) == 2:
        crumbs.append(("Work", "/work/"))
        if parts[1] == "writing":
            page["@type"] = "CollectionPage"
        else:
            graph.append({"@type": "Article", "@id": abs_(url) + "#article", "headline": title, "description": desc,
                          "inLanguage": "en", "author": person, "publisher": {"@id": person["@id"]},
                          "mainEntityOfPage": {"@id": page["@id"]}})
            art = re.search(r'<img class="art"[^>]*src="([^"]+)"', s)
            if art:
                graph[-1]["image"] = abs_(art[1])
    elif parts[0] == "contact":
        page["@type"] = "ContactPage"
        page["about"] = person
    elif parts[0] in ("work", "resources"):
        page["@type"] = "CollectionPage"
        items, body = {}, s[s.index("<main"):]
        for m in re.finditer(r'<a\b[^>]*href="(/(?:work|resources)/[^"#]+/)"[^>]*>((?:(?!</a>).)*?<h[23][^>]*>(.*?)</h[23]>)', body, re.S):
            if "/page/" not in m[1] and m[1] not in ("/resources/seo-zombie/",):
                items.setdefault(m[1], text(m[3]))
        page["mainEntity"] = {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i, "url": abs_(u), "name": n} for i, (u, n) in enumerate(items.items(), 1)]}
        if parts[0] == "resources" and len(parts) > 1:
            crumbs.append(("Resources", "/resources/"))
            if parts[1] == "seo-zombie":
                crumbs.append(("SEO Zombie", NEWS_DIR))
    name = f"Page {parts[-1]}" if "page" in parts else h1 if len(parts) > 1 else title.split(" — ")[0]
    graph.append({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": abs_(u)}
        for i, (n, u) in enumerate(crumbs + [(name, url)], 1)]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return s.replace("</head>", f'<!-- Page schema --><script type="application/ld+json">{data}</script>'
                     "<!-- End page schema -->\n</head>", 1)


def main():
    # 1. Move flat pages into folders, remembering old name -> new URL.
    old_to_new = {"index": "/"}
    for p in sorted(ROOT.glob("*.html")):
        if p.name == "index.html":
            continue
        html = p.read_text()
        url = url_for(p.stem, html)
        dest = file_for(url)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html)
        p.unlink()
        old_to_new[p.stem] = url
        # A news post built before news moved under SEO Zombie: drop its old folder.
        stale = ROOT / "resources" / p.stem / "index.html"
        if url.startswith(NEWS_DIR) and url != NEWS_DIR and stale != dest and stale.exists():
            stale.unlink()
            stale.parent.rmdir()
    # Pages moved in earlier runs: rebuild the map from the folders.
    for p in all_pages():
        url = "/" + p.parent.relative_to(ROOT).as_posix() + "/" if p.parent != ROOT else "/"
        parts = url.strip("/").split("/")
        if len(parts) == 1 and parts[0]:
            old_to_new.setdefault(parts[0], url)
        elif len(parts) == 2 and parts[0] == "resources":
            old_to_new.setdefault(parts[1], url)
        elif len(parts) == 3 and parts[:2] == ["resources", "seo-zombie"] and parts[2] != "page":
            old_to_new.setdefault(parts[2], url)
            MOVED.setdefault(f"/resources/{parts[2]}/", url)
        elif len(parts) == 2 and parts[0] == "work":
            back = {v: k for k, v in WORK_SLUGS.items()}
            old_to_new.setdefault("case-" + back.get(parts[1], parts[1]), url)

    def resolve(v, page):
        if re.match(r"(https?:|mailto:|tel:|data:|#|\?|/)", v):
            return v
        m = re.fullmatch(r"([a-z0-9-]+)\.html(#.*)?", v)
        if m:
            if m.group(1) not in old_to_new:
                sys.exit(f"{page}: link to missing page {v}")
            return old_to_new[m.group(1)] + (m.group(2) or "")
        return "/" + v

    # 2. Rewrite links, canonical and nav on every page.
    pages = []
    for p in all_pages():
        url = "/" if p.parent == ROOT else "/" + p.parent.relative_to(ROOT).as_posix() + "/"
        pages.append((url, p))
        s = p.read_text()
        for host in OLD_HOSTS:
            s = re.sub(r"https?://" + re.escape(host), SITE_URL, s)
        s = re.sub(r'\b(href|src)="([^"]+)"', lambda m: f'{m.group(1)}="{resolve(m.group(2), url)}"', s)

        def ld(m):
            v = resolve(m.group(2), url)
            return f'"{m.group(1)}": "{SITE_URL + v if v.startswith("/") else v}"'
        s = re.sub(r'"(item|url|image|@id)": "([^"]+)"', ld, s)

        s = re.sub(r"\n?<!-- Google tag -->.*?<!-- End Google tag -->", "", s, flags=re.S)
        s = re.sub(r"\n?<!-- Microsoft Clarity -->.*?<!-- End Microsoft Clarity -->", "", s, flags=re.S)
        s = re.sub(r"(<head(?:\s[^>]*)?>)", lambda m: m.group(1) + "\n" + GOOGLE_TAG + "\n" + CLARITY_TAG, s, count=1)

        s = re.sub(r'\n?<link rel="canonical"[^>]*>', "", s)
        s = re.sub(r'\n?<link rel="alternate" type="application/rss\+xml"[^>]*>', "", s)
        canon = (f'\n<link rel="canonical" href="{SITE_URL}{url}">'
                 f'\n<link rel="alternate" type="application/rss+xml" title="{FEED_TITLE}" href="{SITE_URL}{FEED_PATH}">')
        m = re.search(r'<meta name="description"[^>]*>', s)
        s = s[:m.end()] + canon + s[m.end():] if m else re.sub(r"\n*</head>", canon + "\n</head>", s, count=1)

        s = re.sub(r'<nav class="nav" aria-label="Main" data-static>.*?</nav>\n', "", s, flags=re.S)
        page = re.search(r'<body[^>]*data-page="([^"]*)"', s).group(1)
        links = "".join(
            f'<a href="{href}" aria-label="{label}"'
            + (' aria-current="page"' if key == page or (page, key) in (("post", "resources"), ("news", "resources"), ("project", "work")) else "")
            + f'><span class="sr">{label}</span></a>'
            for key, href, label in NAV)
        nav = f'<nav class="nav" aria-label="Main" data-static>{links}</nav>\n'
        s = re.sub(r"(<body[^>]*>\n?)", lambda m: m.group(1) + nav, s, count=1)
        s = auto_schema(async_fonts(responsive_images(s)), url)
        title = html_lib.unescape(re.search(r"<title>(.*?)</title>", s, re.S)[1].strip())
        if len(title) > 60:
            print(f"warning: {url} title is {len(title)} characters, keep it to 60: {title}")
        p.write_text(s)

    # 3. sitemap.xml, robots.txt, vercel.json
    pages.sort(key=lambda up: (up[0] != "/", up[0].count("/"), up[0]))
    urls = [u for u, _ in pages]
    db = load_lastmod_db()
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE_URL}{u}</loc><lastmod>{lastmod(u, p, db)}</lastmod></url>\n"
                  for u, p in pages)
        + "</urlset>\n")
    LASTMOD_DB.write_text(json.dumps({u: db[u] for u in sorted(db) if u in set(urls)}, indent=1) + "\n")
    write_news_sitemap(pages)
    write_rss_feed(pages)
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\nSitemap: {SITE_URL}/news-sitemap.xml\n")
    redirects = [{"source": f"/{old}.html", "destination": new, "permanent": True}
                 for old, new in sorted(old_to_new.items())]
    redirects += [{"source": old, "destination": new, "permanent": True} for old, new in MOVED.items()]
    # Send every request on an old host to the same path on the real domain, first.
    # A regex catch-all: "/:path*" skips URLs that end in "/", which is every page here.
    redirects = [{"source": "/(.*)", "has": [{"type": "host", "value": host}],
                  "destination": f"{SITE_URL}/$1", "permanent": True}
                 for host in OLD_HOSTS if host not in SITE_URL] + redirects
    (ROOT / "vercel.json").write_text(json.dumps(
        {"trailingSlash": True, "redirects": redirects, "headers": [
            # OpenAI plugin domain verification: the token must be served as plain text.
            {"source": "/.well-known/openai-apps-challenge",
             "headers": [{"key": "Content-Type", "value": "text/plain; charset=utf-8"}]}]}, indent=2) + "\n")
    write_llms(pages)
    print(f"{len(urls)} pages finalized for {SITE_URL}; sitemap.xml, robots.txt, vercel.json, llms.txt written")


if __name__ == "__main__":
    main()

"""Put every page at its final folder URL and stamp the site-wide SEO bits.

Run it after any build script (they write flat name.html files at the root):

    python3 scripts/build_posts.py && python3 scripts/build_cases.py
    python3 scripts/finalize.py

It is safe to re-run. It:
  - moves flat pages to folder URLs: case-*.html -> /work/<slug>/,
    posts -> /resources/<slug>/, work/about/contact/resources/authors -> /<name>/
  - rewrites relative links and asset paths to root-relative ones
  - adds a self-referencing canonical tag and a plain HTML main nav to every page
  - writes sitemap.xml, robots.txt and vercel.json (301s from the old .html URLs)

The live domain lives in SITE_URL below. When you get your own domain, change
that one line (or run with SITE_URL=https://yourdomain.com), add the old host to
OLD_HOSTS, and re-run.
"""
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SITE_URL = os.environ.get("SITE_URL", "https://www.misherwebmaster.com").rstrip("/")
# Hosts the site used to live on. Absolute links to them are rewritten to SITE_URL,
# and vercel.json 301s any request that arrives on them to the same path on SITE_URL.
OLD_HOSTS = ["misher-portfolio.vercel.app"]

ROOT = Path(__file__).resolve().parent.parent
CORE = {"work", "about", "contact", "resources", "authors"}
# Case study file slug -> URL slug, where they differ.
WORK_SLUGS = {"imagineart-programmatic": "imagineart-programmatic-seo"}
NAV = [("home", "/", "Home"), ("work", "/work/", "Work"), ("about", "/about/", "About"),
       ("services", "/seo-services/", "SEO services"), ("resources", "/resources/", "Resources"), ("contact", "/contact/", "Contact")]
# Pages that were live at a folder URL and then moved: old path -> new path.
MOVED = {"/resources/seo-is-dead/": "/resources/seo-zombie/"}
# News posts (SEO Zombie) live under this folder; blog posts sit directly under /resources/.
# News posts first published at /resources/<slug>/ get a 301 to their SEO Zombie URL.
NEWS_DIR = "/resources/seo-zombie/"
SKIP_DIRS = {"tools", "news-desk", "scripts", "assets", "node_modules", ".git", ".claude"}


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


def lastmod(path):
    """Date the page last changed: its last commit, or today if it has uncommitted edits."""
    rel = path.relative_to(ROOT).as_posix()
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
        if not dirty:
            out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=ROOT,
                                 capture_output=True, text=True).stdout.strip()
            if out:
                return out
    except OSError:
        pass
    return datetime.date.today().isoformat()


# Google tag (GTM container), placed right after <head> on every page, as Google asks.
GOOGLE_TAG = """<!-- Google tag -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-W7FC65R2"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
</script>
<!-- End Google tag -->"""


def all_pages():
    for p in sorted(ROOT.rglob("index.html")):
        if not SKIP_DIRS & set(p.relative_to(ROOT).parts):
            yield p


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
        if re.match(r"(https?:|mailto:|tel:|data:|#|/)", v):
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
        s = re.sub(r"(<head(?:\s[^>]*)?>)", lambda m: m.group(1) + "\n" + GOOGLE_TAG, s, count=1)

        s = re.sub(r'\n?<link rel="canonical"[^>]*>', "", s)
        canon = f'\n<link rel="canonical" href="{SITE_URL}{url}">'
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
        p.write_text(s)

    # 3. sitemap.xml, robots.txt, vercel.json
    pages.sort(key=lambda up: (up[0] != "/", up[0].count("/"), up[0]))
    urls = [u for u, _ in pages]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE_URL}{u}</loc><lastmod>{lastmod(p)}</lastmod></url>\n"
                  for u, p in pages)
        + "</urlset>\n")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    redirects = [{"source": f"/{old}.html", "destination": new, "permanent": True}
                 for old, new in sorted(old_to_new.items())]
    redirects += [{"source": old, "destination": new, "permanent": True} for old, new in MOVED.items()]
    # Send every request on an old host to the same path on the real domain, first.
    # A regex catch-all: "/:path*" skips URLs that end in "/", which is every page here.
    redirects = [{"source": "/(.*)", "has": [{"type": "host", "value": host}],
                  "destination": f"{SITE_URL}/$1", "permanent": True}
                 for host in OLD_HOSTS if host not in SITE_URL] + redirects
    (ROOT / "vercel.json").write_text(json.dumps(
        {"trailingSlash": True, "redirects": redirects}, indent=2) + "\n")
    print(f"{len(urls)} pages finalized for {SITE_URL}; sitemap.xml, robots.txt, vercel.json written")


if __name__ == "__main__":
    main()

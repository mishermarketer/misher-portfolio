"""Build the Search Notes blog: one <slug>.html per post, plus resources.html.

Posts are written as Markdown in the Dakyanusi repo
(blogs/portfolio-seo/<slug>/post.md). This script turns the ones listed in
POSTS into pages in the same layout as the rest of the site, and rebuilds the
Resources page so every card links to a real post.

    pip install markdown
    python3 scripts/build_posts.py [path/to/blogs/portfolio-seo]

To publish more posts, add their slugs to POSTS (and to a slot in
RESOURCES_SLOTS if they should appear on the Resources page) and re-run.
"""
import json
import re
import sys
from html import escape, unescape
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Documents/Dakyanusi/blogs/portfolio-seo"
NAME = "Zahida Misher"
PUBLISHED = ("2026-12-16", "16 Dec 2026")

# Published posts, in calendar order (the first 26 of the content plan).
POSTS = [
    "content-strategy", "how-to-do-seo-yourself", "keyword-research-checklist",
    "how-to-turn-off-ai-mode", "how-to-write-a-blog-post", "what-is-a-title-tag",
    "google-search-console-vs-google-analytics", "technical-seo-vs-on-page-seo",
    "what-are-backlinks", "seo-for-small-business", "what-is-a-content-calendar",
    "what-is-ai-seo", "ahrefs-vs-semrush", "content-audit",
    "how-to-become-an-seo-specialist", "how-to-write-a-content-brief",
    "seo-report-template", "ahrefs-pricing", "seo-content-strategy",
    "ahrefs-alternatives", "how-to-build-backlinks", "influencer-content-strategy",
    "ahrefs-vs-semrush-vs-moz", "content-marketing-tools",
    "what-is-keyword-difficulty", "ahrefs-review",
]

CLUSTER_ART = {
    "A": "p1-traffic.svg", "B": "kw-table.svg", "C": "brief.svg", "D": "p3-cluster.svg",
    "E": "writing-map.svg", "F": "schema.svg", "G": "p2-serp.svg", "H": "teardowns-dr.svg",
    "I": "ai-overviews.svg", "J": "p4-calendar.svg", "K": "p5-audit.svg", "L": "refresh.svg",
    "M": "toolkit.svg",
}
ART_OVERRIDE = {"seo-report-template": "report.svg", "content-audit": "p5-audit.svg",
                "how-to-write-a-content-brief": "brief.svg"}
CAT_LABEL = {"guide": "Guide", "tool": "Tool", "note": "Note", "freebie": "Freebie"}
NOTE_ICON = {"A": "search", "B": "search", "C": "doc", "D": "target", "E": "doc", "F": "tool",
             "G": "chart", "H": "link", "I": "idea", "J": "chart", "K": "target", "L": "note", "M": "tool"}

# Inline placeholders the writers left in a couple of posts.
FIXUPS = {
    "[[ADD: your own workflow]]": "Writer by the due date, editor within two days",
    " ([[volume]])": "",
}


def category(fmt):
    f = fmt.lower()
    if "template" in f:
        return "freebie"
    if any(k in f for k in ("comparison", "pricing", "review", "roundup")):
        return "tool"
    if f.startswith("explainer"):
        return "note"
    return "guide"


def site_href(url, live):
    """Map the Markdown's site-relative links onto this site's flat pages."""
    m = re.match(r"/resources/([a-z0-9-]+)", url)
    if m:
        return f"{m.group(1)}.html" if m.group(1) in live else None
    for prefix, page in (("/services", "contact.html"), ("/about", "about.html"),
                         ("/work", "work.html"), ("/contact", "contact.html"),
                         ("/resources", "resources.html"), ("/free", "resources.html")):
        if url.startswith(prefix):
            return page
    return url


def load(slug):
    raw = (SRC / slug / "post.md").read_text()
    seo = raw.split("<!-- block: seo -->")[1].split("<!-- block: article -->")[0]
    art = raw.split("<!-- block: article -->")[1]
    brief = json.loads((SRC / "_briefs" / f"{slug}.json").read_text())
    field = lambda k: re.search(rf"\*\*{k}:\*\*\s*(.+)", seo).group(1).strip()
    art = re.sub(r"<!--.*?-->", "", art, flags=re.S)
    for k, v in FIXUPS.items():
        art = art.replace(k, v)
    h1 = re.search(r"^# (.+)$", art, re.M).group(1)
    art = art.replace(f"# {h1}", "", 1)
    h1 = h1.replace("**", "").strip()
    words = len(re.findall(r"\b\w+\b", art))
    cat = category(brief["format"])
    return {
        "slug": slug, "h1": h1, "md": art, "words": words, "mins": max(3, round(words / 230)),
        "title": field("Meta title"), "desc": field("Meta description"),
        "cluster": brief["cluster"][0], "cat": cat,
        "art": ART_OVERRIDE.get(slug, CLUSTER_ART[brief["cluster"][0]]),
    }


def render_body(post, live):
    html = markdown.markdown(post["md"], extensions=["tables", "fenced_code", "sane_lists", "toc"],
                             extension_configs={"toc": {"permalink": False}})

    def link(m):
        href, rest = m.group(1), m.group(2)
        if href.startswith("/"):
            target = site_href(href, live)
            if target is None:
                return "<a data-drop>" + rest
            return f'<a href="{target}">{rest}'
        if href.startswith("http"):
            return f'<a href="{href}" target="_blank" rel="noopener">{rest}'
        return m.group(0)

    html = re.sub(r'<a href="([^"]+)">(.*?)', link, html)
    html = re.sub(r"<a data-drop>(.*?)</a>", r"\1", html, flags=re.S)
    # CTAs written as "**CTA:** [text](/services/...)" become buttons.
    html = re.sub(r'<p><strong>CTA:</strong>\s*<a href="([^"]+)">(.*?)</a></p>',
                  r'<p class="post-cta"><a class="btn" href="\1"><span>\2</span></a></p>', html)
    html = re.sub(r"<table>", '<div class="table-wrap"><table>', html).replace("</table>", "</table></div>")

    def checklist(m):
        items = m.group(1)
        if "<li>[ ]" not in items and "<li>[x]" not in items:
            return m.group(0)
        return '<ul class="checklist">' + re.sub(r"<li>\[[ x]\]\s*", "<li>", items) + "</ul>"

    html = re.sub(r"<ul>(.*?)</ul>", checklist, html, flags=re.S)
    html = html.replace("<p>", '<p class="lede">', 1)

    # FAQ: each H3 and the paragraphs under it become a <details> block.
    faqs = []
    m = re.search(r'<h2 id="([^"]*)">Frequently asked questions</h2>(.*?)(?=<h2|\Z)', html, re.S)
    if m:
        parts = re.split(r"<h3[^>]*>(.*?)</h3>", m.group(2))
        blocks = []
        for q, a in zip(parts[1::2], parts[2::2]):
            faqs.append((re.sub(r"<[^>]+>", "", q), re.sub(r"<[^>]+>", "", a).strip()))
            blocks.append(f'<details><summary>{q}<span class="plus">+</span></summary>{a.strip()}</details>')
        html = html.replace(m.group(0), '<h2 id="faq">Frequently asked questions</h2>\n<div class="faq">\n'
                            + "\n".join(blocks) + "\n</div>\n")
    toc = [(i, re.sub(r"<[^>]+>", "", t)) for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', html)]
    toc = [(i, "FAQs" if i == "faq" else t) for i, t in toc]
    return html, toc, faqs


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="styles.css">
{schema}
</head>
<body data-page="{page}">
"""


def schema(post, faqs):
    graph = [
        {"@type": "BlogPosting", "headline": post["h1"], "description": post["desc"],
         "datePublished": PUBLISHED[0], "dateModified": PUBLISHED[0], "image": f"assets/{post['art']}",
         "author": {"@type": "Person", "name": NAME, "url": "about.html"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "index.html"},
            {"@type": "ListItem", "position": 2, "name": "Resources", "item": "resources.html"},
            {"@type": "ListItem", "position": 3, "name": post["h1"]}]},
    ]
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": unescape(q),
             "acceptedAnswer": {"@type": "Answer", "text": unescape(a)}} for q, a in faqs]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>'


def short(h1):
    return re.split(r"[:?]", h1)[0].strip()


def write_post(post, posts, live):
    body, toc, faqs = render_body(post, live)
    others = [p for p in posts if p["slug"] != post["slug"]]
    recent = sorted(others, key=lambda p: p["cluster"] != post["cluster"])[:4]
    label = CAT_LABEL[post["cat"]]
    out = [HEAD.format(title=escape(post["title"]), desc=escape(post["desc"]),
                       schema=schema(post, faqs), page="post")]
    out.append(f"""<main class="wrap wide">

  <header class="card post-hero reveal" data-no-tilt>
    <div class="post-hero-text">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>›</span><a href="resources.html">Resources</a><span>›</span><span aria-current="page">{escape(short(post["h1"]))}</span></nav>
      <h1>{escape(post["h1"])}</h1>
      <p class="dek">{escape(post["desc"])}</p>
      <div class="byline">
        <img src="assets/portrait.svg" alt="">
        <span><strong>{NAME}</strong></span>
        <span class="dot">·</span><span>{PUBLISHED[1]}</span>
        <span class="dot">·</span><span>{post["mins"]} min read</span>
      </div>
    </div>
    <div class="post-hero-art thumb"><img class="art" src="assets/{post["art"]}" alt=""><span class="label">{label}</span></div>
  </header>

  <div class="post-layout">
    <aside class="toc-wrap">
      <nav class="card toc" aria-label="On this page" data-no-tilt data-toc>
        <p class="eyebrow">On this page</p>
        <ol>
""")
    for i, t in toc:
        out.append(f'          <li><a href="#{i}">{t}</a></li>\n')
    out.append("""        </ol>
        <div class="toc-progress" aria-hidden="true"><span data-progress></span></div>
      </nav>
    </aside>

    <article class="card article reveal" data-no-tilt>
""")
    out.append(body)
    out.append(f"""
      <div class="author-card">
        <img src="assets/portrait.svg" alt="">
        <div>
          <p class="eyebrow" style="margin-bottom: 6px">Written by</p>
          <h3>{NAME}</h3>
          <p class="muted">SEO Content Manager at ImagineArt. I build topical authority and the content systems that keep it growing.</p>
          <a class="more" href="about.html">More about Zahida →</a>
        </div>
      </div>
    </article>

    <aside class="side-wrap">
      <div class="card side reveal" data-no-tilt>
        <p class="eyebrow">Share</p>
        <div class="share">
          <a class="share-btn" href="#" data-share="x" aria-label="Share on X"><span data-icon="x"></span></a>
          <a class="share-btn" href="#" data-share="linkedin" aria-label="Share on LinkedIn"><span data-icon="linkedin"></span></a>
          <a class="share-btn" href="#" data-share="email" aria-label="Share by email"><span data-icon="contact"></span></a>
          <button class="share-btn" type="button" data-share="copy" aria-label="Copy link"><span data-icon="link"></span></button>
        </div>
        <p class="form-note" data-share-note aria-live="polite"></p>
      </div>
      <div class="card side promo reveal" data-no-tilt>
        <div class="promo-tiles"><span class="ico" data-icon="search"></span><span class="ico" data-icon="chart"></span><span class="ico" data-icon="doc"></span></div>
        <h3>Want a hand with this?</h3>
        <p class="muted">Tell me what you’re working on and I’ll reply with a short, prioritized plan.</p>
        <a class="btn" href="contact.html"><span>Get in touch</span></a>
      </div>
    </aside>
  </div>

  <section class="card recent reveal" data-no-tilt>
    <div class="recent-head"><h2>More from Search Notes</h2><a class="btn ghost" href="resources.html"><span data-icon="back"></span><span>All resources</span></a></div>
    <div class="recent-grid">
""")
    for p in recent:
        out.append(f'      <a class="img-story top" href="{p["slug"]}.html"><div class="thumb"><img class="art" src="assets/{p["art"]}" alt=""></div>'
                   f'<div class="meta"><span class="cat">{CAT_LABEL[p["cat"]]}</span><span>{p["mins"]} min read</span></div><h3>{escape(p["h1"])}</h3></a>\n')
    out.append(f"""    </div>
  </section>

  <p class="footer">© <span data-year></span> {NAME}</p>
</main>

<script src="app.js"></script>
</body>
</html>
""")
    (ROOT / f"{post['slug']}.html").write_text("".join(out))


# ---------- Resources page ----------

def meta(p, date=True):
    extra = f"<span>{PUBLISHED[1]}</span>" if date else ""
    return f'<div class="meta"><span class="cat">{CAT_LABEL[p["cat"]]}</span>{extra}</div>'


def first_sentence(p):
    return escape(re.split(r"(?<=[.?!])\s", p["desc"])[0])


def write_resources(P):
    e = lambda s: escape(P[s]["h1"])
    a = lambda s: f'href="{s}.html" data-cat="{P[s]["cat"]}"'
    lead = P["content-strategy"]
    lead_points = ["What a content strategy is, and how it differs from a plan",
                   "A six-decision framework, from business goal to measures",
                   "A worked example and the full template inline"]
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Search Notes — SEO &amp; content resources by {NAME}</title>
<meta name="description" content="Search Notes: guides, tool comparisons, notes and free templates on SEO and content strategy from {NAME}.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="styles.css">
</head>
<body data-page="resources">

<main class="wrap wide mag">

  <!-- Masthead -->
  <header class="card masthead reveal" data-no-tilt>
    <div class="mast-top">
      <span class="mast-date"><span class="ico sm" data-icon="clock"></span><span data-today>Wednesday, 16 December 2026</span></span>
      <a class="btn" href="#newsletter"><span>Subscribe</span></a>
    </div>
    <div class="mast-title">
      <p class="eyebrow">Resources</p>
      <h1>Search <em>Notes</em></h1>
      <p class="muted">Guides, tool comparisons and free templates on SEO and content strategy.</p>
    </div>
    <div class="mast-cats chips" data-filters role="group" aria-label="Filter posts">
      <button class="chip" data-filter="all" aria-pressed="true">All</button>
      <button class="chip" data-filter="guide" aria-pressed="false"><span class="ico sm" data-icon="doc"></span>Guides</button>
      <button class="chip" data-filter="tool" aria-pressed="false"><span class="ico sm" data-icon="tool"></span>Tools</button>
      <button class="chip" data-filter="note" aria-pressed="false"><span class="ico sm" data-icon="note"></span>Notes</button>
      <button class="chip" data-filter="freebie" aria-pressed="false"><span class="ico sm" data-icon="gift"></span>Freebies</button>
    </div>
  </header>

  <!-- Lead row: main story + side story -->
  <section class="mag-lead" data-section>
    <a class="card story lead reveal" {a("content-strategy")}>
      <div class="thumb"><img class="art" src="assets/{lead["art"]}" alt="Topic cluster map for a content strategy"><span class="label">Editor’s pick</span></div>
      <div class="story-body">
        {meta(lead)[:-6]}<span>· {lead["mins"]} min read</span></div>
        <h2>{e("content-strategy")}</h2>
        <ul class="ticks">
{"".join(f"          <li>{t}</li>{chr(10)}" for t in lead_points)}        </ul>
        <span class="read">Read the guide <span class="ico sm" data-icon="open"></span></span>
      </div>
    </a>

    <a class="card story side reveal" {a("what-is-ai-seo")}>
      <div class="thumb"><img class="art" src="assets/ai-overviews.svg" alt="A search result page with an AI overview citing a site"></div>
      {meta(P["what-is-ai-seo"])}
      <h3>{e("what-is-ai-seo")}</h3>
      <p class="muted">{first_sentence(P["what-is-ai-seo"])}</p>
    </a>
  </section>

  <!-- Three columns -->
  <section class="mag-cols">
    <div class="card col reveal" data-no-tilt data-section>
      <h2 class="col-head">Latest</h2>
      <a class="text-story big" {a("how-to-do-seo-yourself")}>
        {meta(P["how-to-do-seo-yourself"])}
        <h3>{e("how-to-do-seo-yourself")}</h3>
        <p class="muted">{first_sentence(P["how-to-do-seo-yourself"])}</p>
      </a>
      <div class="mini-grid">
"""
    def mini(s):
        return f'        <a class="text-story" {a(s)}>{meta(P[s], False)}<h4>{e(s)}</h4><span class="when">{P[s]["mins"]} min read</span></a>\n'
    for s in ["how-to-turn-off-ai-mode", "what-is-a-title-tag", "technical-seo-vs-on-page-seo", "what-are-backlinks"]:
        html += mini(s)
    html += f"""      </div>
      <a class="promo-art" {a("seo-report-template")}>
        <img class="art" src="assets/report.svg" alt="SEO report template">
        <span class="label">Free template</span>
      </a>
      <div class="mini-grid">
"""
    for s in ["keyword-research-checklist", "seo-content-strategy"]:
        html += mini(s)
    top = P["ahrefs-vs-semrush"]
    html += f"""      </div>
    </div>

    <div class="card col reveal" data-no-tilt data-section>
      <h2 class="col-head">Guides &amp; tools</h2>
      <a class="img-story top" {a("ahrefs-vs-semrush")}>
        <div class="thumb"><img class="art" src="assets/{top["art"]}" alt="SEO toolkit"></div>
        {meta(top)}
        <h3>{e("ahrefs-vs-semrush")}</h3>
      </a>
"""
    for s in ["ahrefs-pricing", "ahrefs-alternatives", "ahrefs-vs-semrush-vs-moz",
              "google-search-console-vs-google-analytics", "what-is-keyword-difficulty"]:
        html += (f'      <a class="img-story" {a(s)}><div class="thumb"><img class="art" src="assets/{P[s]["art"]}" alt=""></div>'
                 f'<div>{meta(P[s], False)}<h4>{e(s)}</h4><span class="when">{P[s]["mins"]} min read</span></div></a>\n')
    ca = P["content-audit"]
    html += f"""    </div>

    <div class="col-stack">
      <a class="card story reveal" {a("content-audit")}>
        <div class="thumb"><img class="art" src="assets/{ca["art"]}" alt="Content audit sheet"></div>
        {meta(ca)}
        <h3>{e("content-audit")}</h3>
      </a>
      <div class="card col reveal" data-no-tilt data-section>
        <h2 class="col-head">Quick reads</h2>
"""
    for s in ["what-is-a-content-calendar", "influencer-content-strategy", "how-to-build-backlinks", "content-marketing-tools"]:
        p = P[s]
        html += (f'        <a class="note-row" {a(s)}><span class="ico sm" data-icon="{NOTE_ICON[p["cluster"]]}"></span>'
                 f'<div><span class="who">{CAT_LABEL[p["cat"]]} · {p["mins"]} min</span><h4>{e(s)}</h4></div></a>\n')
    br = P["how-to-write-a-content-brief"]
    html += f"""      </div>
      <a class="card promo reveal" {a("how-to-write-a-content-brief")}>
        <span class="ico lg" data-icon="gift"></span>
        <p class="eyebrow">Includes a template</p>
        <h3>{e("how-to-write-a-content-brief")}</h3>
        <span class="btn"><span>Read and copy the brief</span></span>
      </a>
    </div>
  </section>

  <!-- Featured story -->
  <section class="card issue reveal" data-no-tilt data-section>
    <div class="issue-cover" aria-hidden="true">
      <span class="i1">This</span><span class="i2">month’s</span><span class="i3">story</span><span class="i4">Dec/26</span>
    </div>
    <a class="issue-main" {a("seo-for-small-business")}>
      <div class="thumb"><img class="art" src="assets/p1-traffic.svg" alt="Organic traffic chart climbing"></div>
      {meta(P["seo-for-small-business"])[:-6]}<span>· {P["seo-for-small-business"]["mins"]} min read</span></div>
      <h2>{e("seo-for-small-business")}</h2>
      <p class="muted">{first_sentence(P["seo-for-small-business"])}</p>
    </a>
    <div class="issue-list">
"""
    for s in ["how-to-write-a-blog-post", "how-to-become-an-seo-specialist", "ahrefs-review"]:
        html += (f'      <a class="img-story" {a(s)}><div class="thumb"><img class="art" src="assets/{P[s]["art"]}" alt=""></div>'
                 f'<div>{meta(P[s], False)}<h4>{e(s)}</h4></div></a>\n')
    html += f"""    </div>
  </section>

  <p class="card empty" data-empty hidden>Nothing here yet. Check back soon.</p>

  <!-- Newsletter -->
  <section class="card news reveal" id="newsletter" data-no-tilt>
    <div class="news-copy">
      <span class="ico lg" data-icon="contact"></span>
      <div><h2>The Search Notes newsletter</h2><p class="muted">One practical SEO tip every other Tuesday. No spam, unsubscribe anytime.</p></div>
    </div>
    <div>
      <form class="newsletter" data-newsletter>
        <label style="flex: 1 1 220px"><span class="sr">Email address</span><input type="email" name="email" placeholder="you@email.com" autocomplete="email" required></label>
        <button class="btn" type="submit">Subscribe</button>
      </form>
      <p class="form-note" aria-live="polite" style="margin-top: 10px"></p>
    </div>
  </section>

  <p class="footer">© <span data-year></span> {NAME}</p>
</main>

<script src="app.js"></script>
</body>
</html>
"""
    (ROOT / "resources.html").write_text(html)


def main():
    posts = [load(s) for s in POSTS]
    live = set(POSTS)
    for p in posts:
        write_post(p, posts, live)
    write_resources({p["slug"]: p for p in posts})
    print(f"{len(posts)} posts + resources.html written")


if __name__ == "__main__":
    main()

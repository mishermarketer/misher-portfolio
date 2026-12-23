"""Shared pieces for the long-form case study pages.

Each case study module calls page(...) with its own content and chart(...)
for its cover art. Run scripts/build_cases.py to regenerate every page.
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "Misher Webmaster"

# What each case study links out to: the services used and the guides or news
# that go deeper. Pages are flat names; finalize.py turns them into folder URLs.
CASE_LINKS = {
    "case-imagineart": (
        [("/seo-services/content/", "content strategy services"),
         ("/seo-services/strategy-research/seo-audit/", "SEO audits"),
         ("/seo-services/advisory/fractional-seo/", "fractional SEO leadership"),
         ("/seo-services/", "all SEO services")],
        [("content-audit.html", "How to do a content audit"),
         ("what-is-an-seo-report.html", "What an SEO report should show")]),
    "case-imagineart-recovery": (
        [("/seo-services/backlinking/backlink-audit/", "Google penalty recovery"),
         ("/seo-services/strategy-research/seo-audit/", "SEO audits"),
         ("/seo-services/", "ongoing SEO services")],
        [("google-algorithmic-deindexing.html", "Google deindexed a 20-year-old retailer, with no manual action"),
         ("google-december-2026-core-update.html", "The December 2026 core update")]),
    "case-imagineart-programmatic": (
        [("/seo-services/content/programmatic-seo/", "programmatic SEO services"),
         ("/seo-services/strategy-research/", "keyword research and topical maps"),
         ("/seo-services/", "all SEO services")],
        [("what-is-keyword-difficulty.html", "What keyword difficulty means"),
         ("check-internal-links.html", "How to check internal links")]),
    "case-vios": (
        [("/seo-services/strategy-research/seo-audit/", "SEO audits"),
         ("/seo-services/content/", "content strategy services"),
         ("/seo-services/", "full SEO services")],
        [("content-audit.html", "How to do a content audit"),
         ("content-pillars.html", "What content pillars are"),
         ("what-is-a-content-calendar.html", "How to build a content calendar")]),
    "case-chatly": (
        [("/seo-services/strategy-research/", "SEO strategy and keyword research"),
         ("/seo-services/content/programmatic-seo/", "programmatic SEO"),
         ("/seo-services/aeo-geo/", "AI search optimization (AEO and GEO)"),
         ("/seo-services/aeo-geo/ai-visibility-audit/", "AI visibility audits")],
        [("keyword-research-checklist.html", "The keyword research checklist"),
         ("content-pillars.html", "What content pillars are")]),
    "case-seo-teardowns": (
        [("/seo-services/backlinking/", "white-hat link building"),
         ("/seo-services/digital-pr/", "digital PR"),
         ("/seo-services/strategy-research/", "SEO strategy"),
         ("/seo-services/", "SEO services in Pakistan")],
        [("what-are-backlinks.html", "What backlinks are and how to get them"),
         ("best-seo-tools-for-small-businesses.html", "Best SEO tools for small businesses")]),
    "case-writing": (
        [("/seo-services/content/seo-copywriting/", "SEO copywriting")],
        [("how-to-write-a-blog-post.html", "How to write a blog post that ranks"),
         ("blog-post-examples.html", "17 blog post examples")]),
}


def case_links(slug):
    """The "services and further reading" block that closes a case study."""
    if slug not in CASE_LINKS:
        return ""
    services, guides = CASE_LINKS[slug]
    s = ", ".join(f'<a href="{h}">{escape(t)}</a>' for h, t in services)
    g = "".join(f'<li><a href="{h}">{escape(t)}</a></li>' for h, t in guides)
    return (f'      <section class="case-links">\n        <h2>Services and further reading</h2>\n'
            f'        <p>The work in this project: {s}.</p>\n        <ul>{g}</ul>\n      </section>\n\n')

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
</head>
<body data-page="project">
"""


def page(slug, *, title, desc, eyebrow, h1, intro, facts, tags, cover, cover_alt,
         stats, bullets, toc, body, cta_title, cta_text, cta_btn="Let’s talk",
         glance, tools, promo_title, promo_text, promo_btn, promo_icons=("search", "chart", "target"),
         prev=None, next=None):
    """Write <slug>.html. `body` is the article HTML; toc is [(id, label)]."""
    out = [HEAD.format(title=escape(title), desc=escape(desc))]
    out.append('<main class="wrap wide">\n')
    out.append('  <a class="btn ghost hover-lift reveal" href="work.html" style="align-self: flex-start"><span class="ico sm" data-icon="back"></span>All work</a>\n\n')
    out.append('  <header class="card cs-hero reveal" data-no-tilt>\n    <div class="cs-head">\n')
    out.append(f'      <p class="eyebrow" style="margin: 0">{eyebrow}</p>\n      <h1>{h1}</h1>\n')
    out.append(f'      <p class="cs-intro">{intro}</p>\n      <div class="facts">\n')
    for k, v in facts:
        out.append(f'        <div class="fact"><span>{k}</span><strong>{v}</strong></div>\n')
    out.append('      </div>\n      <div class="tags-row">' + "".join(f'<span class="tag-pill">{t}</span>' for t in tags) + '</div>\n')
    out.append(f'    </div>\n    <div class="thumb cs-cover"><img class="art" src="{cover}" alt="{escape(cover_alt)}"></div>\n  </header>\n\n')

    out.append('  <section class="card reveal cs-outcomes" data-no-tilt>\n    <p class="eyebrow">Key outcomes</p>\n    <div class="grid-2">\n      <div class="stats stats-2">\n')
    for b, s in stats:
        out.append(f'        <div class="stat"><b>{b}</b><span>{s}</span></div>\n')
    out.append('      </div>\n      <ul class="checklist">\n')
    for li in bullets:
        out.append(f'        <li>{li}</li>\n')
    out.append('      </ul>\n    </div>\n  </section>\n\n  <div class="post-layout">\n')

    out.append('    <aside class="toc-wrap">\n      <nav class="card toc" aria-label="On this page" data-no-tilt data-toc>\n        <p class="eyebrow">On this page</p>\n        <ol>\n')
    for i, label in toc:
        out.append(f'          <li><a href="#{i}">{label}</a></li>\n')
    out.append('          <li><a href="#you">Could this be you?</a></li>\n')
    out.append('        </ol>\n        <div class="toc-progress" aria-hidden="true"><span data-progress></span></div>\n      </nav>\n    </aside>\n\n')

    out.append('    <article class="card article reveal" data-no-tilt>\n')
    out.append(body.strip("\n") + "\n\n")
    out.append(case_links(slug))
    out.append(f'''      <section class="end-cta" id="you">
        <span class="ico lg" data-icon="target"></span>
        <div>
          <h2>{cta_title}</h2>
          <p class="muted">{cta_text}</p>
        </div>
        <a class="btn" href="contact.html"><span>{cta_btn}</span></a>
      </section>
    </article>

    <aside class="side-wrap">
      <div class="card side reveal" data-no-tilt>
        <p class="eyebrow">At a glance</p>
        <dl class="glance">
''')
    for k, v in glance:
        out.append(f'          <div><dt>{k}</dt><dd>{v}</dd></div>\n')
    out.append('        </dl>\n        <div class="tags-row">' + "".join(f'<span class="tag-pill">{t}</span>' for t in tools) + '</div>\n      </div>\n')
    out.append(f'''      <div class="card side promo reveal" data-no-tilt>
        <div class="promo-tiles">{"".join(f'<span class="ico" data-icon="{i}"></span>' for i in promo_icons)}</div>
        <h3>{promo_title}</h3>
        <p class="muted">{promo_text}</p>
        <a class="btn" href="contact.html"><span>{promo_btn}</span></a>
      </div>
    </aside>
  </div>

''')
    p = prev or ("work.html", "All work")
    n = next or ("contact.html", "Start a project")
    out.append(f'''  <nav class="pager reveal" aria-label="More projects">
    <a class="card" href="{p[0]}"><div class="dir">← Previous</div><div class="t">{p[1]}</div></a>
    <a class="card" href="{n[0]}"><div class="dir">Next →</div><div class="t">{n[1]}</div></a>
  </nav>

  <footer class="footer">
    <p>© <span data-year></span> {NAME}</p>
    <nav class="socials" aria-label="Misher Webmaster on social media">
      <a class="ico sm hover-self" href="https://www.linkedin.com/in/misher/" rel="me noopener" target="_blank" aria-label="LinkedIn" data-icon="linkedin"></a>
      <a class="ico sm hover-self" href="https://x.com/ZahidaMisher" rel="me noopener" target="_blank" aria-label="X" data-icon="xlogo"></a>
      <a class="ico sm hover-self" href="https://www.instagram.com/misherwebmaster/" rel="me noopener" target="_blank" aria-label="Instagram" data-icon="instagram"></a>
    </nav>
  </footer>
</main>

<script src="app.js?v=9"></script>
</body>
</html>
''')
    (ROOT / f"{slug}.html").write_text("".join(out))
    print("wrote", slug + ".html")


# ---------- On-brand SVG art ----------

FRAME = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" font-family="Helvetica, Arial, sans-serif">
  <rect width="800" height="500" fill="#E9DDE7"/>
  <rect x="40" y="36" width="720" height="428" rx="22" fill="#1B181D"/>
  <circle cx="74" cy="68" r="6" fill="#FF8552"/><circle cx="94" cy="68" r="6" fill="#D3AED3"/><circle cx="114" cy="68" r="6" fill="#F2C766"/>
"""


def _fmt(v):
    if v >= 1_000_000:
        return f"{v/1_000_000:.2f}".rstrip("0").rstrip(".") + "M"
    if v >= 10_000:
        return f"{round(v/1000)}K"
    if v >= 1000:
        return f"{v/1000:.1f}".rstrip("0").rstrip(".") + "K"
    return str(v)


def header(caption, big, unit, badge=None, side=None):
    s = [f'  <text x="72" y="114" fill="#B8ADB6" font-size="15">{caption}</text>\n',
         f'  <text x="72" y="158" fill="#F4EEF2" font-size="40" font-weight="700">{big}</text>\n']
    bw = len(big) * 23 + 84
    s.append(f'  <text x="{bw}" y="158" fill="#B8ADB6" font-size="16">{unit}</text>\n')
    if badge:
        bx = bw + len(unit) * 8 + 16
        w = len(badge) * 11 + 30
        s.append(f'  <rect x="{bx}" y="132" width="{w}" height="34" rx="17" fill="#FF8552"/>\n')
        s.append(f'  <text x="{bx + w/2}" y="155" fill="#2A0A1C" font-size="17" font-weight="700" text-anchor="middle">{badge}</text>\n')
    if side:
        s.append('  <g font-size="12" fill="#B8ADB6">\n    <rect x="512" y="96" width="218" height="78" rx="14" fill="#252128"/>\n')
        for i, (label, val) in enumerate(side[:2]):
            x = 530 + i * 110
            s.append(f'    <text x="{x}" y="124">{label}</text><text x="{x}" y="156" fill="#F4EEF2" font-size="24" font-weight="700">{val}</text>\n')
        s.append('  </g>\n')
    return "".join(s)


def line_chart(fname, *, caption, big, unit, badge=None, side=None, points, ymax, labels=None, note=None):
    """points: [(month_label, value)]; labels: indices whose value is printed."""
    x0, x1, ytop, ybot = 90, 730, 226, 418
    n = len(points)
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    ys = [ybot - p[1] / ymax * (ybot - ytop) for p in points]
    s = [FRAME, header(caption, big, unit, badge, side)]
    s.append('  <g stroke="#302B33" stroke-width="1"><path d="M90 226H730M90 290H730M90 354H730M90 418H730"/></g>\n')
    s.append('  <g font-size="11" fill="#7E7480" text-anchor="end">')
    for i, y in enumerate((226, 290, 354, 418)):
        s.append(f'<text x="80" y="{y+4}">{_fmt(round(ymax * (3 - i) / 3)) if i < 3 else 0}</text>')
    s.append('</g>\n')
    path = " L".join(f"{x:.0f} {y:.0f}" for x, y in zip(xs, ys))
    s.append(f'  <path d="M{path} L{x1} {ybot} L{x0} {ybot} Z" fill="#860E4E" opacity=".55"/>\n')
    s.append(f'  <path d="M{path}" fill="none" stroke="#FF8552" stroke-width="4" stroke-linejoin="round"/>\n')
    labels = labels if labels is not None else [0, n - 1]
    s.append('  <g fill="#FFB48E" stroke="#1B181D" stroke-width="3">')
    for i in labels:
        s.append(f'<circle cx="{xs[i]:.0f}" cy="{ys[i]:.0f}" r="7"/>')
    s.append('</g>\n  <g font-size="13" font-weight="700" fill="#F4EEF2" text-anchor="middle">')
    for i in labels:
        x = min(max(xs[i], 112), 708)
        txt = points[i][2] if len(points[i]) > 2 else _fmt(points[i][1])
        s.append(f'<text x="{x:.0f}" y="{ys[i]-16:.0f}">{txt}</text>')
    s.append('</g>\n  <g font-size="12" fill="#B8ADB6" text-anchor="middle">')
    step = 1 if n <= 13 else 2
    for i in range(0, n, step):
        s.append(f'<text x="{xs[i]:.0f}" y="444">{points[i][0]}</text>')
    s.append('</g>\n')
    if note:
        s.append(f'  <text x="730" y="114" fill="#7E7480" font-size="12" text-anchor="end">{note}</text>\n')
    s.append('</svg>\n')
    (ROOT / "assets" / fname).write_text("".join(s))


def bar_chart(fname, *, caption, big, unit, badge=None, side=None, bars, colors=None):
    """bars: [(label, value, value_text)] drawn as vertical bars."""
    x0, x1, ytop, ybot = 90, 730, 214, 410
    n = len(bars)
    gap = 22
    w = (x1 - x0 - gap * (n - 1)) / n
    vmax = max(b[1] for b in bars)
    colors = colors or ["#FF8552", "#FFB48E", "#D3AED3", "#860E4E", "#F2C766", "#FF8552"]
    s = [FRAME, header(caption, big, unit, badge, side)]
    s.append('  <path d="M90 410H730" stroke="#302B33"/>\n')
    for i, (label, v, txt) in enumerate(bars):
        x = x0 + i * (w + gap)
        h = max(v / vmax * (ybot - ytop), 4)
        s.append(f'  <rect x="{x:.0f}" y="{ybot-h:.0f}" width="{w:.0f}" height="{h:.0f}" rx="10" fill="{colors[i % len(colors)]}"/>\n')
        s.append(f'  <text x="{x+w/2:.0f}" y="{ybot-h-10:.0f}" fill="#F4EEF2" font-size="15" font-weight="700" text-anchor="middle">{txt}</text>\n')
        s.append(f'  <text x="{x+w/2:.0f}" y="436" fill="#B8ADB6" font-size="12" text-anchor="middle">{label}</text>\n')
    s.append('</svg>\n')
    (ROOT / "assets" / fname).write_text("".join(s))


def tree(fname, *, caption, title, root, branches):
    """A hub with up to 6 labelled branches, each with a count chip."""
    s = [FRAME]
    s.append(f'  <text x="72" y="114" fill="#B8ADB6" font-size="15">{caption}</text>\n')
    s.append(f'  <text x="72" y="152" fill="#F4EEF2" font-size="30" font-weight="700">{title}</text>\n')
    cx, cy = 400, 300
    n = len(branches)
    cols = 3
    s.append(f'  <rect x="{cx-90}" y="{cy-26}" width="180" height="52" rx="26" fill="#FF8552"/>\n')
    s.append(f'  <text x="{cx}" y="{cy+6}" fill="#2A0A1C" font-size="16" font-weight="700" text-anchor="middle">{root}</text>\n')
    pos = []
    for i in range(n):
        row = 0 if i < (n + 1) // 2 else 1
        k = i if row == 0 else i - (n + 1) // 2
        m = (n + 1) // 2 if row == 0 else n - (n + 1) // 2
        x = 90 + (640 / m) * (k + 0.5)
        y = 206 if row == 0 else 394
        pos.append((x, y))
    for (x, y) in pos:
        s.append(f'  <path d="M{cx} {cy} L{x:.0f} {y:.0f}" stroke="#860E4E" stroke-width="3"/>\n')
    s.append(f'  <rect x="{cx-90}" y="{cy-26}" width="180" height="52" rx="26" fill="#FF8552"/>\n')
    s.append(f'  <text x="{cx}" y="{cy+6}" fill="#2A0A1C" font-size="16" font-weight="700" text-anchor="middle">{root}</text>\n')
    fills = ["#302B33", "#302B33"]
    for i, ((x, y), (label, chip)) in enumerate(zip(pos, branches)):
        s.append(f'  <rect x="{x-92:.0f}" y="{y-24:.0f}" width="184" height="48" rx="14" fill="#252128" stroke="#D3AED3" stroke-opacity=".35"/>\n')
        s.append(f'  <text x="{x-80:.0f}" y="{y+5:.0f}" fill="#F4EEF2" font-size="12" font-weight="700">{escape(label)}</text>\n')
        s.append(f'  <rect x="{x+38:.0f}" y="{y-13:.0f}" width="46" height="26" rx="13" fill="#F2C766"/>\n')
        s.append(f'  <text x="{x+61:.0f}" y="{y+5:.0f}" fill="#2A0A1C" font-size="12" font-weight="700" text-anchor="middle">{chip}</text>\n')
    s.append('</svg>\n')
    (ROOT / "assets" / fname).write_text("".join(s))


def fig(src, alt, caption, shot=False):
    if shot:
        img = f'<img src="{src}" alt="{escape(alt)}" style="border-radius: 16px; width: 100%">'
    else:
        img = f'<div class="thumb"><img class="art" src="{src}" alt="{escape(alt)}"></div>'
    return f'      <figure>\n        {img}\n        <figcaption>{caption}</figcaption>\n      </figure>\n'

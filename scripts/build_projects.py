import html, os

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "Ava Moreno"

projects = [
  dict(slug="project-1", title="Bloom & Co.", tagline="From page four to page one for a skincare brand",
       cover="assets/p1-traffic.svg", cover_alt="Organic sessions dashboard showing a 212% rise over nine months",
       client="Bloom & Co. (DTC skincare)", role="SEO lead", year="2026", length="9 months",
       services=["Technical SEO", "Keyword research", "Content strategy", "On-page"],
       overview="Bloom & Co. had beautiful products and a beautiful site that search engines could barely read. Most product pages sat on page four for the terms their customers actually typed. I rebuilt their search foundations and a content plan around real skincare questions.",
       challenge="Thin product copy, 300+ duplicate collection pages and no blog strategy. Paid social was carrying the business, and acquisition costs were climbing every quarter.",
       steps=[("search","Audit and fix the foundations","Crawled the site, merged duplicate collections, fixed canonical tags and cut page weight by 40%."),
              ("target","Map keywords to intent","Built a keyword map of 420 terms and assigned each one to a single page, ending keyword cannibalisation."),
              ("doc","Rewrite product and category copy","Wrote briefs for 60 key pages with ingredient-led copy, FAQs and structured data."),
              ("chart","Publish the skincare guides","Launched a 24-article guide hub answering routine and ingredient questions.")],
       stats=[("+212%","organic sessions"),("48","keywords in the top 3"),("+64%","organic revenue")],
       bars=[("Avg. position", 38, 92, "31 → 6.4"),("Organic CTR", 30, 80, "1.8% → 4.9%")],
       gallery=[("assets/kw-table.svg","Keyword map with volume, difficulty and current rank"),("assets/brief.svg","Content brief template used for every new page")],
       tools=["Ahrefs","Google Search Console","Screaming Frog","GA4","Shopify"]),
  dict(slug="project-2", title="Ledgerly", tagline="Winning featured snippets with a fintech glossary",
       cover="assets/p2-serp.svg", cover_alt="Search result page with a Ledgerly featured snippet",
       client="Ledgerly (fintech SaaS)", role="Content strategist", year="2025", length="6 months",
       services=["Content strategy", "SEO writing", "Snippet optimisation"],
       overview="Ledgerly wanted small-business owners to find them before they needed accounting software. We built a plain-English finance glossary designed to win answer boxes and earn trust early.",
       challenge="A crowded topic where big publishers own page one, and a product team that wrote for accountants, not founders.",
       steps=[("search","Find the questions","Mined People Also Ask, support tickets and sales calls for 180 real questions."),
              ("doc","Write to win the snippet","Every entry opens with a 40–50 word definition, then a worked example and a table."),
              ("link","Link glossary to product","Each term links to the feature that solves it, turning definitions into sign-ups."),
              ("chart","Test and refresh","Re-wrote openers monthly based on which snippets we won or lost.")],
       stats=[("37","featured snippets won"),("5.8%","glossary CTR, up from 2.1%"),("+18k","monthly visits")],
       bars=[("Snippets owned", 6, 74, "4 → 37"),("Trial sign-ups", 22, 70, "+2.4×")],
       gallery=[("assets/brief.svg","Glossary entry brief"),("assets/kw-table.svg","Question bank sorted by volume")],
       tools=["Semrush","AlsoAsked","Google Search Console","Webflow"]),
  dict(slug="project-3", title="Trailhead Outdoors", tagline="Topic clusters for an outdoor gear blog",
       cover="assets/p3-cluster.svg", cover_alt="Topic cluster map with a hiking gear pillar page and eight supporting topics",
       client="Trailhead Outdoors (retail)", role="Content & SEO strategist", year="2025", length="12 months",
       services=["Topic clusters", "Editorial planning", "Internal linking"],
       overview="Trailhead had 400 blog posts and no structure. I reorganised everything into nine topic clusters, each anchored by a pillar guide, so search engines and readers could follow the trail.",
       challenge="Posts competed with each other, internal links were random and half the archive drove no traffic at all.",
       steps=[("search","Prune and merge","Removed or merged 140 weak posts into stronger guides, redirecting every URL."),
              ("brand","Build the pillars","Wrote nine long-form pillar guides, from hiking gear to trail food."),
              ("link","Wire the links","Set linking rules: every cluster post links up to its pillar and across to two siblings."),
              ("chart","Fill the gaps","Commissioned 120 new articles to cover missing questions in each cluster.")],
       stats=[("+140%","non-brand clicks"),("9","topic clusters"),("120","new articles")],
       bars=[("Posts with traffic", 48, 88, "48% → 88%"),("Pages per visit", 30, 62, "1.4 → 2.9")],
       gallery=[("assets/kw-table.svg","Cluster keyword map"),("assets/brief.svg","Pillar page brief")],
       tools=["Ahrefs","Sitebulb","Notion","WordPress"]),
  dict(slug="project-4", title="Pantry", tagline="An editorial system for a recipe app",
       cover="assets/p4-calendar.svg", cover_alt="Editorial board with recipe articles moving from ideas to published",
       client="Pantry (recipe app)", role="Managing editor", year="2024", length="Ongoing",
       services=["Editorial operations", "Content calendar", "Writer onboarding"],
       overview="Pantry's small team was publishing four recipes a month and missing every seasonal moment. I built an editorial calendar, brief templates and a review flow so freelancers could ship faster without losing quality.",
       challenge="No calendar, no style guide and every article reviewed by the founder at 11pm.",
       steps=[("clock","Plan by season","A rolling 12-week calendar tied to seasonal search demand."),
              ("doc","Template everything","Briefs, recipe schema and a style guide writers could follow on day one."),
              ("about","Grow the writer bench","Onboarded eight freelancers with paid test pieces and clear feedback."),
              ("chart","Measure what matters","A monthly report on rankings, saves and app installs per article.")],
       stats=[("16","articles a month, up from 4"),("−40%","time to publish"),("+3.1×","app installs from search")],
       bars=[("Articles / month", 20, 80, "4 → 16"),("On-time delivery", 45, 94, "45% → 94%")],
       gallery=[("assets/brief.svg","Recipe article brief"),("assets/p1-traffic.svg","Search traffic to recipe pages")],
       tools=["Notion","Google Docs","Clearscope","Google Search Console"]),
  dict(slug="project-5", title="Halcyon Health", tagline="A site migration with zero traffic lost",
       cover="assets/p5-audit.svg", cover_alt="Site health dashboard showing passed Core Web Vitals after migration",
       client="Halcyon Health (clinic group)", role="Technical SEO consultant", year="2024", length="4 months",
       services=["Technical audit", "Site migration", "Core Web Vitals"],
       overview="Halcyon was moving 1,240 pages to a new platform. Migrations are where traffic goes to die, so I planned every redirect, checked every template and stayed on call through launch.",
       challenge="Three legacy domains, inconsistent URLs and a launch date that couldn't move.",
       steps=[("search","Crawl and benchmark","Full crawl of all three domains and a baseline of rankings and traffic."),
              ("link","Map every redirect","860 one-to-one redirects, tested on staging before launch."),
              ("code","Fix the templates","Worked with developers on speed, schema and accessible markup."),
              ("chart","Monitor launch","Daily crawl and Search Console checks for six weeks after go-live.")],
       stats=[("0%","traffic lost in migration"),("92%","URLs passing Core Web Vitals"),("1.2k","errors fixed")],
       bars=[("LCP", 30, 82, "4.1s → 1.8s"),("Indexed pages", 60, 96, "61% → 96%")],
       gallery=[("assets/p1-traffic.svg","Traffic held steady through launch"),("assets/kw-table.svg","Priority page tracking")],
       tools=["Screaming Frog","Google Search Console","PageSpeed Insights","Looker Studio"]),
]

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — {name}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="styles.css">
</head>
<body data-page="project">
"""

e = html.escape

for i, p in enumerate(projects):
    nxt = projects[(i + 1) % len(projects)]
    prv = projects[i - 1]
    steps = "\n".join(
        f'      <div class="step hover-lift"><span class="ico sm" data-icon="{ic}"></span><div><h3>{e(h)}</h3><p>{e(t)}</p></div></div>'
        for ic, h, t in p["steps"])
    stats = "\n".join(f'      <div class="stat"><b>{e(v)}</b><span>{e(l)}</span></div>' for v, l in p["stats"])
    def split(lab):
        if "→" in lab:
            x, y = [t.strip() for t in lab.split("→")]
            return x, y
        return "", lab
    bars = "\n".join(
        f'      <div class="bar-group"><h3>{e(l)}</h3>\n'
        f'        <div class="bar-row before"><span>Before</span><div class="track"><div class="fill" style="width: {a}%"></div></div><b>{e(split(lab)[0])}</b></div>\n'
        f'        <div class="bar-row"><span>After</span><div class="track"><div class="fill" style="width: {b}%"></div></div><b>{e(split(lab)[1])}</b></div>\n'
        f'      </div>'
        for l, a, b, lab in p["bars"])
    gallery = "\n".join(
        f'      <figure><div class="thumb"><img class="art" src="{src}" alt="{e(cap)}"></div><figcaption>{e(cap)}</figcaption></figure>'
        for src, cap in p["gallery"])
    services = "".join(f'<span class="tag-pill">{e(s)}</span>' for s in p["services"])
    tools = "".join(f'<span class="tag-pill">{e(s)}</span>' for s in p["tools"])
    body = f"""
<main class="wrap wide">
  <a class="btn ghost hover-lift reveal" href="work.html" style="align-self: flex-start"><span class="ico sm" data-icon="back"></span>All work</a>

  <header class="card cs-hero reveal" data-no-tilt>
    <div class="cs-head">
      <p class="eyebrow" style="margin: 0">Case study · {e(p["year"])}</p>
      <h1>{e(p["title"])}</h1>
      <p class="lede">{e(p["tagline"])}</p>
      <div class="facts">
        <div class="fact"><span>Client</span><strong>{e(p["client"])}</strong></div>
        <div class="fact"><span>Role</span><strong>{e(p["role"])}</strong></div>
        <div class="fact"><span>Timeline</span><strong>{e(p["length"])}</strong></div>
      </div>
      <div class="tags-row">{services}</div>
    </div>
    <div class="thumb cs-cover"><img class="art" src="{p["cover"]}" alt="{e(p["cover_alt"])}"></div>
  </header>

  <section class="card reveal">
    <p class="eyebrow">Results</p>
    <div class="stats">
{stats}
    </div>
  </section>

  <div class="grid-2 wide-left">
    <section class="card reveal">
      <p class="eyebrow">Overview</p>
      <p style="font-family: var(--serif); font-size: 26px; line-height: 1.35">{e(p["overview"])}</p>
    </section>

    <section class="card reveal">
      <p class="eyebrow">The challenge</p>
      <div class="inset"><p class="muted">{e(p["challenge"])}</p></div>
    </section>
  </div>

  <div class="grid-2">
    <section class="card reveal">
      <p class="eyebrow">Approach</p>
      <div class="steps">
{steps}
      </div>
    </section>

    <section class="card reveal">
      <p class="eyebrow">Before &amp; after</p>
      <div class="bars">
{bars}
      </div>
    </section>
  </div>

  <section class="card reveal" data-no-tilt>
    <p class="eyebrow">Inside the project</p>
    <div class="gallery">
{gallery}
    </div>
  </section>

  <section class="card reveal">
    <p class="eyebrow">Tools</p>
    <div class="tags-row">{tools}</div>
  </section>

  <nav class="pager reveal" aria-label="More projects">
    <a class="card" href="{prv["slug"]}.html"><div class="dir">← Previous</div><div class="t">{e(prv["title"])}</div></a>
    <a class="card" href="{nxt["slug"]}.html"><div class="dir">Next →</div><div class="t">{e(nxt["title"])}</div></a>
  </nav>

  <p class="sample-note">Sample case study with placeholder figures.</p>
  <p class="footer">© <span data-year></span> {NAME}</p>
</main>

<script src="app.js?v=2"></script>
</body>
</html>
"""
    out = HEAD.format(title=e(p["title"]), name=NAME, desc=e(p["tagline"])) + body
    with open(os.path.join(SITE, p["slug"] + ".html"), "w") as f:
        f.write(out)
    print("wrote", p["slug"])

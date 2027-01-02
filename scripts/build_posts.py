"""Build the Search Notes blog: one <slug>.html per post, plus resources.html.

Posts are written as Markdown in the Dakyanusi repo
(blogs/portfolio-seo/<slug>/post.md). This script turns the ones listed in
POSTS into pages in the same layout as the rest of the site, and rebuilds the
Resources page so every card links to a real post.

    pip install markdown
    python3 scripts/build_posts.py [path/to/blogs/portfolio-seo]

Each post's cover is assets/covers/<slug>.jpg: an abstract, text-free image
generated with ImagineArt (Nano Banana Pro, 16:9) in the site's plum, amber
and lilac palette.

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
NAME = "Misher Webmaster"
# The site owner's one Person entity, defined on /about/.
OWNER_ID = "https://www.misherwebmaster.com/about/#person"
AI_PREVIEW = 8  # stories shown per author on /authors/ before "Show all"
PUBLISHED = ("2026-12-16", "16 Dec 2026")
# Posts revised after publishing: slug -> date of the last real content change.
# Shown as "Updated <date>" in the byline and used as dateModified.
UPDATED_DATES = {
    "local-business-seo-audit-example": "2027-01-02",
    "ahrefs-review": "2026-12-20", "ahrefs-pricing": "2026-12-20",
    "how-to-turn-off-ai-mode": "2026-12-31",
    "what-is-ai-seo": "2027-01-02",
}
# Posts that went out after the first day carry their own publish date.
PUBLISH_DATES = {
    "local-seo-for-small-business": "2026-12-17", "semrush-vs-similarweb": "2026-12-17",
    "check-internal-links": "2026-12-17",
    "content-pillars": "2026-12-18", "best-seo-tools-for-small-businesses": "2026-12-18",
    "hreflang-and-canonical": "2026-12-18",
    "blog-post-template": "2026-12-19", "semrush-alternatives": "2026-12-19",
    "dofollow-vs-nofollow": "2026-12-19",
    "ahrefs-bot": "2026-12-20", "content-brief-template": "2026-12-20",
    "content-strategy-template": "2026-12-20",
    "best-geo-tools": "2026-12-21", "seo-report-dashboard": "2026-12-21",
    "types-of-backlinks": "2026-12-21",
    "content-marketing-ideas": "2026-12-22", "delete-google-business-profile": "2026-12-22",
    "moz-vs-ahrefs": "2026-12-22",
    "content-calendar-template-google-sheets": "2026-12-23",
    "semrush-free-trial": "2026-12-23",
    "what-is-structured-data": "2026-12-23",
    "ai-content-marketing": "2026-12-24", "link-building-pricing": "2026-12-24",
    "sitemap-examples": "2026-12-24",
    "local-seo-cost": "2026-12-26", "long-tail-keywords-examples": "2026-12-26",
    "content-marketing-metrics": "2026-12-26",
    "llm-seo-tools": "2026-12-27", "wordpress-seo-keywords": "2026-12-27",
    "seo-writing-tools": "2026-12-27",
    "what-is-ga4": "2026-12-28", "ecommerce-link-building": "2026-12-28",
    "healthcare-content-marketing": "2026-12-28",
    "local-business-seo-audit-example": "2026-12-28",
    "local-seo-for-law-firms": "2026-12-31", "chatgpt-rank-tracking": "2026-12-31", "edit-google-business-profile": "2026-12-31",
    "what-is-a-canonical-tag": "2026-12-31", "how-to-create-a-sitemap": "2026-12-31", "local-seo-citations": "2026-12-31",
    "ecommerce-seo-audit": "2027-01-02", "on-page-seo-wordpress": "2027-01-02", "sitemap-in-robots-txt": "2027-01-02",
    "google-custom-search-api-shutdown": "2027-01-02", "chatgpt-search-eu-dsa-rules": "2027-01-02",
}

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
    # 16 Dec 2026 batch (authors set in each brief).
    "blog-post-examples", "what-is-an-seo-report", "link-building-tools",
    # 17 Dec 2026 batch.
    "local-seo-for-small-business", "semrush-vs-similarweb", "check-internal-links",
    # 18 Dec 2026 batch.
    "content-pillars", "best-seo-tools-for-small-businesses", "hreflang-and-canonical",
    # 19 Dec 2026 batch.
    "blog-post-template", "semrush-alternatives", "dofollow-vs-nofollow",
    # 20 Dec 2026 batch.
    "ahrefs-bot", "content-brief-template", "content-strategy-template",
    # 21 Dec 2026 batch.
    "best-geo-tools", "seo-report-dashboard", "types-of-backlinks",
    # 22 Dec 2026 batch.
    "content-marketing-ideas", "delete-google-business-profile", "moz-vs-ahrefs",
    # 23 Dec 2026 batch.
    "content-calendar-template-google-sheets", "semrush-free-trial", "what-is-structured-data",
    # 24 Dec 2026 batch.
    "ai-content-marketing", "link-building-pricing", "sitemap-examples",
    # 26 Dec 2026 batch.
    "local-seo-cost", "long-tail-keywords-examples", "content-marketing-metrics",
    # 27 Dec 2026 batch.
    "llm-seo-tools", "wordpress-seo-keywords", "seo-writing-tools",
    # 28 Dec 2026 batch.
    "what-is-ga4", "ecommerce-link-building", "healthcare-content-marketing",
    "local-business-seo-audit-example",
    # 31 Dec 2026 batch.
    "local-seo-for-law-firms", "chatgpt-rank-tracking", "edit-google-business-profile",
    "what-is-a-canonical-tag", "how-to-create-a-sitemap", "local-seo-citations",
    # 2 Jan 2027 batch.
    "ecommerce-seo-audit", "on-page-seo-wordpress", "sitemap-in-robots-txt",
    # SEO Zombie news, newest last.
    "google-serpapi-lawsuit", "chatgpt-business-hub-auto-publish", "google-december-2026-core-update",
    "google-search-sign-in-wall", "google-january-2027-core-update",
    # 18 Dec 2026 news.
    "google-uk-cma-indexing-appeal", "google-algorithmic-deindexing", "newsweek-openai-lawsuit",
    # 19 Dec 2026 news.
    "martin-splitt-leaves-google", "gemini-helium-ai-mode", "youtube-ai-overviews-citations",
    # 20 Dec 2026 news.
    "google-ftc-settlement-ai-search-opt-out", "google-discover-traffic-adapt", "google-rater-guidelines-multi-part-queries",
    # 21 Dec 2026 news.
    "google-cloud-post-fewer-clicks", "chatgpt-for-marketing", "search-console-generative-ai-report",
    # 22 Dec 2026 news.
    "google-ai-overviews-llms-not-great", "chatgpt-ads-policy-sensitive-topics",
    # 23 Dec 2026 news.
    "google-search-console-mcp-server", "google-ai-mode-ads-intentional-discovery",
    # 24 Dec 2026 news.
    "fender-agents-md-ai-shopping", "publishers-selling-ai-visibility",
    # 26 Dec 2026 news.
    "chatgpt-search-ranking-memory", "google-search-console-mcp-takedown",
    # 27 Dec 2026 news.
    "meta-ai-publisher-traffic-filing", "mueller-single-prompt-pages-indexing",
    # 28 Dec 2026 news.
    "google-search-syndication-ai-rivals", "google-business-profile-suspensions-christmas-2026",
    # 31 Dec 2026 news.
    "ai-overviews-france-click-loss-study", "linkedin-company-pages-google-drop",
    # 2 Jan 2027 news.
    "google-custom-search-api-shutdown", "chatgpt-search-eu-dsa-rules",
]

CAT_LABEL = {"guide": "Guide", "tool": "Tool", "note": "Note", "freebie": "Freebie", "news": "News"}

# Posts that few other pages link to. Each is pinned into the "More from
# Search Notes" row of the related posts listed here, so it gets real
# internal links from pages on the same topic.
PIN_RELATED = {
    "how-to-become-an-seo-specialist": ["how-to-do-seo-yourself", "seo-for-small-business", "what-is-ai-seo"],
    "how-to-build-backlinks": ["what-are-backlinks", "seo-for-small-business", "ahrefs-review"],
    "how-to-write-a-content-brief": ["how-to-write-a-blog-post", "content-strategy", "seo-content-strategy"],
    "what-is-keyword-difficulty": ["keyword-research-checklist", "ahrefs-vs-semrush", "how-to-do-seo-yourself"],
    "semrush-alternatives": ["ahrefs-alternatives", "ahrefs-vs-semrush", "best-seo-tools-for-small-businesses"],
    "best-seo-tools-for-small-businesses": ["seo-for-small-business", "how-to-do-seo-yourself", "local-seo-for-small-business"],
    "hreflang-and-canonical": ["check-internal-links", "what-is-a-title-tag"],
    "local-seo-for-small-business": ["how-to-do-seo-yourself", "google-search-console-vs-google-analytics"],
    "semrush-vs-similarweb": ["ahrefs-vs-semrush", "content-marketing-tools"],
    "content-pillars": ["content-strategy", "seo-content-strategy", "what-is-a-content-calendar"],
    "google-uk-cma-indexing-appeal": ["google-serpapi-lawsuit", "google-december-2026-core-update"],
    "newsweek-openai-lawsuit": ["chatgpt-business-hub-auto-publish", "what-is-ai-seo"],
    "google-algorithmic-deindexing": ["technical-seo-vs-on-page-seo", "content-audit"],
}

# ---------- Links to services and case studies ----------
# Every post ends its article with a short "work with me" note: one or two
# service pages (descriptive anchors) and one case study as proof. News posts
# also link back to the evergreen guides that explain the topic.
SERVICES = {
    "hub": "/seo-services/",
    "strat": "/seo-services/strategy-research/",
    "audit": "/seo-services/strategy-research/seo-audit/",
    "vis": "/seo-services/search-visibility/",
    "local": "/seo-services/search-visibility/#vis-geo-h",
    "content": "/seo-services/content/",
    "prune": "/seo-services/content/#ct-mx-h",
    "plan": "/seo-services/content/#ct-life-h",
    "copy": "/seo-services/content/seo-copywriting/",
    "pseo": "/seo-services/content/programmatic-seo/",
    "aeo": "/seo-services/aeo-geo/",
    "aiva": "/seo-services/aeo-geo/ai-visibility-audit/",
    "pct": "/seo-services/aeo-geo/prompt-citation-tracking/",
    "links": "/seo-services/backlinking/",
    "bla": "/seo-services/backlinking/backlink-audit/",
    "pr": "/seo-services/digital-pr/",
    "conv": "/seo-services/conversion/",
    "report": "/seo-services/conversion/#reporting",
    "adv": "/seo-services/advisory/",
    "frac": "/seo-services/advisory/fractional-seo/",
}
# Case study file slugs (case-<slug>.html) and the anchor used to link them.
CASES = {
    "imagineart": "how ImagineArt grew from 270K to 1.55M organic visits a month",
    "imagineart-recovery": "how I'm leading ImagineArt's recovery from a manual action",
    "downtown-dental": "how a Nashville dental practice grew organic traffic 4×",
    "imagineart-programmatic": "134 programmatic tool pages for ImagineArt",
    "vios": "the audit and 16-article content program for ViOS Coworking",
    "chatly": "the SEO strategy I built for Chatly",
    "seo-teardowns": "22 teardowns of small sites that beat big brands",
    "writing": "my published writing samples",
}
# slug -> ([(service key, anchor), ...], case slug, [guide slugs] for news)
WORK_WITH = {
    "local-business-seo-audit-example": ([("audit", "SEO audits"), ("local", "local search work")], "downtown-dental"),
    "content-strategy": ([("content", "content strategy services"), ("frac", "fractional SEO leadership"), ("hub", "full SEO services")], "vios"),
    "how-to-do-seo-yourself": ([("adv", "SEO advisory"), ("links", "link building"), ("conv", "conversion optimization"), ("hub", "done-for-you SEO services")], "downtown-dental"),
    "keyword-research-checklist": ([("strat", "keyword research and topical maps"), ("pseo", "programmatic SEO")], "chatly"),
    "how-to-turn-off-ai-mode": ([("aeo", "AI search optimization (AEO and GEO)"), ("aiva", "AI visibility audits"), ("pct", "AI citation tracking")], "downtown-dental"),
    "how-to-write-a-blog-post": ([("copy", "SEO content writing")], "vios"),
    "what-is-a-title-tag": ([("audit", "SEO audits"), ("copy", "SEO copywriting")], "vios"),
    "google-search-console-vs-google-analytics": ([("conv", "GA4 and Search Console setup")], "imagineart"),
    "technical-seo-vs-on-page-seo": ([("vis", "technical SEO services"), ("audit", "technical SEO audits"), ("hub", "monthly SEO services")], "imagineart-recovery"),
    "what-are-backlinks": ([("links", "white-hat link building"), ("bla", "backlink audits"), ("pr", "digital PR")], "seo-teardowns"),
    "seo-for-small-business": ([("hub", "SEO services in Pakistan"), ("local", "local SEO"), ("conv", "conversion optimization")], "downtown-dental"),
    "what-is-a-content-calendar": ([("plan", "editorial planning"), ("copy", "SEO copywriting")], "vios"),
    "what-is-ai-seo": ([("aeo", "generative engine optimization services"), ("pct", "AI citation tracking"), ("pr", "digital PR"), ("hub", "SEO services for Google and AI search")], "downtown-dental"),
    "ahrefs-vs-semrush": ([("adv", "SEO tool and stack advice"), ("links", "link building")], "seo-teardowns"),
    "content-audit": ([("prune", "content audits"), ("audit", "full SEO audits"), ("hub", "ongoing SEO services")], "imagineart"),
    "how-to-become-an-seo-specialist": ([("adv", "SEO training and SOPs"), ("frac", "fractional SEO leadership")], "imagineart"),
    "how-to-write-a-content-brief": ([("content", "content strategy services"), ("copy", "SEO copywriting")], "vios"),
    "seo-report-template": ([("report", "monthly SEO reporting"), ("frac", "fractional SEO leadership")], "imagineart"),
    "ahrefs-pricing": ([("adv", "SEO tool reviews")], "seo-teardowns"),
    "seo-content-strategy": ([("content", "SEO content strategy services"), ("strat", "topical maps"), ("frac", "fractional SEO leadership")], "vios"),
    "ahrefs-alternatives": ([("adv", "help picking SEO tools")], "seo-teardowns"),
    "how-to-build-backlinks": ([("links", "white-hat link building"), ("pr", "digital PR"), ("bla", "backlink audits"), ("hub", "complete SEO services")], "seo-teardowns"),
    "influencer-content-strategy": ([("content", "content planning"), ("pr", "digital PR")], "vios"),
    "ahrefs-vs-semrush-vs-moz": ([("adv", "SEO stack reviews")], "seo-teardowns"),
    "content-marketing-tools": ([("content", "content strategy services"), ("copy", "SEO copywriting")], "vios"),
    "what-is-keyword-difficulty": ([("strat", "keyword research services"), ("pseo", "programmatic SEO")], "imagineart-programmatic"),
    "ahrefs-review": ([("adv", "SEO advisory"), ("bla", "backlink audits")], "seo-teardowns"),
    "blog-post-examples": ([("copy", "SEO copywriting")], "writing"),
    "what-is-an-seo-report": ([("report", "monthly SEO reporting"), ("frac", "fractional SEO leadership"), ("hub", "SEO services with monthly reporting")], "imagineart"),
    "link-building-tools": ([("links", "link building services"), ("pr", "digital PR"), ("bla", "backlink audits")], "seo-teardowns"),
    "local-seo-for-small-business": ([("local", "local SEO services"), ("conv", "conversion optimization"), ("links", "link building"), ("hub", "SEO services in Pakistan")], "downtown-dental"),
    "semrush-vs-similarweb": ([("adv", "SEO tool stack reviews")], "seo-teardowns"),
    "check-internal-links": ([("audit", "internal link audits"), ("vis", "technical SEO"), ("pseo", "programmatic SEO"), ("hub", "full SEO services")], "imagineart-programmatic"),
    "content-pillars": ([("content", "content strategy"), ("strat", "topical maps"), ("pseo", "programmatic SEO")], "vios"),
    "best-seo-tools-for-small-businesses": ([("adv", "help choosing SEO tools"), ("frac", "fractional SEO leadership"), ("conv", "conversion optimization"), ("hub", "SEO services for small businesses")], "downtown-dental"),
    "hreflang-and-canonical": ([("local", "international SEO fixes"), ("pseo", "programmatic SEO"), ("hub", "SEO services in Pakistan and abroad")], "imagineart"),
    "blog-post-template": ([("copy", "SEO content writing")], "writing"),
    "semrush-alternatives": ([("adv", "an SEO tool plan")], "seo-teardowns"),
    "dofollow-vs-nofollow": ([("links", "link building"), ("bla", "backlink audits"), ("pr", "digital PR")], "seo-teardowns"),
    "ahrefs-bot": ([("vis", "technical SEO services"), ("adv", "SEO tool advice")], "seo-teardowns"),
    "content-brief-template": ([("copy", "SEO content writing"), ("content", "content strategy services")], "vios"),
    "content-strategy-template": ([("content", "content strategy services")], "vios"),
    "best-geo-tools": ([("aeo", "generative engine optimization services"), ("pct", "AI citation tracking")], "downtown-dental"),
    "seo-report-dashboard": ([("report", "SEO reporting setup"), ("audit", "SEO audits")], "seo-teardowns"),
    "types-of-backlinks": ([("links", "link building"), ("bla", "backlink audits"), ("hub", "SEO services in Pakistan")], "seo-teardowns"),
    "content-marketing-ideas": ([("content", "content strategy services"), ("plan", "editorial planning")], "vios"),
    "delete-google-business-profile": ([("local", "local SEO"), ("adv", "SEO advisory")], "downtown-dental"),
    "moz-vs-ahrefs": ([("adv", "SEO tool advice"), ("bla", "backlink audits")], "seo-teardowns"),
    "content-calendar-template-google-sheets": ([("plan", "editorial planning"), ("content", "content strategy services")], "vios"),
    "semrush-free-trial": ([("adv", "SEO tool and stack advice"), ("strat", "keyword research")], "seo-teardowns"),
    "what-is-structured-data": ([("vis", "technical SEO services"), ("audit", "technical SEO audits")], "imagineart-recovery"),
    "ai-content-marketing": ([("content", "content strategy services"), ("copy", "SEO content writing")], "vios"),
    "link-building-pricing": ([("links", "white-hat link building"), ("pr", "digital PR"), ("bla", "backlink audits")], "seo-teardowns"),
    "sitemap-examples": ([("vis", "technical SEO services"), ("audit", "technical SEO audits")], "imagineart-programmatic"),
    "local-seo-cost": ([("local", "local SEO services"), ("audit", "SEO audits"), ("hub", "SEO services in Pakistan")], "downtown-dental"),
    "long-tail-keywords-examples": ([("strat", "keyword research services"), ("copy", "SEO content writing")], "imagineart-programmatic"),
    "content-marketing-metrics": ([("report", "SEO reporting setup"), ("content", "content strategy services")], "vios"),
    "llm-seo-tools": ([("pct", "AI citation tracking"), ("aiva", "AI visibility audits")], "imagineart"),
    "wordpress-seo-keywords": ([("copy", "SEO content writing"), ("audit", "SEO audits")], "vios"),
    "seo-writing-tools": ([("copy", "SEO content writing"), ("content", "content strategy services")], "vios"),
    "what-is-ga4": ([("report", "SEO reporting setup"), ("audit", "SEO audits")], "vios"),
    "ecommerce-link-building": ([("links", "link building"), ("audit", "SEO audits")], "imagineart"),
    "healthcare-content-marketing": ([("content", "content strategy services"), ("copy", "SEO content writing")], "downtown-dental"),
    "local-seo-for-law-firms": ([("local", "local SEO services"), ("audit", "SEO audits")], "downtown-dental"),
    "chatgpt-rank-tracking": ([("pct", "AI citation tracking"), ("aiva", "AI visibility audits")], "imagineart"),
    "edit-google-business-profile": ([("local", "local SEO services")], "downtown-dental"),
    "what-is-a-canonical-tag": ([("audit", "SEO audits")], "vios"),
    "how-to-create-a-sitemap": ([("audit", "SEO audits")], "vios"),
    "local-seo-citations": ([("local", "local SEO services")], "downtown-dental"),
    "ecommerce-seo-audit": ([("audit", "SEO audits"), ("vis", "technical SEO")], "vios"),
    "on-page-seo-wordpress": ([("audit", "SEO audits")], "downtown-dental"),
    "sitemap-in-robots-txt": ([("vis", "technical SEO"), ("audit", "SEO audits")], "vios"),
    # SEO Zombie news.
    "google-serpapi-lawsuit": ([("pct", "rank and AI citation tracking")], None,
                               ["ahrefs-vs-semrush", "semrush-alternatives"]),
    "chatgpt-business-hub-auto-publish": ([("aeo", "getting cited by ChatGPT and other AI engines"), ("aiva", "AI visibility audits"), ("pct", "AI citation tracking")], None,
                                          ["what-is-ai-seo", "how-to-write-a-blog-post"]),
    "google-december-2026-core-update": ([("audit", "SEO audits after a core update"), ("vis", "technical SEO")], None,
                                         ["content-audit", "technical-seo-vs-on-page-seo"]),
    "google-search-sign-in-wall": ([("aeo", "AI search visibility"), ("aiva", "AI visibility audits")], None,
                                   ["how-to-turn-off-ai-mode", "google-search-console-vs-google-analytics"]),
    "google-january-2027-core-update": ([("audit", "SEO audits"), ("prune", "content refreshes and pruning")], None,
                                        ["content-audit", "seo-content-strategy"]),
    "google-uk-cma-indexing-appeal": ([("vis", "fixing indexing problems")], None,
                                      ["technical-seo-vs-on-page-seo", "check-internal-links"]),
    "google-algorithmic-deindexing": ([("bla", "Google penalty recovery"), ("audit", "SEO audits")], "imagineart-recovery",
                                      ["technical-seo-vs-on-page-seo", "content-audit"]),
    "newsweek-openai-lawsuit": ([("pct", "AI citation tracking"), ("aiva", "AI visibility audits")], None, ["what-is-ai-seo"]),
    "martin-splitt-leaves-google": ([("vis", "technical SEO services")], None,
                                    ["technical-seo-vs-on-page-seo", "check-internal-links"]),
    "gemini-helium-ai-mode": ([("aeo", "AI search optimization (AEO and GEO)"), ("aiva", "AI visibility audits"), ("pct", "AI citation tracking")], None,
                              ["how-to-turn-off-ai-mode", "what-is-ai-seo"]),
    "youtube-ai-overviews-citations": ([("pct", "AI citation tracking"), ("aeo", "AI search optimization"), ("aiva", "AI visibility audits")], None,
                                       ["what-is-ai-seo"]),
    "google-ftc-settlement-ai-search-opt-out": ([("aeo", "AI search optimization (AEO and GEO)"), ("aiva", "AI visibility audits")], None,
                                                ["how-to-turn-off-ai-mode", "what-is-ai-seo"]),
    "google-discover-traffic-adapt": ([("audit", "SEO audits"), ("prune", "content audits")], None,
                                      ["content-audit", "google-search-console-vs-google-analytics"]),
    "google-rater-guidelines-multi-part-queries": ([("prune", "content audits"), ("local", "local SEO")], None,
                                                   ["local-seo-for-small-business", "how-to-write-a-blog-post"]),
    "google-cloud-post-fewer-clicks": ([("aiva", "AI visibility audits"), ("aeo", "AI search optimization (AEO and GEO)")], None,
                                       ["what-is-ai-seo", "how-to-turn-off-ai-mode"]),
    "chatgpt-for-marketing": ([("adv", "SEO tool and stack advice"), ("pct", "ChatGPT citation tracking")], None,
                              ["what-is-ai-seo", "content-marketing-tools"]),
    "search-console-generative-ai-report": ([("report", "SEO reporting setup"), ("pct", "AI citation tracking")], None,
                                            ["google-search-console-vs-google-analytics", "seo-report-dashboard"]),
    "google-ai-overviews-llms-not-great": ([("aiva", "AI visibility audits"), ("pct", "AI citation tracking")], None,
                                           ["what-is-ai-seo", "best-geo-tools"]),
    "chatgpt-ads-policy-sensitive-topics": ([("aeo", "AI search optimization (AEO and GEO)"), ("pct", "ChatGPT citation tracking")], None,
                                            ["what-is-ai-seo", "best-geo-tools"]),
    "google-search-console-mcp-server": ([("report", "SEO reporting setup"), ("pct", "AI citation tracking")], None,
                                         ["google-search-console-vs-google-analytics", "seo-report-dashboard"]),
    "google-ai-mode-ads-intentional-discovery": ([("aeo", "AI search optimization (AEO and GEO)"), ("pct", "AI citation tracking")], None,
                                                 ["what-is-ai-seo", "best-geo-tools"]),
    "fender-agents-md-ai-shopping": ([("aeo", "AI search optimization (AEO and GEO)"), ("aiva", "AI visibility audits")], None,
                                     ["what-is-ai-seo", "ahrefs-bot"]),
    "publishers-selling-ai-visibility": ([("pct", "AI citation tracking"), ("pr", "digital PR")], None,
                                         ["what-is-ai-seo", "best-geo-tools"]),
    "chatgpt-search-ranking-memory": ([("pct", "ChatGPT citation tracking"), ("aiva", "AI visibility audits")], None,
                                      ["what-is-ai-seo", "best-geo-tools"]),
    "google-search-console-mcp-takedown": ([("report", "SEO reporting setup"), ("pct", "AI citation tracking")], None,
                                           ["google-search-console-vs-google-analytics", "seo-report-dashboard"]),
    "meta-ai-publisher-traffic-filing": ([("pct", "AI citation tracking"), ("aiva", "AI visibility audits")], None,
                                         ["what-is-ai-seo", "ahrefs-bot"]),
    "mueller-single-prompt-pages-indexing": ([("prune", "content audits"), ("vis", "technical SEO services")], None,
                                             ["content-audit", "what-is-ai-seo"]),
    "google-search-syndication-ai-rivals": ([("aeo", "AI search optimization (AEO and GEO)"), ("aiva", "AI visibility audits")], None,
                                            ["what-is-ai-seo", "best-geo-tools"]),
    "google-business-profile-suspensions-christmas-2026": ([("local", "local SEO services")], None,
                                                           ["delete-google-business-profile", "local-seo-cost"]),
    "ai-overviews-france-click-loss-study": ([("aiva", "AI visibility audits"), ("aeo", "AI search optimization (AEO and GEO)")], None,
                                             ["how-to-turn-off-ai-mode", "what-is-ai-seo"]),
    "linkedin-company-pages-google-drop": ([("audit", "SEO audits"), ("pct", "AI citation tracking")], None,
                                           ["what-is-ai-seo", "best-geo-tools"]),
    "google-custom-search-api-shutdown": ([("adv", "SEO tool and stack advice"), ("vis", "technical SEO")], None,
                                          ["seo-writing-tools", "how-to-create-a-sitemap"]),
    "chatgpt-search-eu-dsa-rules": ([("aeo", "AI search optimization (AEO and GEO)"), ("pct", "AI citation tracking")], None,
                                    ["what-is-ai-seo", "chatgpt-rank-tracking"]),
}
# News posts not listed above get the service for their beat.
BEAT_WORK = {
    "algorithm": ([("audit", "SEO audits"), ("vis", "technical SEO")], None, ["content-audit"]),
    "ai": ([("aeo", "AI search optimization (AEO and GEO)")], None, ["what-is-ai-seo"]),
    "tools": ([("adv", "SEO tool and stack advice")], None, ["ahrefs-vs-semrush"]),
    "action": ([("hub", "SEO services")], None, ["how-to-do-seo-yourself"]),
}


def service_href(path, text):
    """Where a writer's /services/... link goes. seo-consulting is a catch-all
    in the briefs, so its anchor text picks the service page."""
    t = text.lower()
    if path.startswith("/services/seo-audit"):
        return SERVICES["conv"] if "tracking" in t else SERVICES["audit"]
    if path.startswith("/services/content-strategy"):
        return SERVICES["content"]
    if path.startswith("/services/seo-content-writing"):
        return SERVICES["copy"]
    for words, key in ((("link profile",), "bla"), (("link", "backlink"), "links"),
                       (("ai search", "ai visibility", "ai "), "aeo"), (("local", "listing"), "local"),
                       (("keyword",), "strat"), (("90 days",), "frac"),
                       (("tool", "stack", "second opinion"), "adv")):
        if any(w in t for w in words):
            return SERVICES[key]
    return SERVICES["hub"]


# Contact button in the header and at the end of each post.
CONTACT_CTA = {
    "content-strategy": "Plan my content strategy",
    "how-to-do-seo-yourself": "Get my SEO reviewed",
    "keyword-research-checklist": "Get my keyword research",
    "how-to-turn-off-ai-mode": "Improve my AI visibility",
    "how-to-write-a-blog-post": "Get my blog posts written",
    "what-is-a-title-tag": "Get my title tags reviewed",
    "google-search-console-vs-google-analytics": "Set up my analytics",
    "technical-seo-vs-on-page-seo": "Get a technical SEO audit",
    "what-are-backlinks": "Get help with backlinks",
    "seo-for-small-business": "Get SEO for my business",
    "what-is-a-content-calendar": "Build my content calendar",
    "what-is-ai-seo": "Get cited by AI search",
    "ahrefs-vs-semrush": "Pick the right SEO tool",
    "content-audit": "Get a content audit",
    "how-to-become-an-seo-specialist": "Ask about SEO training",
    "how-to-write-a-content-brief": "Get content briefs written",
    "seo-report-template": "Get monthly SEO reports",
    "ahrefs-pricing": "Pick the right Ahrefs plan",
    "seo-content-strategy": "Plan my SEO content",
    "ahrefs-alternatives": "Help me pick an SEO tool",
    "how-to-build-backlinks": "Get link building help",
    "influencer-content-strategy": "Plan my influencer content",
    "ahrefs-vs-semrush-vs-moz": "Choose my SEO stack",
    "content-marketing-tools": "Set up my content stack",
    "what-is-keyword-difficulty": "Find keywords I can win",
    "ahrefs-review": "Ask me about Ahrefs",
    "blog-post-examples": "Get my blog posts written",
    "what-is-an-seo-report": "Get monthly SEO reports",
    "link-building-tools": "Get link building help",
    "local-seo-for-small-business": "Get local SEO help",
    "semrush-vs-similarweb": "Choose the right tool",
    "check-internal-links": "Audit my internal links",
    "content-pillars": "Plan my content pillars",
    "best-seo-tools-for-small-businesses": "Choose my SEO tools",
    "hreflang-and-canonical": "Fix my hreflang tags",
    "blog-post-template": "Get my blog posts written",
    "semrush-alternatives": "Find my Semrush alternative",
    "dofollow-vs-nofollow": "Get my backlinks audited",
    "ahrefs-bot": "Get a technical SEO audit",
    "content-brief-template": "Get content briefs written",
    "content-strategy-template": "Get my strategy reviewed",
    "best-geo-tools": "Get cited by AI search",
    "seo-report-dashboard": "Set up my SEO reporting",
    "types-of-backlinks": "Get my backlinks audited",
    "content-marketing-ideas": "Get a content plan built",
    "delete-google-business-profile": "Fix my local listings",
    "moz-vs-ahrefs": "Get help picking SEO tools",
    "content-calendar-template-google-sheets": "Build my content calendar",
    "semrush-free-trial": "Pick the right SEO tool",
    "what-is-structured-data": "Fix my structured data",
    "ai-content-marketing": "Plan my content workflow",
    "link-building-pricing": "Get an honest link quote",
    "sitemap-examples": "Check my sitemap",
    "local-seo-cost": "Get a local SEO quote",
    "long-tail-keywords-examples": "Find my long tail keywords",
    "content-marketing-metrics": "Set up my content metrics",
    "llm-seo-tools": "Track my AI visibility",
    "wordpress-seo-keywords": "Check my WordPress SEO",
    "seo-writing-tools": "Help me write content that ranks",
    "what-is-ga4": "Check my GA4 setup",
    "ecommerce-link-building": "Plan links for my store",
    "healthcare-content-marketing": "Plan my health content",
    "local-seo-for-law-firms": "Grow my firm's local SEO",
    "chatgpt-rank-tracking": "Track my AI visibility",
    "edit-google-business-profile": "Fix my Business Profile",
    "what-is-a-canonical-tag": "Audit my canonical tags",
    "how-to-create-a-sitemap": "Check my sitemap",
    "local-seo-citations": "Fix my local listings",
    "ecommerce-seo-audit": "Audit my online store",
    "on-page-seo-wordpress": "Fix my WordPress SEO",
    "sitemap-in-robots-txt": "Check my sitemap setup",
    # SEO Zombie news.
    "google-serpapi-lawsuit": "Set up my rank tracking",
    "chatgpt-business-hub-auto-publish": "Get cited by ChatGPT",
    "google-december-2026-core-update": "Get a core update audit",
    "google-search-sign-in-wall": "Improve my AI visibility",
    "google-january-2027-core-update": "Get a core update audit",
    "google-uk-cma-indexing-appeal": "Fix my indexing issues",
    "google-algorithmic-deindexing": "Recover my lost rankings",
    "newsweek-openai-lawsuit": "Track my AI citations",
    "martin-splitt-leaves-google": "Get a technical SEO audit",
    "gemini-helium-ai-mode": "Get seen in AI Mode",
    "youtube-ai-overviews-citations": "Get cited in AI Overviews",
    "google-ftc-settlement-ai-search-opt-out": "Improve my AI visibility",
    "google-discover-traffic-adapt": "Diagnose my traffic drop",
    "google-rater-guidelines-multi-part-queries": "Get a content audit",
    "google-cloud-post-fewer-clicks": "Measure my AI click loss",
    "chatgpt-for-marketing": "Get cited by ChatGPT",
    "search-console-generative-ai-report": "Set up my AI reporting",
    "google-ai-overviews-llms-not-great": "Audit my AI visibility",
    "chatgpt-ads-policy-sensitive-topics": "Get cited by ChatGPT",
    "google-search-console-mcp-server": "Set up my SEO reporting",
    "google-ai-mode-ads-intentional-discovery": "Protect my AI visibility",
    "fender-agents-md-ai-shopping": "Check my AI agent files",
    "publishers-selling-ai-visibility": "Track my AI citations",
    "chatgpt-search-ranking-memory": "Check my ChatGPT visibility",
    "google-search-console-mcp-takedown": "Set up my SEO reporting",
    "meta-ai-publisher-traffic-filing": "Check my AI traffic",
    "mueller-single-prompt-pages-indexing": "Audit my unindexed pages",
    "google-search-syndication-ai-rivals": "Get found by AI search",
    "google-business-profile-suspensions-christmas-2026": "Get help with my profile",
    "ai-overviews-france-click-loss-study": "Check my AI click loss",
    "linkedin-company-pages-google-drop": "Check my brand results",
    "google-custom-search-api-shutdown": "Check my search tools",
    "chatgpt-search-eu-dsa-rules": "Track my AI citations",
}


def work_with_html(post, by_slug):
    """The closing "work with me" note for a post (empty if nothing fits)."""
    entry = WORK_WITH.get(post["slug"]) or BEAT_WORK.get(post.get("beat"))
    if not entry:
        return ""
    services, case = entry[0], entry[1]
    guides = [g for g in (entry[2] if len(entry) > 2 else []) if g in by_slug and g != post["slug"]]
    links = [f'<a href="{SERVICES[k]}">{escape(a)}</a>' for k, a in services]
    listed = links[0] if len(links) == 1 else f"{', '.join(links[:-1])} and {links[-1]}"
    parts = [f"Need this done for you? I offer {listed}."]
    if case:
        parts.append(f'See it in practice: <a href="case-{case}.html">{escape(CASES[case])}</a>.')
    html = f'<p>{" ".join(parts)}</p>'
    if guides:
        g = " and ".join(f'<a href="{s}.html">{escape(by_slug[s]["h1"])}</a>' for s in guides)
        html += f"<p>Background reading: {g}.</p>"
    if post["slug"] in CONTACT_CTA:
        html += (f'\n        <a class="btn post-cta-btn" href="contact.html">'
                 f'<span>{escape(CONTACT_CTA[post["slug"]])}</span><span class="arrow" aria-hidden="true">→</span></a>')
    return f'\n      <aside class="post-next" aria-label="Work with me">\n        {html}\n      </aside>'
NOTE_ICON = {"A": "search", "B": "search", "C": "doc", "D": "target", "E": "doc", "F": "tool",
             "G": "chart", "H": "link", "I": "idea", "J": "chart", "K": "target", "L": "note", "M": "tool"}

# Inline placeholders the writers left in a couple of posts.
FIXUPS = {
    "[[ADD: your own workflow]]": "Writer by the due date, editor within two days",
    " ([[volume]])": "",
}


def category(fmt):
    f = fmt.lower()
    if f.startswith("news"):
        return "news"
    if "template" in f:
        return "freebie"
    if any(k in f for k in ("comparison", "pricing", "review", "roundup")):
        return "tool"
    if f.startswith("explainer"):
        return "note"
    return "guide"


def site_href(url, live):
    """Map the Markdown's site-relative links onto this site's flat pages.
    A #fragment on a post link is kept, so CTAs can point at a section (#download)."""
    m = re.match(r"/resources/(?:seo-zombie/)?([a-z0-9-]+)/?(#[\w-]+)?", url)
    if m and m.group(1) == "seo-zombie":
        return "seo-zombie.html"
    if m:
        return f"{m.group(1)}.html{m.group(2) or ''}" if m.group(1) in live else None
    for prefix, page in (("/services", "contact.html"), ("/about", "about.html"),
                         ("/work", "work.html"), ("/contact", "contact.html"),
                         ("/resources", "resources.html"), ("/free", "resources.html")):
        if url.startswith(prefix):
            return page
    return url


# Meta titles shortened to 60 characters or fewer, so Google doesn't cut them off.
SHORT_TITLES = {
    'chatgpt-business-hub-auto-publish': 'ChatGPT Business Hub now auto-publishes business agents',
    'chatgpt-for-marketing': 'ChatGPT for Marketing: what launched and what it means',
    'google-algorithmic-deindexing': 'Google cut a 20-year-old site to one page: what happened',
    'google-december-2026-core-update': 'Google December 2026 core update: winners, losers and dates',
    'search-console-generative-ai-report': 'Search Console and GA4 AI reports: how to use them',
    'youtube-ai-overviews-citations': 'YouTube cited in 30% of AI Overviews, Scrunch study finds',
}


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
    post = {
        "slug": slug, "h1": h1, "md": art, "words": words, "mins": max(3, round(words / 230)),
        "title": SHORT_TITLES.get(slug, field("Meta title")), "desc": field("Meta description"),
        "cluster": brief["cluster"][0], "cat": cat,
        "art": f"covers/{slug}.jpg",
        "published": PUBLISHED[0], "modified": PUBLISHED[0], "date_label": PUBLISHED[1],
        "author": brief.get("author", "zahida-misher"),
    }
    if slug in PUBLISH_DATES:
        post.update(published=PUBLISH_DATES[slug], modified=PUBLISH_DATES[slug],
                    date_label=day_label(PUBLISH_DATES[slug]))
    if slug in UPDATED_DATES:
        post["modified"] = UPDATED_DATES[slug]
        post["updated_label"] = day_label(post["modified"])
    if cat == "news":
        # News posts carry their own dates and beat in the front matter. The
        # cover is shared by every post on the same beat (assets/covers/news-<beat>.jpg).
        front = dict(re.findall(r"^(\w+):\s*(.+)$", raw.split("---")[1], re.M))
        post.update(beat=front["beat"], art=f"covers/news-{front['beat']}.jpg",
                    published=front["published"], modified=front.get("updated", front["published"]),
                    developing=front.get("developing") == "true")
        post["date_label"] = day_label(post["published"])
        post["updated_label"] = day_label(post["modified"]) if post["modified"] != post["published"] else ""
    return post


def post_url(p):
    """Final URL of a post: news lives under SEO Zombie, blog posts under Resources."""
    return f"/resources/seo-zombie/{p['slug']}/" if p["cat"] == "news" else f"/resources/{p['slug']}/"


def day_label(iso):
    """2026-12-16 -> 16 Dec 2026, matching PUBLISHED[1]."""
    from datetime import date
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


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

    # Writers' /services/... links go to the matching service page, by anchor text.
    html = re.sub(r'<a href="(/services/[^"]*)">(.*?)</a>',
                  lambda m: f'<a href="{service_href(m.group(1), m.group(2))}">{m.group(2)}</a>', html, flags=re.S)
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
    news = post["cat"] == "news"
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": "index.html"},
              {"@type": "ListItem", "position": 2, "name": "Resources", "item": "resources.html"}]
    if news:
        crumbs.append({"@type": "ListItem", "position": 3, "name": "SEO Zombie", "item": f"{NEWS_SLUG}.html"})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": post["h1"]})
    article = {"@type": "NewsArticle" if news else "BlogPosting", "headline": post["h1"], "description": post["desc"],
               "datePublished": post["published"], "dateModified": post["modified"], "image": f"assets/{post['art']}",
               "author": author_schema(post)}
    if news:
        # Google's Article structured data guidance for news: dates with a timezone,
        # images in 16:9, 4:3 and 1:1, the publisher as an organization, and the page itself.
        # https://developers.google.com/search/docs/appearance/structured-data/article
        cover = post["art"][:-len(".jpg")]
        article.update(
            datePublished=news_stamp(post["published"]), dateModified=news_stamp(post["modified"]),
            image=[{"@type": "ImageObject", "url": f"assets/{cover}{suffix}.jpg"} for suffix in ("", "-4x3", "-1x1")],
            url=f"{post['slug']}.html", mainEntityOfPage={"@type": "WebPage", "@id": f"{post['slug']}.html"},
            publisher=NEWS_PUBLISHER, articleSection="SEO Zombie", inLanguage="en", isAccessibleForFree=True)
    graph = [article, {"@type": "BreadcrumbList", "itemListElement": crumbs}]
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": unescape(q),
             "acceptedAnswer": {"@type": "Answer", "text": unescape(a)}} for q, a in faqs]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>'


def author_of(post):
    return next(a for a in AUTHORS if a["slug"] == post["author"])


def author_schema(post):
    au = author_of(post)
    if au["slug"] == "zahida-misher":
        # The site owner: point at the one Person entity defined on /about/.
        return {"@type": "Person", "@id": OWNER_ID, "name": au["name"],
                "url": "https://www.misherwebmaster.com/about/", "sameAs": au["same_as"]}
    person = {"@type": "Person", "name": au["name"], "url": f"authors.html#{au['slug']}"}
    if au["same_as"]:
        person["sameAs"] = au["same_as"]
    return person


def author_links(au):
    """Profile chips for the "Written by" box. Plain followed links: never add
    nofollow, ugc or sponsored here."""
    out = []
    for text, url in au.get("card_links", au["links"]):
        icon = next((i for host, i in LINK_ICONS.items() if host in url), "link")
        ext = "" if url.endswith(".html") else ' target="_blank" rel="noopener"'
        out.append(f'<a class="chip" href="{url}"{ext}><span class="ico sm" data-icon="{icon}"></span>{escape(text)}</a>')
    return "\n            ".join(out)


def short(h1):
    return re.split(r"[:?]", h1)[0].strip()


def write_post(post, posts, live):
    body, toc, faqs = render_body(post, live)
    others = [p for p in posts if p["slug"] != post["slug"]]
    pinned = [p for p in others if post["slug"] in PIN_RELATED.get(p["slug"], [])]
    recent = pinned + sorted((p for p in others if p not in pinned),
                             key=lambda p: p["cluster"] != post["cluster"])
    recent = recent[:4]
    label = CAT_LABEL[post["cat"]]
    au = author_of(post)
    first = au["name"].split()[0]
    card = au.get("card") or re.split(r"(?<=[.:])\s", au["bio"])[0]
    zombie = f'<a href="{NEWS_SLUG}.html">SEO Zombie</a><span>›</span>' if post["cat"] == "news" else ""
    dated = f'<time datetime="{post["published"]}">{post["date_label"]}</time>'
    if post.get("updated_label"):
        dated += f' · Updated <time datetime="{post["modified"]}">{post["updated_label"]}</time>'
    if post.get("developing"):
        dated += " · Developing story"
    hero_cta = (f'\n      <a class="btn hero-cta-btn" href="contact.html"><span>{escape(CONTACT_CTA[post["slug"]])}</span>'
                f'<span class="arrow" aria-hidden="true">→</span></a>' if post["slug"] in CONTACT_CTA else "")
    out = [HEAD.format(title=escape(post["title"]), desc=escape(post["desc"]),
                       schema=schema(post, faqs), page="post")]
    out.append(f"""<main class="wrap wide">

  <header class="card post-hero reveal" data-no-tilt>
    <div class="post-hero-text">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>›</span><a href="resources.html">Resources</a><span>›</span>{zombie}<span aria-current="page">{escape(short(post["h1"]))}</span></nav>
      <h1>{escape(post["h1"])}</h1>
      <p class="dek">{escape(post["desc"])}</p>{hero_cta}
      <div class="byline">
        <img src="assets/authors/{au["slug"]}.jpg" alt="">
        <span><strong><a href="authors.html#{au["slug"]}">{escape(au["name"])}</a></strong></span>
        <span class="dot">·</span><span>{dated}</span>
        <span class="dot">·</span><span>{post["mins"]} min read</span>
      </div>
    </div>
    <div class="post-hero-art thumb"><img class="art" src="assets/{post["art"]}" alt=""></div>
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
    out.append(work_with_html(post, {p["slug"]: p for p in posts}))
    out.append(f"""
      <div class="author-card">
        <img src="assets/authors/{au["slug"]}.jpg" alt="">
        <div>
          <p class="eyebrow" style="margin-bottom: 6px">Written by</p>
          <h3><a href="authors.html#{au["slug"]}">{escape(au["name"])}</a></h3>
          <p class="muted">{escape(card)}</p>
          <div class="author-links">
            {author_links(au)}
            <a class="chip all" href="authors.html#{au["slug"]}">All pieces by {escape(first)} →</a>
          </div>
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
""")
    (ROOT / f"{post['slug']}.html").write_text("".join(out))


# ---------- Resources page ----------

def meta(p, date=True):
    extra = f"<span>{p['date_label']}</span>" if date else ""
    return f'<div class="meta"><span class="cat">{CAT_LABEL[p["cat"]]}</span>{extra}</div>'


def first_sentence(p):
    return escape(re.split(r"(?<=[.?!])\s", p["desc"])[0])


def search_box(posts):
    """A title search over every published post. The index rides along in the page as JSON;
    app.js filters it as the reader types (every word typed must appear in the title)."""
    idx = [{"t": p["h1"], "u": post_url(p), "c": CAT_LABEL[p["cat"]], "d": p["date_label"], "m": p["mins"]}
           for p in reversed(list(posts))]
    data = json.dumps(idx, ensure_ascii=False).replace("</", "<\\/")
    return f"""    <div class="mast-search" data-search role="search">
      <label class="search-field"><span class="ico sm" data-icon="search"></span><span class="sr">Search posts by title</span><input type="search" name="q" placeholder="Search every post by title" autocomplete="off" data-search-input></label>
      <div class="search-results" data-search-results aria-live="polite" hidden></div>
      <script type="application/json" data-search-index>{data}</script>
    </div>
"""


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
{search_box(P.values())}    <div class="mast-cats chips" data-filters role="group" aria-label="Filter posts">
      <button class="chip" data-filter="all" aria-pressed="true">All</button>
      <button class="chip" data-filter="guide" aria-pressed="false"><span class="ico sm" data-icon="doc"></span>Guides</button>
      <button class="chip" data-filter="tool" aria-pressed="false"><span class="ico sm" data-icon="tool"></span>Tools</button>
      <button class="chip" data-filter="note" aria-pressed="false"><span class="ico sm" data-icon="note"></span>Notes</button>
      <button class="chip" data-filter="freebie" aria-pressed="false"><span class="ico sm" data-icon="gift"></span>Freebies</button>
      <a class="chip" href="{NEWS_SLUG}.html"><span class="ico sm" data-icon="clock"></span>News</a>
      <a class="chip" href="authors.html"><span class="ico sm" data-icon="doc"></span>Authors</a>
    </div>
  </header>

  <!-- Lead row: main story + side story -->
  <section class="mag-lead" data-section>
    <a class="card story lead reveal" {a("content-strategy")}>
      <div class="thumb"><img class="art" src="assets/{lead["art"]}" alt=""></div>
      <div class="story-body">
        {meta(lead)[:-6]}<span>· {lead["mins"]} min read</span></div>
        <h2>{e("content-strategy")}</h2>
        <ul class="ticks">
{"".join(f"          <li>{t}</li>{chr(10)}" for t in lead_points)}        </ul>
        <span class="read">Read the guide <span class="ico sm" data-icon="open"></span></span>
      </div>
    </a>

    <a class="card story side reveal" {a("what-is-ai-seo")}>
      <div class="thumb"><img class="art" src="assets/{P["what-is-ai-seo"]["art"]}" alt=""></div>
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
        <img class="art" src="assets/{P["seo-report-template"]["art"]}" alt="">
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
        <div class="thumb"><img class="art" src="assets/{top["art"]}" alt=""></div>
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
        <div class="thumb"><img class="art" src="assets/{ca["art"]}" alt=""></div>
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
      <div class="thumb"><img class="art" src="assets/{P["seo-for-small-business"]["art"]}" alt=""></div>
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

{archive(list(reversed(P.values())), 1, "resources.html", "/resources/", "All posts",
         skip=set(re.findall(r'href="([a-z0-9-]+)\.html" data-cat', html)))[0]}
  <p class="card empty" data-empty hidden>Nothing here yet. Check back soon.</p>

  <!-- Newsletter -->
  <section class="card news reveal" id="newsletter" data-no-tilt>
    <div class="news-copy">
      <span class="ico lg" data-icon="contact"></span>
      <div><h2>The Search Notes newsletter</h2><p class="muted">One practical SEO tip every other Tuesday. No spam, unsubscribe anytime.</p></div>
    </div>
    <div>
      <form class="newsletter" data-newsletter data-to="info@misherwebmaster.com">
        <label style="flex: 1 1 220px"><span class="sr">Email address</span><input type="email" name="email" placeholder="you@email.com" autocomplete="email" required></label>
        <button class="btn" type="submit">Subscribe</button>
      </form>
      <p class="form-note" aria-live="polite" style="margin-top: 10px"></p>
    </div>
  </section>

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
"""
    (ROOT / "resources.html").write_text(html)


# ---------- Numbered pages (Resources archive and SEO Zombie dispatches) ----------
PER_PAGE = 8


def page_href(first, base, n):
    """Link to page n of a paginated list: page 1 is the section page itself."""
    return first if n == 1 else f"{base}page/{n}/"


def pager(first, base, n, total):
    if total < 2:
        return ""
    out = ['    <nav class="pager" aria-label="Pages">\n']
    if n > 1:
        out.append(f'      <a class="chip" href="{page_href(first, base, n - 1)}#all-posts" rel="prev">← Newer</a>\n')
    for k in range(1, total + 1):
        cur = ' aria-current="page"' if k == n else ""
        out.append(f'      <a class="chip" href="{page_href(first, base, k)}#all-posts"{cur}>{k}</a>\n')
    if n < total:
        out.append(f'      <a class="chip" href="{page_href(first, base, n + 1)}#all-posts" rel="next">Older →</a>\n')
    out.append("    </nav>\n")
    return "".join(out)


def card(p, key="cat"):
    return (f'      <a class="img-story top" href="{p["slug"]}.html" data-cat="{p.get(key, p["cat"])}"><div class="thumb"><img class="art" src="assets/{p["art"]}" alt=""></div>'
            f'<div class="meta"><span class="cat">{CAT_LABEL[p["cat"]]}</span><span>{p["mins"]} min read</span></div><h3>{escape(p["h1"])}</h3></a>\n')


def archive(items, n, first, base, heading, skip=(), key="cat"):
    """One page of a paginated list, newest first. Returns (html, total pages).

    skip: slugs already shown elsewhere on the same page (the Resources
    magazine layout), left out so no post appears twice. If that leaves
    nothing, only the heading and the page links show.
    """
    total = max(1, -(-len(items) // PER_PAGE))
    chunk = [p for p in items[(n - 1) * PER_PAGE:n * PER_PAGE] if p["slug"] not in skip]
    if not chunk and total < 2:
        return "", total
    grid = ('    <div class="recent-grid">\n' + "".join(card(p, key) for p in chunk) + "    </div>\n") if chunk else ""
    head = heading if chunk else "Browse every post"
    html = (f'  <section class="card recent reveal" id="all-posts" data-no-tilt{" data-section" if chunk else ""}>\n'
            f'    <div class="recent-head"><h2>{head}</h2><span class="muted">Page {n} of {total}</span></div>\n'
            + grid + pager(first, base, n, total) + "  </section>\n")
    return html, total


def write_archive_pages(items, first, base, folder, label, eyebrow, back_label, heading, search_items=()):
    """Write pages 2..N of a list to <folder>/page/<n>/index.html."""
    import shutil
    shutil.rmtree(ROOT / folder / "page", ignore_errors=True)
    total = max(1, -(-len(items) // PER_PAGE))
    for n in range(2, total + 1):
        section, _ = archive(items, n, first, base, heading)
        html = HEAD.format(title=escape(f"{label}: page {n} of {total}"),
                           desc=escape(f"{label}, page {n} of {total}: older posts from {NAME} on SEO and content strategy."),
                           schema="", page="resources")
        html += f"""
<main class="wrap wide mag">

  <header class="card masthead reveal" data-no-tilt>
    <div class="mast-title" style="border-bottom: 0">
      <p class="eyebrow">{eyebrow} · Page {n} of {total}</p>
      <h1>{label}</h1>
    </div>
{search_box(search_items) if search_items else ""}    <div class="mast-cats chips">
      <a class="chip" href="{first}"><span class="ico sm" data-icon="back"></span>{back_label}</a>
    </div>
  </header>

{section}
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
"""
        out = ROOT / folder / "page" / str(n) / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html)
    return total


# ---------- SEO Zombie (news) page ----------
# The News chip on Resources opens this page (/resources/seo-zombie/).
# Primary keyword: "seo is dead".
NEWS_SLUG = "seo-zombie"
# Publish time for news dates in structured data (front matter carries only the day).
NEWS_TIME = "T09:00:00+05:00"
# Days when the news went out before 09:00, so no story carries a future time.
NEWS_TIME_BY_DAY = {"2026-12-26": "T00:45:00+05:00", "2026-12-27": "T05:30:00+05:00", "2026-12-28": "T01:30:00+05:00"}


def news_stamp(day):
    """2026-12-16 -> 2026-12-16T09:00:00+05:00."""
    return day + NEWS_TIME_BY_DAY.get(day, NEWS_TIME)


NEWS_PUBLISHER = {"@type": "Organization", "name": "Misher Webmaster", "url": "index.html",
                  "logo": {"@type": "ImageObject", "url": "assets/logo-spider.svg"}}
# Slugs of published news posts (from POSTS). The newest lead the page,
# 8 to a page, newest first; older ones go to /resources/seo-zombie/page/<n>/.
NEWS_POSTS = ["newsweek-openai-lawsuit", "google-algorithmic-deindexing", "google-uk-cma-indexing-appeal", "google-january-2027-core-update", "google-search-sign-in-wall", "google-december-2026-core-update", "chatgpt-business-hub-auto-publish", "google-serpapi-lawsuit", "martin-splitt-leaves-google", "gemini-helium-ai-mode", "youtube-ai-overviews-citations", "google-ftc-settlement-ai-search-opt-out", "google-discover-traffic-adapt", "google-rater-guidelines-multi-part-queries", "google-cloud-post-fewer-clicks", "chatgpt-for-marketing", "search-console-generative-ai-report", "google-ai-overviews-llms-not-great", "chatgpt-ads-policy-sensitive-topics", "google-search-console-mcp-server", "google-ai-mode-ads-intentional-discovery", "fender-agents-md-ai-shopping", "publishers-selling-ai-visibility", "chatgpt-search-ranking-memory", "google-search-console-mcp-takedown", "meta-ai-publisher-traffic-filing", "mueller-single-prompt-pages-indexing", "google-search-syndication-ai-rivals", "google-business-profile-suspensions-christmas-2026", "ai-overviews-france-click-loss-study", "linkedin-company-pages-google-drop", "google-custom-search-api-shutdown", "chatgpt-search-eu-dsa-rules"]
NEWS_BEATS = [("algorithm", "chart", "Algorithm weather",
               "Core and spam updates, ranking volatility and what Google actually confirmed."),
              ("ai", "search", "AI search",
               "AI Overviews, AI Mode, ChatGPT and Perplexity: who gets cited, and why."),
              ("tools", "tool", "Tools and data",
               "Changes in Search Console, Ahrefs, Semrush and the data you report on."),
              ("action", "target", "What to do now",
               "Every story ends with the one or two things worth doing this week.")]
NEWS_GRAVE = [
    ("Dead", "x", "Buried for good", [
        "Keyword stuffing and exact-match tricks",
        "Buying links by the hundred",
        "Thin pages made only to rank",
        "Changing the date without changing the page"]),
    ("Undead", "clock", "Still walking, losing ground", [
        "3,000 words that answer in paragraph nine",
        "Rankings as the only number you report",
        "Template pages with nothing unique on them",
        "Content written for a bot, not a reader"]),
    ("Alive", "heart", "Very much alive", [
        "Answering the whole question, fast",
        "First-hand experience, examples and original data",
        "Clean technical basics: crawlable, fast, indexable",
        "Being the source AI answers cite"]),
]
NEWS_FAQ = [
    ("Is SEO dead in 2026?",
     "No. The tactics that gamed rankings are dead, but people still search, and Google and AI tools still need pages to rank and cite. SEO has moved from chasing positions to being the most useful, most trusted answer."),
    ("Why do people keep saying SEO is dead?",
     "Every big change in search starts the same headline: mobile, voice, featured snippets, and now AI Overviews and chatbots. Each one killed some tactics. None of them killed the need to be found."),
    ("Will AI replace SEO?",
     "AI changes where answers appear, not whether they need sources. AI Overviews, ChatGPT and Perplexity pull from web pages, so the work now includes being cited in those answers as well as ranking for clicks."),
    ("What is SEO Zombie?",
     "SEO Zombie is the news section of Search Notes. It tracks algorithm updates, AI search changes and tool news, and says what each one means for your site."),
]


BEAT_LABEL = {key: label for key, _, label, _ in NEWS_BEATS}


def news_top(P):
    """The news itself, first: newest dispatch as the lead story, the next as
    the side story (the same layout as the top of Search Notes), then the rest
    in a grid. Every card carries its beat so the masthead filters work."""
    dispatches = [P[s] for s in reversed(POSTS) if s in NEWS_POSTS]
    if not dispatches:
        return ('  <p class="card empty" data-empty>The first dispatch rises soon. '
                'Subscribe below and it lands in your inbox.</p>\n')

    def when(p):
        return f'<div class="meta"><span class="cat">{BEAT_LABEL.get(p["beat"], "News")}</span><span>{p["date_label"]}</span>'

    lead = dispatches[0]
    html = (f'  <!-- Latest news -->\n  <section class="mag-lead{" solo" if len(dispatches) == 1 else ""}" data-section>\n'
            f'    <a class="card story lead reveal" href="{lead["slug"]}.html" data-cat="{lead["beat"]}">\n'
            f'      <div class="thumb"><img class="art" src="assets/{lead["art"]}" alt=""></div>\n'
            f'      <div class="story-body">\n'
            f'        {when(lead)}<span>· {lead["mins"]} min read</span></div>\n'
            f'        <h2>{escape(lead["h1"])}</h2>\n'
            f'        <p class="muted">{escape(lead["desc"])}</p>\n'
            f'        <span class="read">Read the story <span class="ico sm" data-icon="open"></span></span>\n'
            f'      </div>\n    </a>\n')
    if len(dispatches) > 1:
        side = dispatches[1]
        html += (f'\n    <a class="card story side reveal" href="{side["slug"]}.html" data-cat="{side["beat"]}">\n'
                 f'      <div class="thumb"><img class="art" src="assets/{side["art"]}" alt=""></div>\n'
                 f'      {when(side)}</div>\n'
                 f'      <h3>{escape(side["h1"])}</h3>\n'
                 f'      <p class="muted">{first_sentence(side)}</p>\n    </a>\n')
    html += "  </section>\n\n"
    html += archive(dispatches, 1, f"{NEWS_SLUG}.html", f"/resources/{NEWS_SLUG}/", "More dispatches",
                    skip={p["slug"] for p in dispatches[:2]}, key="beat")[0]
    return html


def write_news(P):
    a = lambda s: f'href="{s}.html"'
    title = "SEO is dead? Not quite. Welcome to SEO Zombie"
    desc = ("SEO is dead, or so the headlines say. SEO Zombie tracks what really died, what is still "
            "walking and what works now: algorithm updates, AI search and tool news, with what to do next.")
    data = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "SEO Zombie", "headline": title, "description": desc,
         "about": "SEO is dead", "author": {"@type": "Person", "name": NAME, "url": "about.html"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "index.html"},
            {"@type": "ListItem", "position": 2, "name": "Resources", "item": "resources.html"},
            {"@type": "ListItem", "position": 3, "name": "SEO Zombie"}]}]},
        ensure_ascii=False).replace("</", "<\\/")
    html = HEAD.format(title=escape(title), desc=escape(desc),
                       schema=f'<script type="application/ld+json">{data}</script>', page="news")
    html += f"""
<main class="wrap wide mag">

  <!-- Masthead -->
  <header class="card masthead reveal" data-no-tilt>
    <div class="mast-top">
      <span class="mast-date"><span class="ico sm" data-icon="clock"></span><span data-today>Wednesday, 16 December 2026</span></span>
      <a class="btn" href="#newsletter"><span>Subscribe</span></a>
    </div>
    <div class="mast-title">
      <p class="eyebrow">Search news · SEO is dead, long live SEO</p>
      <h1>SEO <em>Zombie</em></h1>
      <p class="muted">SEO is dead. You’ve read it every year since 1997, yet here it is, still shuffling through every search result and every AI answer. Welcome to SEO Zombie: the news desk for what really died, what refuses to stay buried and what to do about it.</p>
    </div>
{search_box(P.values())}    <div class="mast-cats chips" data-filters role="group" aria-label="Filter news">
      <a class="chip" href="resources.html"><span class="ico sm" data-icon="back"></span>Search Notes</a>
      <button class="chip" data-filter="all" aria-pressed="true">All news</button>
"""
    # Only beats that have stories get a filter (a filter that shows nothing is a dead end).
    live_beats = {P[s]["beat"] for s in NEWS_POSTS}
    for key, icon, label, _ in NEWS_BEATS:
        if key not in live_beats:
            continue
        html += f'      <button class="chip" data-filter="{key}" aria-pressed="false"><span class="ico sm" data-icon="{icon}"></span>{label}</button>\n'
    html += f"""      <a class="chip" href="authors.html"><span class="ico sm" data-icon="doc"></span>Authors</a>
    </div>
  </header>

{news_top(P)}
  <!-- Is SEO dead? -->
  <section class="card issue reveal" data-no-tilt>
    <div class="issue-cover" aria-hidden="true">
      <span class="i1">SEO</span><span class="i2">is</span><span class="i3">dead</span><span class="i4">(ish)</span>
    </div>
    <div class="issue-main">
      <p class="eyebrow">The short answer</p>
      <h2>Is SEO dead? No. The cheap tricks are.</h2>
      <p class="muted">What died is the SEO of stuffed keywords, bought links and pages written for a crawler. People still search, and Google and AI assistants still need pages to rank and to cite. The work moved from gaming positions to being the answer worth showing.</p>
      <p class="muted">That shift is what this desk follows: each update, each AI search change, and what it means for your pages.</p>
    </div>
    <div class="issue-list">
      <p class="eyebrow">Still alive: start here</p>
"""
    for s in ["what-is-ai-seo", "how-to-turn-off-ai-mode", "seo-for-small-business"]:
        html += (f'      <a class="img-story" {a(s)}><div class="thumb"><img class="art" src="assets/{P[s]["art"]}" alt=""></div>'
                 f'<div>{meta(P[s], False)}<h4>{escape(P[s]["h1"])}</h4></div></a>\n')
    html += """    </div>
  </section>

  <!-- Dead / undead / alive -->
  <section class="mag-cols">
"""
    for head, icon, sub, items in NEWS_GRAVE:
        lis = "".join(f"<li>{t}</li>" for t in items)
        html += (f'    <div class="card col reveal" data-no-tilt><h2 class="col-head">{head}</h2>'
                 f'<div class="grave-head"><span class="ico lg" data-icon="{icon}"></span><h3>{sub}</h3></div>'
                 f'<ul class="ticks">{lis}</ul></div>\n')
    html += """  </section>

  <!-- What we cover -->
  <section class="card col zombie-desk reveal" data-no-tilt>
    <h2 class="col-head">What we cover</h2>
    <div class="beats">
"""
    for _, icon, label, text in NEWS_BEATS:
        html += (f'      <div class="note-row"><span class="ico sm" data-icon="{icon}"></span>'
                 f'<div><h4>{label}</h4><p class="muted" style="font-size: 14px; margin: 4px 0 0">{text}</p></div></div>\n')
    html += """    </div>
  </section>

  <!-- FAQ -->
  <section class="card col reveal" data-no-tilt>
    <h2 class="col-head">SEO is dead: questions people ask</h2>
    <div class="faq">
"""
    for q, ans in NEWS_FAQ:
        html += f'      <details><summary>{q}<span class="plus">+</span></summary><p>{ans}</p></details>\n'
    html += f"""    </div>
  </section>

  <!-- Newsletter -->
  <section class="card news reveal" id="newsletter" data-no-tilt>
    <div class="news-copy">
      <span class="ico lg" data-icon="contact"></span>
      <div><h2>The SEO Zombie dispatch</h2><p class="muted">The search news that matters and what to do about it. No spam, unsubscribe anytime.</p></div>
    </div>
    <div>
      <form class="newsletter" data-newsletter data-to="info@misherwebmaster.com">
        <label style="flex: 1 1 220px"><span class="sr">Email address</span><input type="email" name="email" placeholder="you@email.com" autocomplete="email" required></label>
        <button class="btn" type="submit">Subscribe</button>
      </form>
      <p class="form-note" aria-live="polite" style="margin-top: 10px"></p>
    </div>
  </section>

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
"""
    (ROOT / f"{NEWS_SLUG}.html").write_text(html)


# The authors shelf (/authors/). Each author is a book: spine on the shelf,
# bio on the first page, their posts as a table of contents after it.
# A post's author comes from "author" in its brief (default: zahida-misher).
# "links" show in the author's book; "card_links" replaces them in the blog
# "Written by" box where the two should differ.
LINK_ICONS = {"linkedin.com": "linkedin", "//x.com": "xlogo", "instagram.com": "instagram"}
AUTHORS = [
    {"slug": "zahida-misher", "name": "Misher Webmaster", "niche": "SEO, content & growth", "color": "lilac",
     "role": "SEO, content and growth marketer",
     "bio": "Misher Webmaster is an SEO, content and growth marketer. She builds content systems that rank, "
            "writes copy that sounds human, and gets oddly excited about a clean keyword cluster. When she’s "
            "not optimizing pages, she’s bringing marketers and founders together for small community events "
            "and hanging out with her cats.",
     "knows": ["SEO", "Content strategy", "Growth marketing", "Keyword research"],
     "card": "SEO Content Manager at ImagineArt. I build topical authority and the content systems that keep it growing.",
     "links": [("More about Misher", "about.html"), ("LinkedIn", "https://www.linkedin.com/in/misher/"),
               ("X", "https://x.com/ZahidaMisher"), ("Instagram", "https://www.instagram.com/misherwebmaster/")],
     "card_links": [("LinkedIn", "https://www.linkedin.com/in/misher/"), ("Portfolio", "work.html"),
                    ("Writing samples", "case-writing.html"), ("X", "https://x.com/ZahidaMisher"),
                    ("Instagram", "https://www.instagram.com/misherwebmaster/")],
     "same_as": ["https://www.linkedin.com/in/misher/", "https://x.com/ZahidaMisher",
                 "https://www.instagram.com/misherwebmaster/", "https://www.loop11.com/author/zahida-misher/", "https://www.imagine.art/authors/zahida-misher"]},
    {"slug": "nauman-chaudhry", "name": "Nauman Chaudhry", "niche": "Product engineering", "color": "ink",
     "role": "Product agnostic engineer",
     "bio": "Nauman Chaudhry is a product agnostic engineer: give Nauman any product, in any field, and it gets "
            "built with whatever stack it needs. That has meant 25+ shipped products across health, education, "
            "events, retail and law, six of them Nauman’s own under Opstin Technologies, including AutoCaption "
            "Studio and Brinn. The rules: small first, working software often, and write everything down so the "
            "next developer never has to guess.",
     "knows": ["Product engineering", "Next.js", "React", "Node.js", "AI products"],
     "links": [("naumanchaudhry.me", "https://www.naumanchaudhry.me/about")],
     "card_links": [("Portfolio", "https://www.naumanchaudhry.me/about")],
     "same_as": ["https://www.naumanchaudhry.me/about"]},
    {"slug": "shayan-shahzad", "name": "Shayan Shahzad", "niche": "Organic growth & SEO", "color": "gold",
     "role": "Organic growth and SEO specialist",
     "bio": "Shayan Shahzad has spent seven years turning search engines into growth engines. The way Shayan "
            "sees it, SEO today is less about keywords and more about how people and algorithms think, and the "
            "work sits where the two meet: content that blends creativity, data and AI, built to be found on "
            "Google and in LLM answers alike. Based in Karachi, with a habit of asking LinkedIn the questions "
            "everyone else is quietly thinking.",
     "knows": ["SEO", "Organic growth", "Content writing", "AI search"],
     "links": [("LinkedIn", "https://www.linkedin.com/in/shayan-shahzad1/"),
               ("clautomate.com", "https://clautomate.com/")],
     "same_as": ["https://www.linkedin.com/in/shayan-shahzad1/"]},
    {"slug": "jazib-ali", "name": "Jazib Ali", "niche": "Creative tech & VFX", "color": "amber",
     "role": "Creative technologist and director",
     "bio": "Jazib Ali is a self-taught creative technologist and director from Karachi who builds moving images, "
            "live environments and the systems behind them, from the first idea to the final frame. The work runs "
            "from music films and projection mapping to realtime visuals, 3D and VFX, including stage visuals for "
            "Coachella 2025. Half art, half engineering: build the setup, then perform it.",
     "knows": ["VFX", "Motion design", "Realtime visuals", "Projection mapping", "Generative pipelines"],
     "links": [("jazibali360.com", "https://jazibali360.com/")],
     "card_links": [("Portfolio", "https://jazibali360.com/")], "same_as": ["https://jazibali360.com/"]},
    {"slug": "iqra-asghar", "name": "Iqra Asghar", "niche": "Tips, client work & news", "color": "rose",
     "role": "Content writer and freelance SEO copywriter",
     "bio": "Iqra Asghar has written for clients since 2020: six years of freelance web content and SEO copy "
            "on Upwork and Fiverr, plus in-house roles at SEOHUB.PK and 10X Digital, where Iqra went from "
            "content writer to project coordinator, running the briefs and weekly syncs that kept work shipping. "
            "On Search Notes, that means quick tips, how SEO really runs with clients, and SEO Zombie news. "
            "Based in Karachi.",
     "knows": ["SEO copywriting", "Web content writing", "Freelance SEO", "Client work", "Search news"],
     "card": "Iqra Asghar has written web content and SEO copy for clients since 2020, and writes the quick "
             "tips, client-work pieces and SEO Zombie news on Search Notes.",
     "links": [("LinkedIn", "https://www.linkedin.com/in/iqra-asghar-b85168180/"),
               ("Portfolio", "https://idotadoth.wordpress.com/")],
     "same_as": ["https://www.linkedin.com/in/iqra-asghar-b85168180/", "https://idotadoth.wordpress.com/"]},
]
BOOK_ROWS = 6  # contents entries per page


def write_authors(P):
    title = "Authors: the people behind Search Notes and SEO Zombie"
    desc = ("Meet the authors of Search Notes and SEO Zombie: SEO, content, growth, product engineering and "
            "creative technology. Pick a book off the shelf to read their bio and everything they’ve written.")
    posts = list(reversed(list(P.values())))  # newest first
    people = []
    for au in AUTHORS:
        au["posts"] = [p for p in posts if p["author"] == au["slug"]]
        pid = OWNER_ID if au["slug"] == "zahida-misher" else f"#{au['slug']}"
        people.append({"@type": "Person", "@id": pid, "name": au["name"], "jobTitle": au["role"],
                       "description": au["bio"], "image": f"assets/authors/{au['slug']}.jpg",
                       "knowsAbout": au["knows"], **({"sameAs": au["same_as"]} if au["same_as"] else {})})
    data = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Authors", "headline": title, "description": desc,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "item": person} for i, person in enumerate(people)]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "index.html"},
            {"@type": "ListItem", "position": 2, "name": "Resources", "item": "resources.html"},
            {"@type": "ListItem", "position": 3, "name": "Authors"}]}]},
        ensure_ascii=False).replace("</", "<\\/")
    html = HEAD.format(title=escape(title), desc=escape(desc),
                       schema=f'<script type="application/ld+json">{data}</script>', page="authors")
    html += """
<main class="wrap wide mag">

  <!-- Masthead -->
  <header class="card masthead reveal" data-no-tilt>
    <div class="mast-title">
      <p class="eyebrow">Resources · Who writes this</p>
      <h1>The <em>Authors</em></h1>
      <p class="muted">Every guide, note and dispatch on this site has a person behind it. Pick a book off the shelf to read who they are and everything they’ve written.</p>
    </div>
    <div class="mast-cats chips">
      <a class="chip" href="resources.html"><span class="ico sm" data-icon="back"></span>Search Notes</a>
      <a class="chip" href="seo-zombie.html"><span class="ico sm" data-icon="clock"></span>SEO Zombie</a>
    </div>
  </header>

  <!-- The shelf -->
  <section class="card shelf-card reveal" data-no-tilt aria-label="Bookshelf of authors">
    <div class="shelf" data-shelf>
      <span class="bookend" aria-hidden="true"></span>
"""
    heights = [404, 436, 416, 372, 420]
    for i, au in enumerate(AUTHORS):
        n = len(au["posts"])
        count = f"{n} {'story' if n == 1 else 'stories'}" if n else "Chapter one soon"
        html += (f'      <a class="spine c-{au["color"]}" href="#{au["slug"]}" data-book="{au["slug"]}" '
                 f'style="--h: {heights[i % len(heights)]}px" aria-label="Open {escape(au["name"])}’s book: {escape(au["niche"])}">\n'
                 f'        <span class="sp-band" aria-hidden="true"></span>\n'
                 f'        <span class="sp-text"><span class="sp-name">{escape(au["name"])}</span>'
                 f'<span class="sp-niche">{escape(au["niche"])}</span></span>\n'
                 f'        <span class="sp-count">{count}</span>\n'
                 f'        <span class="sp-tip" aria-hidden="true"><b>{escape(au["niche"])}</b>{escape(au["name"])}'
                 f'<i>{count} · Open the book</i></span>\n'
                 f'      </a>\n')
    html += """      <a class="spine pub c-orchid" href="resources.html" style="--h: 352px">
        <span class="sp-band" aria-hidden="true"></span><span class="sp-text"><span class="sp-name">Search Notes</span><span class="sp-niche">Guides, tools, notes</span></span>
      </a>
      <a class="spine pub c-dark" href="seo-zombie.html" style="--h: 330px">
        <span class="sp-band" aria-hidden="true"></span><span class="sp-text"><span class="sp-name">SEO Zombie</span><span class="sp-niche">The news desk</span></span>
      </a>
      <span class="plant" aria-hidden="true"><i></i><i></i><i></i><b></b></span>
    </div>
    <div class="plank" aria-hidden="true"></div>
    <p class="shelf-hint muted">Click a book to open it</p>
  </section>

  <!-- Every author's posts as plain links: readable without opening a book, and crawlable.
       Without JS every panel shows; authors.js turns the row of people into tabs. -->
  <section class="card author-index reveal" data-no-tilt aria-labelledby="by-author" data-author-index>
    <h2 class="col-head" id="by-author">Everything they’ve written</h2>
    <div class="ai-tabs" role="tablist" aria-label="Pick an author" hidden>
"""
    for i, au in enumerate(AUTHORS):
        n = len(au["posts"])
        tabindex = "" if i == 0 else ' tabindex="-1"'
        html += (f'      <button class="ai-tab" type="button" role="tab" id="ai-tab-{au["slug"]}" '
                 f'aria-controls="ai-panel-{au["slug"]}" aria-selected="{"true" if i == 0 else "false"}"'
                 f'{tabindex}>'
                 f'<img src="assets/authors/{au["slug"]}.jpg" alt="" width="44" height="44" loading="lazy">'
                 f'<span><strong>{escape(au["name"].split()[0])}<span class="ai-last"> {escape(" ".join(au["name"].split()[1:]))}</span></strong>'
                 f'<span class="ai-count">{n if n else "New"}{"" if not n else (" story" if n == 1 else " stories")}</span></span></button>\n')
    html += """    </div>
"""
    for au in AUTHORS:
        n = len(au["posts"])
        first = escape(au["name"].split()[0])
        rows = "".join(f'          <li><a href="{p["slug"]}.html"><span class="meta"><span class="cat">{CAT_LABEL[p["cat"]]}</span>'
                       f'<span>{p["date_label"]}</span></span><span class="ai-title">{escape(p["h1"])}</span></a></li>\n'
                       for p in au["posts"])
        more = (f'        <button class="ai-more" type="button" data-ai-more hidden>Show all {n} stories</button>\n'
                if n > AI_PREVIEW else "")
        body = (f'        <ul class="ai-list">\n{rows}        </ul>\n{more}' if n else
                f'        <div class="ai-empty"><p class="ai-empty-title">Chapter one is being written</p>'
                f'<p class="muted">{first}’s first pieces for Search Notes and SEO Zombie are on the way. '
                f'Open the book to meet {first} in the meantime.</p></div>\n')
        html += (f'      <div class="ai-panel" id="ai-panel-{au["slug"]}" role="tabpanel" aria-labelledby="ai-tab-{au["slug"]}">\n'
                 f'        <div class="ai-head">'
                 f'<img src="assets/authors/{au["slug"]}.jpg" alt="" width="64" height="64" loading="lazy">'
                 f'<span class="ai-who"><strong>{escape(au["name"])}</strong><span class="muted">{escape(au["niche"])} · '
                 f'{n} {"story" if n == 1 else "stories"}</span></span>'
                 f'<a class="ai-book" href="#{au["slug"]}" data-open-book="{au["slug"]}">Open {first}’s book →</a></div>\n'
                 + body + '      </div>\n')
    html += """  </section>

  <!-- Book pages: read by authors.js, and the plain-HTML version of each book. -->
  <div class="book-src" hidden>
"""
    for au in AUTHORS:
        links = " ".join(f'<a href="{u}"{"" if u.endswith(".html") else " rel=\"noopener\""}>{escape(t)} ↗</a>'
                         for t, u in au["links"])
        pages = [f"""      <section class="pg pg-bio">
        <img src="assets/authors/{au["slug"]}.jpg" alt="{escape(au["name"])}" width="640" height="640" loading="lazy">
        <p class="pg-eyebrow">{escape(au["niche"])}</p>
        <h2>{escape(au["name"])}</h2>
        <p>{escape(au["bio"])}</p>
        <p class="pg-links">{links}</p>
      </section>
"""]
        items = au["posts"]
        chunks = [items[i:i + BOOK_ROWS] for i in range(0, len(items), BOOK_ROWS)]
        for ci, chunk in enumerate(chunks):
            rows = "".join(
                f'<li><a href="{p["slug"]}.html"><span class="toc-meta">{CAT_LABEL[p["cat"]]} · {p["date_label"]}</span>'
                f'<span class="toc-title">{escape(p["h1"])}</span></a></li>' for p in chunk)
            head = (f'<p class="pg-eyebrow">Contents</p><h3>{len(items)} {"story" if len(items) == 1 else "stories"} '
                    f'by {escape(au["name"].split()[0])}</h3>' if ci == 0 else
                    f'<p class="pg-eyebrow">Contents, continued</p>')
            pages.append(f'      <section class="pg pg-toc">{head}<ol start="{ci * BOOK_ROWS + 1}">{rows}</ol></section>\n')
        if not items:
            pages.append(f"""      <section class="pg pg-soon">
        <p class="pg-eyebrow">Contents</p>
        <h3>Chapter one is being written</h3>
        <p>{escape(au["name"].split()[0])}’s first pieces for Search Notes and SEO Zombie are on the way. Until then, the shelf has plenty to read.</p>
        <p class="pg-links"><a href="resources.html">Read Search Notes →</a> <a href="seo-zombie.html">Read SEO Zombie →</a></p>
      </section>
""")
        elif len(pages) % 2:
            pages.append("""      <section class="pg pg-end">
        <p class="pg-eyebrow">The end, for now</p>
        <h3>More chapters every week</h3>
        <p class="pg-links"><a href="resources.html">All of Search Notes →</a> <a href="seo-zombie.html">The latest news →</a></p>
      </section>
""")
        html += (f'    <article class="book" id="{au["slug"]}" data-author="{au["slug"]}" data-color="{au["color"]}" '
                 f'data-name="{escape(au["name"])}" data-niche="{escape(au["niche"])}">\n' + "".join(pages) + "    </article>\n")
    html += f"""  </div>

  <footer class="footer">
    <p>© <span data-year></span> {NAME}</p>
    <nav class="socials" aria-label="Misher Webmaster on social media">
      <a class="ico sm hover-self" href="https://www.linkedin.com/in/misher/" rel="me noopener" target="_blank" aria-label="LinkedIn" data-icon="linkedin"></a>
      <a class="ico sm hover-self" href="https://x.com/ZahidaMisher" rel="me noopener" target="_blank" aria-label="X" data-icon="xlogo"></a>
      <a class="ico sm hover-self" href="https://www.instagram.com/misherwebmaster/" rel="me noopener" target="_blank" aria-label="Instagram" data-icon="instagram"></a>
    </nav>
  </footer>
</main>

<!-- The reading room: the opened book lives here -->
<div class="reader" data-reader hidden role="dialog" aria-modal="true" aria-label="Author book">
  <button class="reader-close btn" type="button" data-close aria-label="Close the book"><span>Close</span></button>
  <div class="book3d" data-book3d>
    <div class="b-spine" data-spine></div>
    <div class="b-page b-left" data-left></div>
    <div class="b-page b-right" data-right></div>
    <div class="b-leaf b-cover" data-cover><div class="b-face b-front" data-cover-front></div><div class="b-face b-back b-page" data-cover-back></div></div>
  </div>
  <div class="reader-nav">
    <button class="btn" type="button" data-prev aria-label="Previous page"><span>← Back</span></button>
    <span class="reader-folio" data-folio aria-live="polite"></span>
    <button class="btn" type="button" data-next aria-label="Next page"><span>Next →</span></button>
  </div>
</div>

<script src="app.js?v=9"></script>
<script src="authors.js?v=4"></script>
</body>
</html>
"""
    (ROOT / "authors.html").write_text(html)


def main():
    posts = [load(s) for s in POSTS]
    live = set(POSTS)
    for p in posts:
        write_post(p, posts, live)
    write_resources({p["slug"]: p for p in posts})
    write_news({p["slug"]: p for p in posts})
    write_authors({p["slug"]: p for p in posts})
    pages = write_archive_pages(list(reversed(posts)), "resources.html", "/resources/", "resources",
                                "Search Notes", "Resources", "Search Notes home", "All posts", posts)
    write_archive_pages([p for p in reversed(posts) if p["slug"] in NEWS_POSTS], f"{NEWS_SLUG}.html",
                        f"/resources/{NEWS_SLUG}/", f"resources/{NEWS_SLUG}", "SEO Zombie",
                        "Search news", "SEO Zombie home", "All dispatches", posts)
    print(f"{len(posts)} posts + resources.html ({pages} pages) + {NEWS_SLUG}.html written")


if __name__ == "__main__":
    main()

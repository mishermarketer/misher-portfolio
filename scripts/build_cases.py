"""Build the long-form case study pages and their cover art.

    python3 scripts/build_cases.py

Figures come from Ahrefs Site Explorer (pulled 15 Dec 2026), Google Search
Console exports, and the project files behind each engagement.
"""
from case_lib import page, line_chart, bar_chart, tree, fig

ORDER = [
    ("case-imagineart.html", "ImagineArt: 5.7× growth"),
    ("case-imagineart-recovery.html", "Manual action recovery"),
    ("case-downtown-dental.html", "Downtown Dental"),
    ("case-imagineart-programmatic.html", "Programmatic SEO"),
    ("case-vios.html", "ViOS Coworking"),
    ("case-chatly.html", "Chatly"),
    ("case-seo-teardowns.html", "22 SEO teardowns"),
    ("case-writing.html", "Selected writing"),
]


def nav(slug):
    i = [s for s, _ in ORDER].index(slug + ".html")
    prev = ORDER[i - 1] if i > 0 else ("work.html", "All work")
    nxt = ORDER[i + 1] if i + 1 < len(ORDER) else ("contact.html", "Start a project")
    return dict(prev=prev, next=nxt)


# ------------------------------------------------------------------ art
M = 1000
line_chart("ia-traffic.svg",
           caption="imagine.art organic traffic · Jan 2025 – Jan 2026",
           big="1.55M", unit="visits / mo", badge="5.7×",
           side=[("Top-3 keywords", "2,714"), ("Domain rating", "75")],
           points=[("Jan", 268*M, "270K"), ("Feb", 553*M), ("Mar", 639*M), ("Apr", 787*M), ("May", 851*M),
                   ("Jun", 803*M), ("Jul", 919*M), ("Aug", 561*M), ("Sep", 950*M), ("Oct", 659*M),
                   ("Nov", 877*M), ("Dec", 1309*M), ("Jan", 1550*M, "1.55M")],
           ymax=1800*M, labels=[0, 8, 12])

line_chart("ia-recovery.svg",
           caption="imagine.art organic traffic · Jan – Dec 2026",
           big="~300K", unit="visits / mo, holding", badge="Stable",
           side=[("Top-3 keywords", "2,080"), ("Domain rating", "75")],
           points=[("Jan", 1550*M, "1.55M"), ("Feb", 1527*M), ("Mar", 1363*M), ("Apr", 1267*M), ("May", 804*M),
                   ("Jun", 811*M), ("Jul", 813*M), ("Aug", 656*M), ("Sep", 321*M, "321K"), ("Oct", 294*M),
                   ("Nov", 306*M), ("Dec", 304*M, "304K")],
           ymax=1800*M, labels=[0, 8, 11])

bar_chart("ia-pseo-ranks.svg",
          caption="Image Studio rank tracker · July 2025",
          big="134", unit="tool pages tracked",
          side=[("In the top 10", "60"), ("In the top 3", "31")],
          bars=[("Top 3", 31, "31"), ("#4–10", 29, "29"), ("#11–20", 22, "22"), ("#21+", 52, "52")])

line_chart("vios-traffic.svg",
           caption="vios.gr organic traffic · Jan – Nov 2026",
           big="403", unit="visits in Oct", badge="+39%",
           side=[("Top-3 keywords", "14"), ("Articles", "16")],
           points=[("Jan", 261), ("Feb", 295), ("Mar", 344), ("Apr", 313), ("May", 283), ("Jun", 312),
                   ("Jul", 297), ("Aug", 303, "Audit"), ("Sep", 289), ("Oct", 403, "403"), ("Nov", 350)],
           ymax=450, labels=[7, 9, 10])

tree("chatly-architecture.svg",
     caption="chatlyai.app · site architecture plan, 2025",
     title="One template per category",
     root="chatlyai.app",
     branches=[("Model pages", "10"), ("AI tools", "100"), ("AI image", "56"),
               ("Name generators", "500"), ("Translator pairs", "380"), ("Model blogs", "96")])

bar_chart("teardowns-dr.svg",
          caption="22 page-one winners by domain rating",
          big="10 of 22", unit="rank with DR under 15",
          side=[("SERPs pulled", "220"), ("Industries", "11")],
          bars=[("DR 0–5", 6, "6 sites"), ("DR 5–15", 4, "4 sites"), ("DR 15–30", 8, "8 sites"), ("DR 30–60", 4, "4 sites")],
          colors=["#FF8552", "#FFB48E", "#D3AED3", "#860E4E"])

tree("writing-map.svg",
     caption="Published writing · 2022 – 2026",
     title="Eleven pieces, six industries",
     root="Selected writing",
     branches=[("AI & creative tech", "3"), ("Logistics & GPS", "4"), ("Lifestyle", "1"),
               ("Education", "1"), ("Finance", "1"), ("Data & BI", "1")])

# ------------------------------------------------------------------ ImagineArt growth
page("case-imagineart", **nav("case-imagineart"),
     title="ImagineArt: 270K to 1.55M organic visits a month — Case study",
     desc="How content systems, model pages and a weekly audit rhythm helped grow imagine.art from about 270K to 1.55M organic visits a month in a year, with 5.25M clicks from Google.",
     eyebrow="Case study · AI creative platform · In-house",
     h1="ImagineArt",
     intro="Imagine trying to rank an AI image generator in 2025, when every week brings a shiny new model, three new competitors and a Google update with opinions. That was the job. Instead of chasing each headline, we built a content machine that could keep up: pages for every model the day it launched, writing rules nobody could skip, and a Friday ritual for nudging page-two pages onto page one. Twelve months later imagine.art was pulling <em>1.55 million</em> organic visits a month, up from 270K.",
     facts=[("Company", "ImagineArt (Vyro AI)"), ("My role", "SEO Content Manager"), ("Timeline", "Jan 2025 – present")],
     tags=["Content systems", "Model pages", "SEO strategy", "AI workflows"],
     cover="assets/ia-traffic.svg",
     cover_alt="imagine.art organic traffic rising from about 270K in January 2025 to 1.55M in January 2026",
     stats=[("5.7×", "organic traffic, 270K → 1.55M visits a month"),
            ("5.25M", "clicks from Google in 12 months"),
            ("209M", "search impressions in the same year"),
            ("$333K", "monthly traffic value at the peak")],
     bullets=["<strong>#1 to #3 for “ai image generator”</strong> across Google markets, a head term worth 350K+ searches a month in the US alone.",
              "<strong>“ai video generator” at an average position of 5.2</strong>, with 116K clicks in six months from one query.",
              "<strong>2,714 keywords in the top three</strong> at the January 2026 peak, out of 25,790 ranking.",
              "<strong>Three Claude skills and a GSC-to-Claude pipeline</strong>, so writers ship on-brand, on-strategy pages faster.",
              "<strong>A copy-first SOP</strong>: designers now build feature pages around approved SEO copy, not the other way round."],
     toc=[("start", "Where we started"), ("problem", "The real problem"), ("own", "What I own"),
          ("systems", "The systems"), ("results", "The results"), ("honest", "The honest part")],
     body=f"""
      <h2 id="start">Where we started</h2>
      <p class="lede">ImagineArt is an AI creative platform for images, video and design, up against the biggest names in AI for searches like “ai image generator” and “ai video generator”. When I joined in January 2025, the site had good bones and a strong domain, and it was pulling about 270K organic visits a month.</p>
      <p>The opportunity was huge, and so was the noise. New image and video models landed almost every week, and each one came with its own wave of searches that lasted a few weeks. Competitors were shipping pages just as fast. The team needed a way to publish quickly <em>without</em> letting quality slide, and a way to decide what deserved attention first.</p>

      <div class="table-wrap">
        <table>
          <thead><tr><th>Metric (Ahrefs)</th><th>Jan 2025</th><th>Jan 2026</th><th>Change</th></tr></thead>
          <tbody>
            <tr><td>Organic traffic</td><td>~268K / mo</td><td>~1.55M / mo</td><td>5.7×</td></tr>
            <tr><td>Traffic value</td><td>$73K / mo</td><td>$317K / mo</td><td>4.3×</td></tr>
            <tr><td>Keywords in the top 3</td><td>—</td><td>2,714</td><td></td></tr>
            <tr><td>Domain rating</td><td>—</td><td>75</td><td></td></tr>
          </tbody>
        </table>
      </div>

      <h2 id="problem">The real problem: speed without sloppiness</h2>
      <p>Writing pages was never the bottleneck. Writing the <em>right</em> pages, consistently, with a team, while the product changed underneath us, was.</p>
      <div class="callout"><span class="ico" data-icon="idea"></span><p><strong>Every new model is a two-week window.</strong> If the page isn’t live, indexed and linked by the time searches spike, the traffic goes to whoever was faster.</p></div>
      <ul>
        <li><strong>Pages built design-first.</strong> Feature pages were designed, then copy was squeezed in, so headings and sections rarely matched how people search.</li>
        <li><strong>No shared playbook.</strong> Each writer had their own idea of what “SEO-ready” meant.</li>
        <li><strong>Too many priorities.</strong> Image tools, video tools, models and blogs all competed for the same writers.</li>
      </ul>

      <h2 id="own">What I own</h2>
      <p>My remit covers SEO content for image, video and AI model pages, plus the blog clusters that support them. In practice that means:</p>
      <ul class="checklist">
        <li><strong>Model pages and their clusters.</strong> A landing page for each image and video model, with blog clusters that feed it, including asset-generation topics.</li>
        <li><strong>Model backlinking and guest posts</strong>, with accepted pitches at Analytics Vidhya, Loop11 and Muzli’s Medium publication.</li>
        <li><strong>A programmatic SEO rebuild</strong> across image tools, video tools, models and blogs, aimed at high-volume keywords with KD 0–30. <a href="case-imagineart-programmatic.html">That story has its own case study.</a></li>
        <li><strong>A 360° diagnostic for “ai video generator”</strong> covering SEO, social share of voice, Reddit sentiment, GEO and product, to win back #1.</li>
      </ul>

      <h2 id="systems">The systems behind the growth</h2>
      <p>The thing I’m proudest of isn’t a single page. It’s the set of systems that let a whole team publish good pages on repeat.</p>
      <ol class="cs-timeline">
        <li><span>Strategy</span><div><strong>Two streams, one rhythm.</strong> “Quick Wins” for pages already close to page one, and a “North Star” stream for the big head terms. Weekly content targets for each, and <strong>Friday audit sprints</strong> on every page ranking 10–30.</div></li>
        <li><span>Copy first</span><div><strong>A copy-first SOP.</strong> Designers receive approved SEO copy before they build a feature page, so structure follows search intent instead of fighting it.</div></li>
        <li><span>AI skills</span><div><strong>Three Claude skills</strong> for writing image pages, writing video pages and interlinking, plus a <strong>GSC-to-Claude pipeline</strong> that brings live Search Console data into every brief.</div></li>
        <li><span>Links</span><div><strong>A guest-post tracker</strong> with 84 sites vetted in Ahrefs across five niches, so outreach starts from a shortlist instead of a cold search.</div></li>
        <li><span>KPIs</span><div><strong>The department KPI page</strong>, tracking organic revenue, signups and qualified B2B leads, so SEO is measured on outcomes, not rankings alone.</div></li>
      </ol>
      <blockquote>A good page is a one-off. A good system gives you a hundred of them.</blockquote>

      <h2 id="results">The results</h2>
      <p>Between January 2025 and January 2026, Ahrefs estimates imagine.art’s organic traffic grew from about <strong>268K to 1.55M visits a month</strong>. Search Console tells the same story from Google’s side: <strong>5.25M clicks and 209M impressions</strong> in the twelve months to January 2026, with clicks accelerating hard from late August.</p>
{fig("assets/gsc-imagine-12m.png", "Google Search Console: 5.25M clicks and 209M impressions over 12 months, average position 9.6", "Google Search Console, 12 months to January 2026: 5.25M clicks, 209M impressions. The top queries were “ai image generator”, “hailuo ai” and “pixverse ai”, the last two both model pages.", shot=True)}
      <p>The head terms moved too. Over six months, the AI video generator query alone brought in <strong>116K clicks at an average position of 5.2</strong>, and the AI image generator page earned <strong>218K clicks from 7.3M impressions</strong>.</p>
{fig("assets/gsc-ai-video-generator.png", "Search Console for the query ai video generator: 116K clicks, 1.78M impressions, 6.5% CTR, average position 5.2", "“ai video generator”, six months to January 2026: 116K clicks, 6.5% CTR, average position 5.2. Note the step change in August.", shot=True)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Keyword (Ahrefs, Dec 2026)</th><th>Searches / mo</th><th>Position</th></tr></thead>
          <tbody>
            <tr><td>ai image generator (US)</td><td>352,000</td><td>#3</td></tr>
            <tr><td>ai image generator (other markets)</td><td>65K–94K each</td><td>#1</td></tr>
            <tr><td>free ai image generator</td><td>15,000</td><td>#1</td></tr>
            <tr><td>image generator ai</td><td>71,000</td><td>#3</td></tr>
            <tr><td>ai art generator</td><td>5,100</td><td>#2</td></tr>
          </tbody>
        </table>
      </div>
      <p class="muted" style="font-size: 14px">Growth like this is always a team result, with product, design, engineering and other writers in it. The scope above is the part I own.</p>

      <h2 id="honest">The honest part</h2>
      <p>In 2026, Google issued a manual action against imagine.art for thin content and cloaking, and traffic fell from about 1.5M to about 300K a month. The same systems that powered the growth now power the clean-up, and I’m leading the content side of it.</p>
      <div class="callout"><span class="ico" data-icon="star"></span><p><strong>Read the recovery story:</strong> <a href="case-imagineart-recovery.html">how we’re rewriting the flagged pages, one by one</a>, and why traffic has held steady since September.</p></div>
""",
     cta_title="Need a content machine, not just content?",
     cta_text="If your team ships fast but your pages don’t rank, the fix is usually a system, not more writers. I’ll show you where yours is leaking.",
     glance=[("Industry", "AI image &amp; video"), ("Team", "In-house, multi-writer"), ("Peak traffic", "1.55M / mo"),
             ("GSC, 12 months", "5.25M clicks"), ("Domain rating", "75")],
     tools=["Ahrefs", "Search Console", "Mixpanel", "Claude skills", "Notion"],
     promo_title="Scaling a product site?",
     promo_text="I’ll audit your page types and tell you which ones should be a template, a cluster or cut.",
     promo_btn="Book a content audit")

# ------------------------------------------------------------------ Recovery
page("case-imagineart-recovery", **nav("case-imagineart-recovery"),
     title="ImagineArt: recovering from a Google manual action — Case study",
     desc="How I’m leading the content side of imagine.art’s recovery from a Google manual action for thin content and cloaking: page-by-page rewrites, a model-live check and a publishing pause.",
     eyebrow="Case study · Recovery · In progress",
     h1="Manual action recovery",
     intro="Nobody puts “the day Google penalised us” on a highlight reel, which is exactly why this one matters. In 2026, imagine.art got a manual action for thin content and cloaking, and traffic slid from 1.5 million a month to about 300K. No panic-deleting, no magic disavow. We paused, audited, and started rewriting the flagged pages one by one, with real copy about real features. Traffic stopped falling in September and has <em>held steady</em> ever since.",
     facts=[("Company", "ImagineArt (Vyro AI)"), ("My role", "Content lead on the recovery"), ("Status", "Reconsideration filed 6 Oct 2026")],
     tags=["Manual action", "Content quality", "Technical clean-up", "Process"],
     cover="assets/ia-recovery.svg",
     cover_alt="imagine.art organic traffic falling from 1.55M in January 2026 to about 300K in September, then holding flat to December",
     stats=[("~300K", "visits a month, steady since September"),
            ("2,080", "keywords still in the top 3"),
            ("0", "new pages shipped during the audit sprint"),
            ("6 Oct", "reconsideration request filed")],
     bullets=["<strong>The slide stopped.</strong> Traffic has held between about 294K and 321K a month from September to December.",
              "<strong>Flagged pages rewritten in place</strong> with human copy tied to features that actually exist, including 3D Figurines (Nano Banana), 3D Invitation Video Maker and Add Text to Video.",
              "<strong>A model-live check before publishing</strong>, so no page ever promises a model the product doesn’t serve.",
              "<strong>Keyword stuffing and unverifiable claims removed</strong>, replaced with credible external stats.",
              "<strong>The head term held on</strong>: “ai image generator” is still #1–3 in Google markets worldwide."],
     toc=[("what", "What happened"), ("why", "Why Google acted"), ("fix", "The fix"), ("where", "Where it stands"), ("lessons", "What I’d tell any team")],
     body=f"""
      <h2 id="what">What happened</h2>
      <p class="lede">After a year of fast growth, imagine.art received a Google manual action for <strong>thin content and cloaking</strong>. Organic traffic fell from a peak of about 1.55M visits a month in January 2026 to around 300K by September.</p>
      <p>A manual action is different from an algorithm update. A person at Google has looked at the site and decided some of it breaks the spam policies. You can’t wait it out. You fix what they flagged, document it, and ask them to look again.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Ahrefs, imagine.art</th><th>Jan 2026</th><th>Dec 2026</th></tr></thead>
          <tbody>
            <tr><td>Organic traffic</td><td>~1.55M / mo</td><td>~304K / mo</td></tr>
            <tr><td>Keywords ranking</td><td>25,790</td><td>5,064</td></tr>
            <tr><td>Keywords in the top 3</td><td>2,714</td><td>2,080</td></tr>
            <tr><td>Domain rating</td><td>75</td><td>75</td></tr>
          </tbody>
        </table>
      </div>
      <p>The numbers say something useful. The site lost most of its <em>long tail</em>, falling from 25,790 ranking keywords to 5,064, but kept most of its top-three positions. The core pages were still trusted. The problem was everything built around them.</p>

      <h2 id="why">Why Google acted</h2>
      <div class="callout"><span class="ico" data-icon="idea"></span><p><strong>Speed had outrun substance.</strong> Some feature pages were thin or AI-generated, promised models that weren’t live, or showed search engines something different from what users got.</p></div>
      <ul>
        <li><strong>Thin, templated pages</strong> that said very little beyond the keyword.</li>
        <li><strong>Keyword stuffing and big claims</strong> with nothing to back them up.</li>
        <li><strong>Pages for models that weren’t available</strong>, which reads as bait and switch.</li>
        <li><strong>Unnatural internal links</strong> and a backlink profile that needed a disavow for known spam networks.</li>
      </ul>

      <h2 id="fix">The fix, page by page</h2>
      <ol class="cs-timeline">
        <li><span>Jun–Jul</span><div><strong>Stop the bleeding.</strong> We paused new publishing for an audit sprint, so the team fixed existing pages instead of adding to the pile.</div></li>
        <li><span>Rewrite</span><div><strong>Human copy tied to real features.</strong> Flagged pages were rewritten in place, not deleted, starting with 3D Figurines (Nano Banana), 3D Invitation Video Maker and Add Text to Video.</div></li>
        <li><span>Verify</span><div><strong>A model-live check.</strong> Before any page goes out, someone confirms every model it mentions is actually live in the product.</div></li>
        <li><span>Clean up</span><div><strong>Claims and links.</strong> Keyword stuffing and unverifiable claims came out and credible external stats went in. Internal links were rebuilt to read naturally, and the disavow file now covers the known spam-network domains.</div></li>
        <li><span>6 Oct</span><div><strong>Reconsideration request filed</strong>, documenting every change. It is still under review.</div></li>
      </ol>
      <blockquote>The fastest way out of a manual action is the slowest-looking one: fix the page, then the next page, then the next.</blockquote>

      <h2 id="where">Where it stands</h2>
      <p>Since September, organic traffic has stayed between about 294K and 321K a month while the rewrites ship. In recovery, flat is good news. The fall has stopped, the top pages are holding, and the site is ready for Google’s second look.</p>
{fig("assets/ia-recovery.svg", "Organic traffic chart for 2026 showing the decline and the flat line from September", "Ahrefs estimate, Jan–Dec 2026. The fall stops in September, and traffic has held near 300K since.")}
      <p class="muted" style="font-size: 14px">This is an active recovery. I’ll update this page when Google responds to the reconsideration request.</p>

      <h2 id="lessons">What I’d tell any team</h2>
      <ul class="checklist">
        <li><strong>Audit before you publish more.</strong> New pages on a flagged site just add to what the reviewer has to read.</li>
        <li><strong>Rewrite, don’t delete.</strong> Pages with history and links are worth saving. Make them deserve their rankings.</li>
        <li><strong>Only promise what the product does.</strong> A five-minute check before publishing beats a five-month recovery.</li>
        <li><strong>Build quality into the system.</strong> Our checklist, skills and copy-first SOP now carry these rules, so the same mistake can’t ship twice.</li>
      </ul>
""",
     cta_title="Hit by a manual action or a core update?",
     cta_text="It feels like the end of the world. It isn’t. With a calm audit and a clear list of fixes, you can stop the slide and start rebuilding trust with Google.",
     cta_btn="Get a recovery plan",
     glance=[("Penalty", "Manual action: thin content, cloaking"), ("Traffic hit", "~1.5M → ~300K / mo"), ("Since Sep", "Holding steady"),
             ("Approach", "Rewrite in place"), ("Status", "Under review")],
     tools=["Search Console", "Ahrefs", "Disavow", "Content QA"],
     promo_title="Traffic just fell off a cliff?",
     promo_text="I’ll tell you whether it’s a penalty, an update or a technical issue, and what to fix first.",
     promo_btn="Get a second opinion",
     promo_icons=("search", "doc", "chart"))

# ------------------------------------------------------------------ Programmatic SEO
page("case-imagineart-programmatic", **nav("case-imagineart-programmatic"),
     title="ImagineArt Image Studio: programmatic SEO for 134 tool pages — Case study",
     desc="How a template, a 30-rule writing checklist and a KD-first keyword plan put 31 of 134 ImagineArt Image Studio tool pages in Google’s top three.",
     eyebrow="Case study · Programmatic SEO · ImagineArt",
     h1="Programmatic SEO for Image Studio",
     intro="Here’s a fun fact: nobody searches for “Image Studio”. They search for “football logo”, “pink aesthetic wallpaper” and “ai anime generator”, thousands of tiny, specific wishes. So instead of one big page fighting giants for impossible keywords, we built a page for every wish we could actually grant. One template, a 30-rule writing checklist and a hit list of low-difficulty keywords later, <em>31 tool pages</em> sat in Google’s top three.",
     facts=[("Company", "ImagineArt (Vyro AI)"), ("My role", "Strategy, briefs, standards &amp; writing"), ("Timeline", "Feb – Aug 2025")],
     tags=["Programmatic SEO", "Keyword difficulty", "Templates", "Semantic SEO"],
     cover="assets/ia-pseo-ranks.svg",
     cover_alt="Bar chart: of 134 Image Studio pages tracked, 31 rank in the top 3, 29 at positions 4 to 10, 22 at 11 to 20 and 52 below",
     stats=[("134", "live Image Studio tool pages"),
            ("31", "in Google’s top three"),
            ("60", "on page one"),
            ("30", "rules in the writing checklist")],
     bullets=["<strong>#3 for “ai favicon generator”</strong>, a keyword with 89K searches a month.",
              "<strong>#2 for “ai anime generator” (27K) and “ai girl generator” (24K)</strong>, and #3 for “ai character generator” (37K).",
              "<strong>#1 for long-tail winners</strong> like AI Vintage Portrait Generator, AI Street Art Generator and Eid ul Adha Card Maker.",
              "<strong>Model pages near the top</strong>: GPT-4o Image Generation #2, Ideogram 3.0 #3, Google Imagen 3 #3.",
              "<strong>Every page tied to a real feature.</strong> If the product couldn’t do it, we didn’t build the page."],
     toc=[("idea", "The idea"), ("keywords", "Picking battles"), ("template", "One template"), ("checklist", "30 rules"), ("results", "The results"), ("next", "What comes next")],
     body=f"""
      <h2 id="idea">The idea</h2>
      <p class="lede">ImagineArt’s Image Studio can generate logos, wallpapers, avatars, headshots, sketches, cartoons and much more. But a single “AI image generator” page can only rank for so much, and the head terms are guarded by the biggest brands on the internet.</p>
      <p>Programmatic SEO flips that. You find hundreds of specific searches the product genuinely solves, then build a high-quality page for each one from a shared template. Each page is small. Together they make a very wide net.</p>
      <div class="callout"><span class="ico" data-icon="idea"></span><p><strong>The rule that kept us honest:</strong> a page only gets built if the product can actually do what the keyword asks. One idea was dropped with the note “can’t do it with Image Studio”, and that’s the system working.</p></div>

      <h2 id="keywords">Picking battles we could win</h2>
      <p>The keyword plan leaned hard on difficulty. We aimed for <strong>KD 0–30 with real volume</strong>, and left the giants alone until the long tail had built some authority.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Avoided for now</th><th>Volume</th><th>KD</th><th></th><th>Targeted instead</th><th>Volume</th><th>KD</th></tr></thead>
          <tbody>
            <tr><td>photo editor</td><td>657K</td><td>93</td><td>→</td><td>football logo</td><td>49K</td><td>4</td></tr>
            <tr><td>image upscaler</td><td>460K</td><td>81</td><td>→</td><td>wallpaper aesthetic</td><td>47K</td><td>11</td></tr>
            <tr><td></td><td></td><td></td><td></td><td>pink aesthetic wallpaper</td><td>27K</td><td>1</td></tr>
            <tr><td></td><td></td><td></td><td></td><td>barbie outfit ideas</td><td>19K</td><td>2</td></tr>
            <tr><td></td><td></td><td></td><td></td><td>ai pixel art generator</td><td>5.9K</td><td>12</td></tr>
          </tbody>
        </table>
      </div>
      <p>The research went three levels deep: category, then sub-category, then the sub-sub page. The logo cluster alone mapped about 55 niche logo keywords, from cricket and construction to gaming and sports logo makers. There was even a seasonal calendar of card makers for Eid ul Adha, Diwali, Ramadan, Labor Day and Teachers’ Day, timed for when those searches spike.</p>

      <h2 id="template">One template, many pages</h2>
      <p>Every page started from the same brief: the date, product, title, page layout reference, keyword set, FAQs drawn from community questions, and the competitors to beat, such as Adobe Firefly, Freepik, Picsart and Recraft. Each keyword was tagged <strong>primary, secondary or LSI</strong> and given a placement: H-tags, body copy, or “wherever it fits”.</p>
{fig("assets/ia-pseo-ranks.svg", "Bar chart of Image Studio rank distribution", "Rank tracker, July 2025: 31 pages in the top 3, 60 on page one, out of 134 tracked.")}
      <p>Pages shipped in numbered batches, so the team could see at a glance what was live, in draft or waiting on a product feature. Underperformers went onto a <strong>Dead Pages Revamp</strong> list of 42 pages, each with a specific fix, from a supporting blog post to seeding answers on Reddit and Quora.</p>

      <h2 id="checklist">Thirty rules, no exceptions</h2>
      <p>Templates make pages fast. They also make them samey. To stop that, every writer worked from a 30-rule content checklist built on semantic SEO, with rules that go well past “use the keyword in the H1”:</p>
      <ul class="checklist">
        <li><strong>Be direct and answer early.</strong> The reader, and Google, should know what the page does in the first lines.</li>
        <li><strong>Use semantic relations.</strong> Cover the entities and attributes that belong with the topic, not just synonyms.</li>
        <li><strong>Use hypernyms and hyponyms for variety</strong>: “sports logo” and “football logo” instead of the same phrase ten times.</li>
        <li><strong>Use meronyms for detail.</strong> Describe the parts of the thing (the badge, the mascot, the type) to show real depth.</li>
        <li><strong>Highlight contrasts with antonyms</strong>, such as “minimal vs. detailed”, to make choices clear.</li>
        <li><strong>Give immediate context for new entities.</strong> Never drop a model or term without saying what it is.</li>
      </ul>
      <blockquote>Programmatic doesn’t have to mean thin. It means you’ve done the thinking once, so every page gets the benefit.</blockquote>

      <h2 id="results">The results</h2>
      <p>By the first week of July 2025, the rank tracker covered 134 Image Studio pages. <strong>31 were in the top three and 60 were on page one.</strong></p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Page</th><th>Searches / mo</th><th>Position</th></tr></thead>
          <tbody>
            <tr><td>ai favicon generator</td><td>89,000</td><td>#3</td></tr>
            <tr><td>ai character generator</td><td>37,000</td><td>#3</td></tr>
            <tr><td>ai anime generator</td><td>27,000</td><td>#2</td></tr>
            <tr><td>ai girl generator</td><td>24,000</td><td>#2</td></tr>
            <tr><td>AI anime wallpaper generator</td><td>13,000</td><td>#3</td></tr>
            <tr><td>halloween makeup ideas</td><td>6,000</td><td>#2</td></tr>
            <tr><td>ai gaming logo maker</td><td>5,600</td><td>#2</td></tr>
            <tr><td>AI vintage portrait generator</td><td>1,800</td><td>#1</td></tr>
            <tr><td>Eid ul Adha card maker</td><td>1,500</td><td>#1</td></tr>
            <tr><td>AI street art generator</td><td>1,000</td><td>#1</td></tr>
          </tbody>
        </table>
      </div>
{fig("assets/gsc-ai-image-generator.png", "Search Console for the query ai image generator: 218K clicks, 7.3M impressions over six months", "The long tail feeds the head: over six months, “ai image generator” brought 218K clicks from 7.3M impressions.", shot=True)}
      <p class="muted" style="font-size: 14px">Built with a team of writers. I set the strategy, keyword plan, briefs and writing standards, and wrote pages myself.</p>

      <h2 id="next">What comes next</h2>
      <ul class="checklist">
        <li><strong>Go after the big ones.</strong> “ai logo generator” (404K, #48) and “bg remover” (1.2M, #23) now have dozens of supporting pages behind them.</li>
        <li><strong>Close the link gap.</strong> Our AI Image Generator page had 53 referring domains against roughly 2,500 for Canva’s equivalent.</li>
        <li><strong>Keep the quality bar.</strong> Every template page gets the same checklist and model-live check, so scale never turns into thin content.</li>
      </ul>
""",
     cta_title="Got a product that does a hundred things?",
     cta_text="Then there are probably a hundred searches you could own. I’ll find the ones with real volume and low difficulty, and build the template that ranks them.",
     glance=[("Pages", "134 live tool pages"), ("Targeting", "KD 0–30, real volume"), ("Top 3", "31 pages"),
             ("Page one", "60 pages"), ("Checklist", "30 semantic rules")],
     tools=["Ahrefs", "Search Console", "Briefs", "Semantic SEO"],
     promo_title="Thinking about programmatic SEO?",
     promo_text="I’ll size the opportunity: how many pages, which keywords, and what the template needs to avoid looking thin.",
     promo_btn="Size my opportunity",
     promo_icons=("code", "search", "chart"))

# ------------------------------------------------------------------ ViOS
page("case-vios", **nav("case-vios"),
     title="ViOS Coworking Athens: audit, roadmap and a 16-article content program — Case study",
     desc="How an audit, a four-week roadmap and 16 articles across four pillars gave ViOS Coworking its best organic month of 2026, up 39% month on month.",
     eyebrow="Case study · Coworking · Athens, Greece",
     h1="ViOS Coworking",
     intro="ViOS has four gorgeous flexible offices across Athens, and a website that kept talking to digital nomads when most of its buyers were companies looking for a team base. Cute, but off-target. So we flipped the script: an audit, a four-week roadmap, and 16 articles written for the people who actually sign office contracts. Two months later, October was the site’s <em>best month of the year</em>, up 39% on September.",
     facts=[("Client", "ViOS Coworking Spaces"), ("My role", "SEO &amp; content strategist"), ("Timeline", "Aug 2026 – present")],
     tags=["SEO audit", "Content program", "Local SEO", "B2B positioning"],
     cover="assets/vios-traffic.svg",
     cover_alt="vios.gr organic traffic, flat through mid-2026, then rising to 403 visits in October after the August audit",
     stats=[("+39%", "organic traffic, September to October"),
            ("14", "keywords in the top three"),
            ("16", "articles across 4 content pillars"),
            ("4", "location pages, one per space")],
     bullets=["<strong>October was the best month of 2026</strong>, two months after the audit.",
              "<strong>#1 for “vios coworking”</strong>, and #2–3 for “coworking athens” and “coworking space athens”.",
              "<strong>#1 for “meeting room”</strong>, and #3 for “hot desk” with a dedicated work-solutions page.",
              "<strong>Repositioned for corporate and flex offices</strong>, the buyers who actually sign contracts.",
              "<strong>A staggered publishing schedule</strong>, so 16 articles look like a living blog, not a one-day dump."],
     toc=[("start", "Where we started"), ("audit", "What the audit found"), ("plan", "The roadmap"), ("content", "The content program"), ("results", "The results"), ("next", "What comes next")],
     body=f"""
      <h2 id="start">Where we started</h2>
      <p class="lede">ViOS runs four flexible office spaces in Athens: <strong>Downtown, Autograph Marousi, Co-Lab Marousi and Autograph Psychiko</strong>. Most of its revenue comes from corporate and flex-office clients, the teams that need a polished base, meeting rooms and a fiscal address.</p>
      <p>When I took on the site in August 2026, organic traffic had been flat all year at around 260–340 visits a month. The brand ranked for its own name and not much else.</p>

      <h2 id="audit">What the audit found</h2>
      <p>I ran a full technical and on-page audit of vios.gr. The biggest issue wasn’t technical at all.</p>
      <div class="callout"><span class="ico" data-icon="idea"></span><p><strong>The site was speaking to the wrong buyer.</strong> Its content leaned towards nomads and freelancers, but only one of the four locations is built for coworkers. The companies paying for private offices were barely addressed.</p></div>
      <ul>
        <li><strong>Locations blurred together.</strong> Four distinct spaces, with no page making a strong case for any one of them.</li>
        <li><strong>No comparison content</strong> for buyers weighing a flex office against a traditional lease.</li>
        <li><strong>Thin blog coverage</strong> for the questions decision-makers search, such as fiscal addresses and meeting room hire.</li>
      </ul>

      <h2 id="plan">A four-week roadmap</h2>
      <ol class="cs-timeline">
        <li><span>Week 1</span><div><strong>Fix the foundations.</strong> The technical and on-page fixes from the audit, starting with the money pages.</div></li>
        <li><span>Week 2</span><div><strong>Location and comparison pages.</strong> A landing page for each of the four spaces, and comparison pages for buyers weighing their options.</div></li>
        <li><span>Week 3</span><div><strong>Content goes live.</strong> The first articles across four pillars, on a staggered schedule so publish dates don’t bunch up.</div></li>
        <li><span>Week 4</span><div><strong>Amplify.</strong> LinkedIn outreach to put the content in front of the office managers and founders who choose workspaces.</div></li>
      </ol>

      <h2 id="content">The content program</h2>
      <p>Sixteen articles across four pillars, all written for the person signing the contract: what a flex office costs, how it compares with a lease, what a fiscal address is for, and how to pick a location in Athens.</p>
      <blockquote>The best coworking content doesn’t sell desks. It answers the questions an operations manager is too busy to ask out loud.</blockquote>

      <h2 id="results">The results</h2>
      <p>The content program launched in September. In October, vios.gr had its <strong>best organic month of 2026, up 39% on September</strong>. It now holds <strong>14 keywords in the top three</strong>.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Keyword (Ahrefs, Nov 2026)</th><th>Searches / mo</th><th>Position</th></tr></thead>
          <tbody>
            <tr><td>vios coworking</td><td>150</td><td>#1</td></tr>
            <tr><td>meeting room</td><td>250</td><td>#1</td></tr>
            <tr><td>coworking athens</td><td>90</td><td>#2</td></tr>
            <tr><td>coworking space athens</td><td>150</td><td>#3</td></tr>
            <tr><td>co working space athens</td><td>80</td><td>#3</td></tr>
            <tr><td>hot desk</td><td>20</td><td>#3</td></tr>
            <tr><td>φορολογική έδρα αθήνα (fiscal address Athens)</td><td>300</td><td>#7</td></tr>
          </tbody>
        </table>
      </div>
      <p class="muted" style="font-size: 14px">Ahrefs estimates. Athens is a small search market, so a few hundred visits from the right buyers is a meaningful pipeline for a premium workspace.</p>

      <h2 id="next">What comes next</h2>
      <ul class="checklist">
        <li><strong>Win “fiscal address Athens”.</strong> At #7 with 300 searches a month, it’s the highest-intent term in the set.</li>
        <li><strong>Grow the Greek-language side.</strong> Most local decision-makers search in Greek first.</li>
        <li><strong>Track enquiries by article</strong>, so the next round of content follows what actually books tours.</li>
      </ul>
""",
     cta_title="Running a space people should be finding?",
     cta_text="Coworking, clinics, studios, agencies: if your best clients are searching and finding competitors, a sharp audit and the right sixteen articles can change that fast.",
     glance=[("Market", "Athens, Greece"), ("Locations", "4 spaces"), ("Buyers", "Corporate &amp; flex office"),
             ("Content", "16 articles, 4 pillars"), ("Status", "Active engagement")],
     tools=["Ahrefs", "Search Console", "LinkedIn", "WordPress"],
     promo_title="Not sure who your site is talking to?",
     promo_text="I’ll audit your positioning and pages, and tell you which buyer you’re missing.",
     promo_btn="Get an audit",
     promo_icons=("pin", "search", "doc"))

# ------------------------------------------------------------------ Chatly
page("case-chatly", **nav("case-chatly"),
     title="Chatly: an SEO strategy for an AI chat app — Case study",
     desc="The SEO strategy I built for Chatly (chatlyai.app): a competitor-mapped site architecture, six page templates, 96 model cluster blogs and a KD-first keyword library.",
     eyebrow="Case study · SEO strategy · AI chat app",
     h1="Chatly",
     intro="Launching an AI chat app in 2025 is like opening a coffee shop on a street with forty other coffee shops, all with better signs. Chatly needed a map, not more blog posts. So I took apart the sites already winning, worked out which categories they were built on, and drew up a plan Chatly could ship in sprints: <em>six page templates</em>, model pages for every hot new launch, 96 cluster blogs, and keywords picked for how winnable they were, not how impressive they looked.",
     facts=[("Client", "Chatly (chatlyai.app)"), ("My role", "SEO strategist"), ("Timeline", "Feb – Apr 2025")],
     tags=["SEO strategy", "Site architecture", "Competitor mapping", "Keyword research"],
     cover="assets/chatly-architecture.svg",
     cover_alt="Site architecture plan for chatlyai.app: model pages, AI tools, AI image, name generators, translator pairs and model blogs",
     stats=[("6", "reusable page templates"),
            ("96", "cluster blogs across 10 model pages"),
            ("241", "landing pages mapped and prioritised"),
            ("1,150+", "keywords researched for the blog")],
     bullets=["<strong>A competitor teardown turned into a site map</strong>: the winning sites’ categories, mapped page by page into Chatly’s own plan.",
              "<strong>Models first.</strong> Pages for GPT-4o, Claude 3.5 Sonnet, Gemini 2.0 Flash, DeepSeek R1 and o3 Mini went live in the first sprint.",
              "<strong>Early bets on new launches</strong>, like “gpt 4.5” (KD 9) and “o3 mini high” (KD 10), picked up while competition was thin.",
              "<strong>A rare find: “ask ai”</strong>, 1.44M global searches a month at KD 12.",
              "<strong>Cannibalisation designed out.</strong> In-app tools were noindexed so only the SEO landing pages compete in search."],
     toc=[("brief", "The brief"), ("map", "Mapping the winners"), ("arch", "The architecture"), ("keywords", "Keywords worth fighting for"), ("clusters", "Model clusters"), ("plan", "Shipping in sprints")],
     body=f"""
      <h2 id="brief">The brief</h2>
      <p class="lede">Chatly is an all-in-one AI chat app with access to the latest models, plus writing tools, image generation and translation. In early 2025 it was entering one of the most crowded categories on the internet.</p>
      <p>The job was strategy: decide what the site should become, in what order, and why. Execution, from design and product to publishing, ran across the wider team.</p>

      <h2 id="map">Mapping the winners</h2>
      <p>Instead of guessing, I reverse-engineered the sites already ranking. The main teardown mapped every page of two leading AI assistant sites into tiers: <strong>root pages, model pages, AI tool categories, name generators, an image category and a 574-page translation section</strong>. A separate study looked at Rytr’s use-case pages (keyword, volume, position and traffic value for each) and how nine AI products from Perplexity to Phind position themselves and price.</p>
      <div class="callout"><span class="ico" data-icon="idea"></span><p><strong>The insight:</strong> the winners weren’t ranking on brand. They ranked on <em>categories</em>, big families of pages built from templates, each answering one specific job.</p></div>

      <h2 id="arch">The architecture</h2>
      <p>From that map came Chatly’s own blueprint. Each category got a target size, and each page was assigned one of <strong>six reusable Figma templates</strong> (for example, one for paraphrasing, grammar and humaniser tools, another for writers), plus a single shared template for every model page.</p>
{fig("assets/chatly-architecture.svg", "Tree diagram of the planned site architecture", "The plan: model pages first, then AI tools, AI image, name generators and a programmatic translator, each from its own template.")}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Category</th><th>Planned</th><th>Approach</th></tr></thead>
          <tbody>
            <tr><td>Model pages</td><td>10</td><td>One shared template, each with its own blog cluster</td></tr>
            <tr><td>AI tools</td><td>100</td><td>Templates by tool type, with paraphrasing and grammar first</td></tr>
            <tr><td>AI image</td><td>56</td><td>All 56 mapped and built</td></tr>
            <tr><td>Name generators</td><td>500</td><td>Long-tail, low-KD terms, from business names to fantasy names</td></tr>
            <tr><td>AI translator</td><td>380 in phase 1</td><td>Programmatic: top 20 languages × 19 pairs</td></tr>
          </tbody>
        </table>
      </div>
      <p>One detail I love: the same paraphrasing tool existed both in the app and on an SEO landing page. Left alone, the two would compete. The plan marked the in-app version <strong>noindex</strong> and the landing page indexable, so Chatly’s strongest page never had to fight itself.</p>

      <h2 id="keywords">Keywords worth fighting for</h2>
      <p>The keyword library covers about 274 core terms across ten tool groups, plus separate research for model pages, name generators (506 keywords), translation pairs and high-CPC terms. Every pick weighed difficulty as heavily as volume.</p>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Keyword</th><th>Volume</th><th>KD</th><th>Why it made the cut</th></tr></thead>
          <tbody>
            <tr><td>ask ai</td><td>1.44M (global)</td><td>12</td><td>Huge head term with almost no difficulty</td></tr>
            <tr><td>english to chinese</td><td>439K</td><td>5</td><td>Anchors the translator section</td></tr>
            <tr><td>sentence rewriter</td><td>87K</td><td>9</td><td>A high-intent tool search</td></tr>
            <tr><td>random movie generator</td><td>27K</td><td>2</td><td>Fun, viral and nearly uncontested</td></tr>
            <tr><td>gpt 4o mini</td><td>7.1K</td><td>16</td><td>A model page people were looking for</td></tr>
            <tr><td>gpt 4.5</td><td>1K</td><td>9</td><td>Early bet on a brand-new model</td></tr>
          </tbody>
        </table>
      </div>

      <h2 id="clusters">A cluster for every model</h2>
      <p>Each model page got its own blog cluster: <strong>96 briefs across ten models</strong>, from 12 for GPT-4o Mini to 8 for Claude 3.5 Sonnet. Every brief carried primary and LSI keywords, NLP terms, target queries, anchor text and the landing page to link to, so each blog sent authority straight to the page that converts.</p>
      <blockquote>Model launches are news for a week. A cluster turns that week into a ranking that lasts.</blockquote>

      <h2 id="plan">Shipping in sprints</h2>
      <ol class="cs-timeline">
        <li><span>Early Mar</span><div><strong>Link prospecting.</strong> 51 AI and tech sites shortlisted from Ahrefs Content Explorer by DR band, and outreach started.</div></li>
        <li><span>10 Mar</span><div><strong>Homepage and models.</strong> Seven model pages live: GPT-4o, 4o mini, Claude 3.5 Sonnet, Gemini 2.0 Flash, o3 Mini, o3 Mini High and DeepSeek R1.</div></li>
        <li><span>10–21 Mar</span><div><strong>Blog category and AI image</strong>, with all 56 image pages mapped.</div></li>
        <li><span>24 Mar – 4 Apr</span><div><strong>AI tools and the translator</strong>, starting with paraphrasing, essay writing and language translation.</div></li>
      </ol>
      <p class="muted" style="font-size: 14px">This case study covers the strategy I designed. Execution and results were owned by Chatly’s team, so I don’t claim the traffic here.</p>
""",
     cta_title="Launching into a crowded category?",
     cta_text="You don’t need to out-spend the leaders. You need to see exactly how they’re built, then find the categories and keywords they’ve left open. That’s what I do.",
     glance=[("Product", "AI chat app"), ("Scope", "SEO strategy"), ("Templates", "6 + model template"),
             ("Clusters", "96 blogs, 10 models"), ("Timeline", "Feb – Apr 2025")],
     tools=["Ahrefs", "Content Explorer", "Figma", "Google Sheets"],
     promo_title="Want the map your competitors use?",
     promo_text="I’ll tear down your top two competitors and turn their structure into a plan for your site.",
     promo_btn="Get a competitor map",
     promo_icons=("search", "tool", "chart"))

# ------------------------------------------------------------------ Teardowns
TD = [
    ("Dental · Houston", "texasdentalcenter.com", "6", "1,406", "#2 dentist houston", "City-term homepage plus Spanish cost pages that rank #1 for bilingual searches."),
    ("Dental · Philadelphia", "padentalgroup.com", "2.4", "1,113", "#1 best teeth whitening product", "Office-level location pages and an informational blog ranking #1 for 1.8K-volume questions."),
    ("Accounting · Charlotte", "fisheraccountants.com", "10", "3,444", "#1 when are quarterly taxes due 2026", "A yearly tax-calendar guide, refreshed every year, that brings most of the traffic."),
    ("Plumbing · Chicago", "firstchicagoplumbing.com", "2.2", "281", "#2 plumber chicago", "At DR 2.2, the homepage alone holds #2 for the city’s main 1.1K-volume term."),
    ("Legal · Tucson", "rockafellowlaw.com", "6", "1,047", "#1 dram shop liability lawyers", "A niche practice-area page ranks #1 nationally, worth about $32K a month in clicks."),
    ("Med spa · Plano", "umedspa.com", "19", "17K", "#2 med spa near me", "One keyword drives about 13.4K visits a month. A strength, and a risk."),
    ("Furniture · Wichita", "wichitahomeoutlet.com", "3", "126K", "#1 christmas trees near me", "Seasonal collection pages plus local signals: the best DR-to-traffic ratio in the set."),
    ("SaaS · UK", "clearbooks.co.uk", "60", "11K", "#1 mtd software", "Built a page around a regulation change and now owns every variant."),
    ("Real estate · Scotland", "slaterhogg.co.uk", "29", "47K", "#2 houses for sale bishopbriggs", "Town-by-town sales pages turned local search into a scalable template."),
]
rows = "\n".join(f"            <tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>" for a, b, c, d, e, _ in TD)
page("case-seo-teardowns", **nav("case-seo-teardowns"),
     title="22 SEO teardowns: how small sites win page one — Research",
     desc="I analysed 220 page-one results across 11 industries and found 22 independent sites with DR 60 or lower that beat big brands. Here are the five patterns behind them.",
     eyebrow="Research · 220 SERPs · 11 industries",
     h1="22 SEO teardowns",
     intro="Everyone says you need a huge domain to rank. So I went looking for proof, and found the opposite. I pulled 220 page-one results across the US and UK and kept only the underdogs: independent businesses with a domain rating of 60 or lower that still beat the big brands. A DR 3 furniture store pulling <em>126,000 visits a month</em>. A DR 2 plumber at #2 in Chicago. Twenty-two little giants, and five patterns any small business can copy.",
     facts=[("Type", "Independent research"), ("Data", "Ahrefs, Nov 2026"), ("Scope", "USA, UK, 10 states, 20 cities")],
     tags=["SERP analysis", "Local SEO", "Competitive research", "Ahrefs"],
     cover="assets/teardowns-dr.svg",
     cover_alt="Bar chart of the 22 sites by domain rating: 6 under DR 5, 4 between 5 and 15, 8 between 15 and 30, 4 between 30 and 60",
     stats=[("220", "page-one results analysed"),
            ("22", "independent sites that beat big brands"),
            ("10", "of them with DR under 15"),
            ("126K", "monthly visits for a DR 3 site")],
     bullets=["<strong>Relevance beats authority.</strong> Nearly half the winners have a DR under 15.",
              "<strong>For local businesses, the homepage is the money page.</strong> Two sites rank #2 for “plumber chicago” and “accountant phoenix” with the homepage alone.",
              "<strong>One great guide can outrank every service page.</strong> A tax-dates guide is one accountant’s biggest traffic source.",
              "<strong>Programmatic location pages scale.</strong> One estate agent holds 1,287 top-3 keywords with town-by-town pages.",
              "<strong>Beware one-keyword dependence.</strong> One med spa gets about 80% of its traffic from a single search."],
     toc=[("why", "Why I did this"), ("method", "How it works"), ("patterns", "Five patterns"), ("sites", "The sites"), ("next", "What it means for you")],
     body=f"""
      <h2 id="why">Why I did this</h2>
      <p class="lede">Small business owners hear the same thing over and over: “you can’t compete with the big guys.” I wanted to know if that was true, using data instead of opinions.</p>
      <p>These aren’t my clients. They’re independent sites I studied because they’re winning against the odds, with a read on why each one ranks and what I’d do next if they were.</p>

      <h2 id="method">How it works</h2>
      <ul>
        <li><strong>220 page-one SERPs</strong> pulled in Ahrefs across the USA, the UK, 10 states and 20 cities.</li>
        <li><strong>Filtered to independents</strong>: no national chains or directories, and DR 60 or lower.</li>
        <li><strong>Two sites per industry</strong> across dental, accounting, home services, car dealerships, jewellery, legal, med spas, furniture, auto repair, SaaS and real estate.</li>
        <li><strong>For each site:</strong> traffic, top-3 keywords, traffic value, its best rankings, why it wins, and my next move.</li>
      </ul>
{fig("assets/teardowns-dr.svg", "Bar chart of the 22 winning sites grouped by domain rating", "Ten of the 22 page-one winners have a domain rating under 15.")}

      <h2 id="patterns">Five patterns behind the winners</h2>
      <ol class="cs-timeline">
        <li><span>01</span><div><strong>Relevance beats authority.</strong> 10 of the 22 sites have DR under 15 and still reach page one. wichitahomeoutlet.com is DR 3 and pulls an estimated 125,800 visits a month.</div></li>
        <li><span>02</span><div><strong>For local, the homepage is the money page.</strong> firstchicagoplumbing.com and phxcpa.com rank #2 for “plumber chicago” and “accountant phoenix” with their homepages alone.</div></li>
        <li><span>03</span><div><strong>One useful guide can outrank every service page.</strong> Fisher Accountants’ quarterly tax-dates guide ranks #1 for “when are quarterly taxes due 2026”, and it’s their biggest traffic driver.</div></li>
        <li><span>04</span><div><strong>Programmatic location pages scale.</strong> Slater Hogg’s town-by-town pages hold 1,287 top-3 keywords, and ReeceNichols’ city search pages rank #1 for “homes for sale near me”.</div></li>
        <li><span>05</span><div><strong>Watch for one-keyword dependence.</strong> About 80% of U Med Spa’s organic traffic comes from “med spa near me”. One ranking change would erase most of it.</div></li>
      </ol>
      <blockquote>Google doesn’t reward the biggest site. It rewards the one that most clearly answers the search.</blockquote>

      <h2 id="sites">A few of the sites</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Industry</th><th>Site</th><th>DR</th><th>Visits / mo</th><th>Best ranking</th></tr></thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
      <ul>
{"".join(f"        <li><strong>{b}:</strong> {f}</li>" + chr(10) for _, b, _, _, _, f in TD)}      </ul>
      <p class="muted" style="font-size: 14px">Method: Ahrefs SERP Overview and Site Explorer, pulled 18 November 2026. Traffic, value and keyword counts are Ahrefs estimates across all countries. Top keywords exclude branded terms.</p>

      <h2 id="next">What it means for you</h2>
      <ul class="checklist">
        <li><strong>Make your homepage say exactly what you do and where.</strong> It’s your strongest page.</li>
        <li><strong>Write the one guide your customers keep asking about</strong>, and update it every year.</li>
        <li><strong>Give every service and every area its own page</strong>, once your homepage ranks.</li>
        <li><strong>Spread your bets.</strong> If one keyword brings most of your traffic, build the next five pages now.</li>
      </ul>
""",
     cta_title="Want this teardown for your site?",
     cta_text="I’ll run the same analysis on your domain and your top three competitors, and send back a prioritised list of quick wins.",
     cta_btn="Get my teardown",
     glance=[("SERPs", "220"), ("Industries", "11"), ("Sites", "22, all DR ≤ 60"), ("Markets", "USA &amp; UK"), ("Data", "Ahrefs, Nov 2026")],
     tools=["Ahrefs", "SERP Overview", "Site Explorer"],
     promo_title="Small site, big competitors?",
     promo_text="I’ll show you which pattern fits your business, and the first page to build.",
     promo_btn="Get my teardown",
     promo_icons=("search", "target", "chart"))

# ------------------------------------------------------------------ Writing
SAMPLES = [
    ("AI &amp; creative tech", "ImagineArt", "SeeDream 4.0: complete overview", "A product deep-dive on a flagship image model, written to answer the questions people ask in Google and in AI assistants.", "https://www.imagine.art/blogs/seedream-4-0-overview"),
    ("AI &amp; creative tech", "ImagineArt", "DeepSeek vs ChatGPT", "A head-to-head comparison built for high-intent searches, with clear answers up front.", "https://www.imagine.art/blogs/deepseek-vs-chatgpt"),
    ("AI &amp; creative tech", "ImagineArt", "Cool logo designs", "Inspiration with practical guidance, targeting design searches and supporting the logo tools.", "https://www.imagine.art/blogs/cool-logo-designs"),
    ("Lifestyle", "Khaleej Times", "Onyx Abaya: redefining modesty and style", "Brand storytelling for a modest-fashion label on one of the UAE’s most-read news sites.", "https://www.khaleejtimes.com/kt-network/onyx-abaya-redefining-modesty-and-style"),
    ("Logistics", "GPX.co", "Best equipment tracking software", "A B2B buyer’s guide for high-intent commercial searches, structured for featured snippets.", "https://gpx.co/blog/equipment-tracking-softwares/"),
    ("Logistics", "GPX.co", "What is last mile delivery?", "An educational explainer that makes a logistics term clear for operations teams.", "https://gpx.co/blog/what-is-last-mile-delivery/"),
    ("GPS tech", "Logistimatics", "9 best GPS trackers for bikes", "A consumer buying guide comparing trackers on the features cyclists care about.", "https://logistimatics.com/blogs/guides/9-best-gps-trackers-for-bikes"),
    ("GPS tech", "Logistimatics", "GPS vs GLONASS vs Galileo", "A technical comparison of satellite systems, written for curious non-engineers.", "https://logistimatics.com/blogs/guides/gps-vs-glonass-vs-galileo-whats-the-best-gnss"),
    ("Education", "Habib University", "How Habib University creates future leaders", "An institutional story on liberal-arts education and character, for prospective students and parents.", "assets/writing/habib-university.pdf"),
    ("Finance", "Pocket Risk", "Model portfolios for financial advisers", "A B2B explainer that makes the case for model portfolios to advisers.", "assets/writing/pocket-risk.pdf"),
    ("Data &amp; BI", "Qordata", "Preparing to migrate to Power BI", "A practical guide connecting business growth to data, for teams moving to Power BI.", "assets/writing/qordata.pdf"),
]
srows = "\n".join(
    f'            <tr><td>{cat}</td><td>{client}</td><td><a href="{url}"{"" if url.startswith("assets") else " target=\"_blank\" rel=\"noopener\""}>{t}</a></td><td>{d}</td></tr>'
    for cat, client, t, d, url in SAMPLES)
page("case-writing", **nav("case-writing"),
     title="Selected writing: SEO content across AI, logistics, finance and more",
     desc="Published articles by Misher Webmaster for ImagineArt, Khaleej Times, GPX.co, Logistimatics, Habib University, Pocket Risk and Qordata.",
     eyebrow="Writing samples · 2022 – 2026",
     h1="Selected writing",
     intro="Strategy is lovely, but at some point somebody has to write the thing. That’s been me, for AI startups, a UAE news site, GPS hardware brands, a university and a fintech. One week it’s satellite navigation, the next it’s modest fashion, then a head-to-head between two AI models. The audience changes every time. The job doesn’t: find out what the reader is really asking, answer it <em>fast</em>, and make them glad they clicked.",
     facts=[("Pieces", "11 published articles"), ("Industries", "6"), ("Formats", "Guides, comparisons, stories")],
     tags=["SEO writing", "AEO", "B2B", "Brand storytelling"],
     cover="assets/writing-map.svg",
     cover_alt="Diagram of writing samples by industry: AI and creative tech, logistics and GPS, lifestyle, education, finance, data and BI",
     stats=[("11", "published pieces on this page"),
            ("7", "brands and publishers"),
            ("6", "industries, B2B and consumer"),
            ("4", "formats: guides, comparisons, explainers, stories")],
     bullets=["<strong>AI and product writing</strong> for ImagineArt, from model deep-dives to head-to-head comparisons.",
              "<strong>B2B buyer’s guides</strong> for logistics and GPS brands, built for featured snippets.",
              "<strong>Brand storytelling</strong> for a fashion label on Khaleej Times.",
              "<strong>Institutional and finance writing</strong> for a university, a fintech and a data consultancy.",
              "<strong>Every piece answer-first</strong>, so it works in Google and in AI answers."],
     toc=[("how", "How I write"), ("samples", "The samples"), ("ai", "AI &amp; creative tech"), ("b2b", "B2B &amp; logistics"), ("more", "Lifestyle, education &amp; finance")],
     body=f"""
      <h2 id="how">How I write</h2>
      <p class="lede">Every piece starts with the same question: what does the reader need to know first? Then I make sure they get it in the opening lines, and spend the rest of the piece earning their trust.</p>
      <ul class="checklist">
        <li><strong>Answer first.</strong> The opening answers the search, the format Google and AI assistants prefer to quote.</li>
        <li><strong>Headings people actually type</strong>, so each section matches a real question.</li>
        <li><strong>Entities, not repetition.</strong> I cover the people, products and terms that belong with a topic instead of repeating one keyword.</li>
        <li><strong>A voice that fits the brand</strong>: playful for a creative AI tool, precise for satellite tech, warm for a university.</li>
      </ul>

      <h2 id="samples">The samples</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Industry</th><th>For</th><th>Piece</th><th>What it does</th></tr></thead>
          <tbody>
{srows}
          </tbody>
        </table>
      </div>

      <h2 id="ai">AI &amp; creative tech</h2>
      <p>At ImagineArt I write for people who want to make something: a logo, a picture, a video. They want to know which tool to use and how to get a good result. The <a href="https://www.imagine.art/blogs/deepseek-vs-chatgpt" target="_blank" rel="noopener">DeepSeek vs ChatGPT</a> comparison is built around the exact questions people put to AI assistants, with a clear verdict for each use case, while the <a href="https://www.imagine.art/blogs/seedream-4-0-overview" target="_blank" rel="noopener">SeeDream 4.0 overview</a> turns a technical model launch into something a designer can use the same day.</p>

      <h2 id="b2b">B2B &amp; logistics</h2>
      <p>B2B readers are busy and sceptical. For GPX.co and Logistimatics I wrote buyer’s guides and explainers that respect that: comparisons with clear criteria, plain-English definitions, and no fluff between the reader and the answer. <a href="https://logistimatics.com/blogs/guides/gps-vs-glonass-vs-galileo-whats-the-best-gnss" target="_blank" rel="noopener">GPS vs GLONASS vs Galileo</a> is a good example: satellite systems, explained so anyone can follow.</p>

      <h2 id="more">Lifestyle, education &amp; finance</h2>
      <p>For Khaleej Times I wrote <a href="https://www.khaleejtimes.com/kt-network/onyx-abaya-redefining-modesty-and-style" target="_blank" rel="noopener">a brand story for Onyx Abaya</a> that balances culture and commerce. For Habib University, Pocket Risk and Qordata, the pieces linked above are the original drafts as PDFs.</p>
      <blockquote>Good SEO writing doesn’t sound like SEO writing. It sounds like the most helpful person in the room.</blockquote>
""",
     cta_title="Need words that rank and read well?",
     cta_text="Landing pages, blog clusters, product copy or guest posts: tell me what you’re launching and who it’s for, and I’ll write the version people actually finish.",
     glance=[("Clients", "7 brands &amp; publishers"), ("Industries", "AI, logistics, lifestyle, education, finance, data"),
             ("Formats", "Guides, comparisons, explainers, stories"), ("Style", "Answer-first, entity-rich")],
     tools=["SEO writing", "AEO", "GEO", "Ahrefs"],
     promo_title="Want a writing sample on your topic?",
     promo_text="Send me your brief and audience. I’ll tell you how I’d approach it before you commit.",
     promo_btn="Send a brief",
     promo_icons=("note", "doc", "star"))

# Crawl Lens (prototype)

Enter a URL or paste HTML. A spider crawls it while you watch: links, headings and images light up over a screenshot, joined by the path the spider takes. Then you get three reports:

- **A. Page performance**: a Lighthouse-style lab score (desktop Chrome, unthrottled, using Lighthouse's own scoring curves for FCP, LCP, TBT and CLS), nine metrics and fixes. If PageSpeed Insights answers, it also shows Google's official mobile Lighthouse scores and real-user Core Web Vitals.
- **B. Crawlability**: status and redirects, robots.txt, noindex (meta and header), canonical, title, H1, how much text and how many links need JavaScript, fake links with no href, nofollow, up to 25 internal links fetched for broken, redirecting, blocked or noindex pages, alt text, viewport, lang, structured data and the sitemap. Every issue has a fix, and **Show on page** highlights it on the screenshot.
- **C. Cloaking check**: fetches and renders the page as a visitor and as Googlebot, then compares nine signals (status, final URL, title, description, canonical, robots, HTML text, rendered text, links). The result is a mismatch %. It lists text and links only one side gets, highlights visitor-only blocks on the page, and flags hidden text.

## Run it

Needs Node 18+ and Google Chrome installed (it drives your Chrome; no browser download).

```bash
cd tools/crawl-lens
npm install
npm start            # http://localhost:4180
```

Options (environment variables):

| Variable | What it does |
| --- | --- |
| `PSI_API_KEY` | Your free PageSpeed Insights key. Without one, Google's shared keyless quota is often used up. |
| `ALLOW_PRIVATE=1` | Allow scanning localhost and private-network URLs (e.g. your local site on :4173). Off by default. |
| `CHROME_PATH` | Path to a Chrome/Chromium binary if Chrome isn't in the usual place. |
| `PORT` | Port to listen on (default 4180). |

## Limits to know

- **Cloaking** is tested by user agent from one IP. Sites that cloak by checking Google's IP addresses can't be caught from outside, and sites that verify Googlebot by IP (Wikipedia, many Cloudflare setups) refuse the test. The tool says so instead of scoring it.
- The speed score is a lab estimate from this machine's network, not field data.
- Pasted HTML gets crawlability checks only; speed and cloaking need a live URL.

## Before putting it on the public web

It is built to run locally. A public version needs: rate limits and a queue (each scan launches Chrome), DNS-rebinding-safe address checks for every request Chrome makes (today only the entry URL and redirects are resolved and checked), a hosted browser (e.g. a container with Chrome), and caching of results.

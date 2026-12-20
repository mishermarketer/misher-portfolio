// Misher Webmaster free tools: one public-page scanner shared by the AI tools.
//
//   GET /api/site-scan?url=https://example.com/page&parts=page,robots,llms,sitemap,bots
//   GET /api/site-scan?url=https://example.com&parts=pages      (llms.txt generator: titles of sitemap pages)
//
// Runs as a Vercel serverless function, and locally through scripts/tools-dev-server.mjs.
// It only fetches public pages: private and local addresses are refused.

import { lookup } from 'node:dns/promises';
import net from 'node:net';

const UA_BROWSER = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const UA_SELF = 'Mozilla/5.0 (compatible; MisherWebmasterTools/1.0; +https://www.misherwebmaster.com/seo-tools/)';
const TIMEOUT = 9000;
const MAX_HTML = 2_000_000;

// token: what robots.txt groups match on. ua: null when the token is only a robots.txt switch, not a crawler.
export const BOTS = [
  { token: 'GPTBot', owner: 'OpenAI', use: 'training', label: 'Trains OpenAI models', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.2; +https://openai.com/gptbot' },
  { token: 'OAI-SearchBot', owner: 'OpenAI', use: 'search', label: 'ChatGPT search results', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot' },
  { token: 'ChatGPT-User', owner: 'OpenAI', use: 'user', label: 'Pages ChatGPT opens for a user', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot' },
  { token: 'ClaudeBot', owner: 'Anthropic', use: 'training', label: 'Trains Claude models', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)' },
  { token: 'Claude-SearchBot', owner: 'Anthropic', use: 'search', label: 'Claude search results', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0; +https://www.anthropic.com)' },
  { token: 'Claude-User', owner: 'Anthropic', use: 'user', label: 'Pages Claude opens for a user', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +https://www.anthropic.com)' },
  { token: 'PerplexityBot', owner: 'Perplexity', use: 'search', label: 'Perplexity answers and citations', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)' },
  { token: 'Perplexity-User', owner: 'Perplexity', use: 'user', label: 'Pages Perplexity opens for a user', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)' },
  { token: 'Googlebot', owner: 'Google', use: 'search', label: 'Google Search and AI Overviews', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Googlebot/2.1; +http://www.google.com/bot.html) Chrome/131.0.0.0 Safari/537.36' },
  { token: 'Google-Extended', owner: 'Google', use: 'training', label: 'Gemini training (robots.txt switch only)', ua: null },
  { token: 'Bingbot', owner: 'Microsoft', use: 'search', label: 'Bing and Copilot answers', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/131.0.0.0 Safari/537.36' },
  { token: 'Applebot', owner: 'Apple', use: 'search', label: 'Siri and Spotlight', ua: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)' },
  { token: 'Applebot-Extended', owner: 'Apple', use: 'training', label: 'Apple Intelligence training (robots.txt switch only)', ua: null },
  { token: 'Meta-ExternalAgent', owner: 'Meta', use: 'training', label: 'Trains Meta AI models', ua: 'meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)' },
  { token: 'Amazonbot', owner: 'Amazon', use: 'search', label: 'Alexa and Rufus answers', ua: 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amazonbot/0.1; +https://developer.amazon.com/support/amazonbot) Chrome/119.0.6045.214 Safari/537.36' },
  { token: 'DuckAssistBot', owner: 'DuckDuckGo', use: 'search', label: 'DuckDuckGo AI answers', ua: 'DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)' },
  { token: 'CCBot', owner: 'Common Crawl', use: 'training', label: 'Open dataset many AI models train on', ua: 'CCBot/2.0 (https://commoncrawl.org/faq/)' },
  { token: 'Bytespider', owner: 'ByteDance', use: 'training', label: 'Trains ByteDance models', ua: 'Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (KHTML, like Gecko) Mobile Safari/537.36 (compatible; Bytespider; spider-feedback@bytedance.com)' },
];

/* ---------------- network safety ---------------- */

function isPrivateIp(ip) {
  if (net.isIPv4(ip)) {
    const [a, b] = ip.split('.').map(Number);
    return a === 10 || a === 127 || a === 0 || a >= 224 || (a === 169 && b === 254) ||
      (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168) || (a === 100 && b >= 64 && b <= 127);
  }
  const v = ip.toLowerCase();
  if (v.startsWith('::ffff:')) return isPrivateIp(v.slice(7));
  return v === '::1' || v === '::' || v.startsWith('fc') || v.startsWith('fd') || v.startsWith('fe80');
}

async function assertPublic(u) {
  const url = new URL(u);
  if (!/^https?:$/.test(url.protocol)) throw new UserError('Only http and https addresses can be checked.');
  const host = url.hostname.replace(/^\[|\]$/g, '').toLowerCase();
  if (host === 'localhost' || /\.(localhost|local|internal)$/.test(host)) throw new UserError('That address is on a private network.');
  const addrs = net.isIP(host) ? [{ address: host }] : await lookup(host, { all: true }).catch(() => []);
  if (!addrs.length) throw new UserError(`Couldn't find ${host}. Check the address for typos.`);
  if (addrs.some(a => isPrivateIp(a.address))) throw new UserError('That address is on a private network.');
  return url;
}

export class UserError extends Error {}

/* ---------------- fetching ---------------- */

async function readCapped(res, max) {
  if (!res.body) return '';
  const reader = res.body.getReader();
  const chunks = []; let n = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value); n += value.length;
    if (n >= max) { reader.cancel().catch(() => {}); break; }
  }
  return new TextDecoder('utf-8', { fatal: false }).decode(Buffer.concat(chunks.map(c => Buffer.from(c))));
}

// Follows up to 6 redirects by hand so every hop is checked against private networks.
export async function get(u, { ua = UA_BROWSER, max = MAX_HTML, body = true } = {}) {
  let url = u; const hops = [];
  for (let i = 0; i < 7; i++) {
    await assertPublic(url);
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), TIMEOUT);
    let res;
    try {
      res = await fetch(url, { redirect: 'manual', signal: ctrl.signal, headers: { 'user-agent': ua, accept: 'text/html,application/xhtml+xml,text/plain,application/xml;q=0.9,*/*;q=0.8' } });
    } catch (e) {
      clearTimeout(timer);
      throw new UserError(e.name === 'AbortError' ? `${new URL(url).host} took too long to answer.` : `Couldn't reach ${new URL(url).host}.`);
    }
    if (res.status >= 300 && res.status < 400 && res.headers.get('location')) {
      clearTimeout(timer);
      res.body?.cancel().catch(() => {});
      hops.push({ url, status: res.status });
      url = new URL(res.headers.get('location'), url).href;
      continue;
    }
    const text = body ? await readCapped(res, max).catch(() => '') : (res.body?.cancel().catch(() => {}), '');
    clearTimeout(timer);
    return { url, status: res.status, headers: Object.fromEntries(res.headers), text, hops };
  }
  throw new UserError('Too many redirects.');
}

/* ---------------- robots.txt ---------------- */

export function parseRobots(txt) {
  const groups = []; const sitemaps = [];
  let cur = null; let lastWasAgent = false;
  for (const raw of txt.split(/\r?\n/)) {
    const line = raw.replace(/#.*$/, '').trim();
    const m = line.match(/^([A-Za-z-]+)\s*:\s*(.*)$/);
    if (!m) continue;
    const key = m[1].toLowerCase(); const val = m[2].trim();
    if (key === 'user-agent') {
      if (!lastWasAgent) { cur = { agents: [], rules: [] }; groups.push(cur); }
      cur.agents.push(val.toLowerCase());
      lastWasAgent = true;
    } else {
      lastWasAgent = false;
      if (key === 'sitemap') { if (val) sitemaps.push(val); continue; }
      if (!cur) continue;
      if (key === 'allow' || key === 'disallow') cur.rules.push({ allow: key === 'allow', path: val });
    }
  }
  return { groups, sitemaps };
}

function ruleMatches(pattern, path) {
  if (!pattern) return false;
  const anchored = pattern.endsWith('$');
  const body = (anchored ? pattern.slice(0, -1) : pattern).split('*').map(s => s.replace(/[.+?^${}()|[\]\\]/g, '\\$&')).join('.*');
  return new RegExp('^' + body + (anchored ? '$' : '')).test(path);
}

// Google's reading: the group naming the bot wins over *, the longest matching rule wins, allow wins a tie.
export function robotsVerdict(parsed, token, path) {
  const t = token.toLowerCase();
  let groups = parsed.groups.filter(g => g.agents.includes(t));
  let matchedBy = token;
  if (!groups.length) { groups = parsed.groups.filter(g => g.agents.includes('*')); matchedBy = groups.length ? '*' : null; }
  const rules = groups.flatMap(g => g.rules);
  let best = null;
  for (const r of rules) {
    if (!r.path) continue;
    if (!ruleMatches(r.path, path)) continue;
    const len = r.path.length;
    if (!best || len > best.len || (len === best.len && r.allow && !best.allow)) best = { ...r, len };
  }
  return { allowed: best ? best.allow : true, rule: best ? `${best.allow ? 'Allow' : 'Disallow'}: ${best.path}` : null, group: matchedBy };
}

/* ---------------- page analysis ---------------- */

export const decode = s => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#0?39;|&apos;/g, "'").replace(/&#x27;/g, "'").replace(/&nbsp;/g, ' ').replace(/&mdash;/g, '—').replace(/&ndash;/g, '–').replace(/&rsquo;/g, '’').replace(/&lsquo;/g, '‘').replace(/&hellip;/g, '…').replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n));
export const attr = (tag, name) => { const m = tag.match(new RegExp(`\\s${name}\\s*=\\s*("([^"]*)"|'([^']*)'|([^\\s>]+))`, 'i')); return m ? decode(m[2] ?? m[3] ?? m[4] ?? '') : null; };

function metaContent(html, key, val) {
  for (const tag of html.match(/<meta\b[^>]*>/gi) || []) if ((attr(tag, key) || '').toLowerCase() === val) return attr(tag, 'content');
  return null;
}

function schemaTypes(node, out) {
  if (Array.isArray(node)) { node.forEach(n => schemaTypes(n, out)); return; }
  if (!node || typeof node !== 'object') return;
  const t = node['@type'];
  if (t) (Array.isArray(t) ? t : [t]).forEach(x => out.add(String(x)));
  if (node['@graph']) schemaTypes(node['@graph'], out);
  for (const k of ['mainEntity', 'publisher', 'author', 'itemListElement', 'about']) if (node[k] && typeof node[k] === 'object') schemaTypes(node[k], out);
}

export function analyzePage(html, pageUrl) {
  const head = (html.match(/<head\b[\s\S]*?<\/head>/i) || [html])[0];
  const title = decode(((html.match(/<title\b[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || '').replace(/\s+/g, ' ').trim()) || null;
  const canonicalTag = (head.match(/<link\b[^>]*rel\s*=\s*["']?canonical["']?[^>]*>/i) || [])[0];
  const lang = attr((html.match(/<html\b[^>]*>/i) || [''])[0], 'lang');

  const jsonld = []; const types = new Set(); let jsonldErrors = 0;
  for (const m of html.matchAll(/<script\b[^>]*type\s*=\s*["']?application\/ld\+json["']?[^>]*>([\s\S]*?)<\/script>/gi)) {
    try { const data = JSON.parse(m[1].trim()); jsonld.push(data); schemaTypes(data, types); } catch { jsonldErrors++; }
  }
  const microdata = (html.match(/\sitemtype\s*=/gi) || []).length;

  const body = (html.match(/<body\b[\s\S]*$/i) || [html])[0];
  const visible = body.replace(/<(script|style|noscript|svg|template|iframe)\b[\s\S]*?<\/\1>/gi, ' ').replace(/<[^>]+>/g, ' ');
  const text = decode(visible).replace(/\s+/g, ' ').trim();
  const words = text ? text.split(' ').filter(w => /[\p{L}\p{N}]/u.test(w)).length : 0;

  const h1s = [...html.matchAll(/<h1\b[^>]*>([\s\S]*?)<\/h1>/gi)].map(m => decode(m[1].replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim());
  const imgs = html.match(/<img\b[^>]*>/gi) || [];
  const host = new URL(pageUrl).host;
  let internal = 0, external = 0;
  for (const a of html.match(/<a\b[^>]*href\s*=[^>]*>/gi) || []) {
    const href = attr(a, 'href'); if (!href || /^(#|mailto:|tel:|javascript:)/i.test(href)) continue;
    try { new URL(href, pageUrl).host === host ? internal++ : external++; } catch {}
  }
  const appShell = /<div[^>]+id=["'](root|app|__next|__nuxt)["'][^>]*>\s*<\/div>/i.test(html);

  return {
    title, description: metaContent(html, 'name', 'description'),
    robotsMeta: metaContent(html, 'name', 'robots'),
    canonical: canonicalTag ? attr(canonicalTag, 'href') : null,
    lang, viewport: !!metaContent(html, 'name', 'viewport'),
    ogTitle: metaContent(html, 'property', 'og:title'), ogDescription: metaContent(html, 'property', 'og:description'),
    ogImage: metaContent(html, 'property', 'og:image'), siteName: metaContent(html, 'property', 'og:site_name'),
    favicon: (() => { const t = (head.match(/<link\b[^>]*rel\s*=\s*["'][^"']*icon[^"']*["'][^>]*>/i) || [])[0]; try { return new URL(t ? attr(t, 'href') : '/favicon.ico', pageUrl).href; } catch { return null; } })(),
    h1s, h2Count: (html.match(/<h2\b/gi) || []).length,
    words, htmlBytes: Buffer.byteLength(html), textRatio: html.length ? +(text.length / html.length * 100).toFixed(1) : 0,
    schemaTypes: [...types], jsonldBlocks: jsonld.length, jsonldErrors, microdata,
    images: imgs.length, imagesNoAlt: imgs.filter(t => attr(t, 'alt') === null).length,
    internalLinks: internal, externalLinks: external, appShell,
    excerpt: text.slice(0, 300),
  };
}

/* ---------------- llms.txt ---------------- */

export function checkLlms(txt) {
  const lines = txt.split(/\r?\n/);
  const first = lines.find(l => l.trim());
  const links = [...txt.matchAll(/\[([^\]]+)\]\(([^)\s]+)\)/g)];
  return {
    h1: !!first && /^#\s+\S/.test(first),
    title: first && /^#\s+/.test(first) ? first.replace(/^#\s+/, '').trim() : null,
    summary: lines.some(l => /^>\s*\S/.test(l)),
    sections: lines.filter(l => /^##\s+\S/.test(l)).map(l => l.replace(/^##\s+/, '').trim()),
    links: links.length,
    optional: lines.some(l => /^##\s+optional\b/i.test(l)),
    lines: lines.length,
  };
}

async function fetchText(u, max = 300_000) {
  try {
    const r = await get(u, { ua: UA_SELF, max });
    return r;
  } catch (e) { return { url: u, status: 0, headers: {}, text: '', error: e.message }; }
}

export const looksHtml = (r) => /text\/html/i.test(r.headers['content-type'] || '') || /^\s*<(!doctype|html)/i.test(r.text);

/* ---------------- sitemap ---------------- */

async function sitemapUrls(origin, robotsSitemaps) {
  const candidates = [...robotsSitemaps, `${origin}/sitemap.xml`, `${origin}/sitemap_index.xml`];
  for (const sm of [...new Set(candidates)]) {
    const r = await fetchText(sm, 5_000_000);
    if (r.status !== 200 || !/<(urlset|sitemapindex)\b/i.test(r.text)) continue;
    let locs = [...r.text.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map(m => decode(m[1]));
    let index = false;
    if (/<sitemapindex\b/i.test(r.text)) {
      index = true;
      const child = locs.find(l => /post|page/i.test(l)) || locs[0];
      const c = child ? await fetchText(child, 5_000_000) : null;
      locs = c && c.status === 200 ? [...c.text.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)].map(m => decode(m[1])) : [];
    }
    return { url: sm, found: true, index, count: locs.length, sample: locs.slice(0, 300) };
  }
  return { url: `${origin}/sitemap.xml`, found: false, count: 0, sample: [] };
}

/* ---------------- main ---------------- */

function normalise(input) {
  let s = String(input || '').trim();
  if (!s) throw new UserError('Enter a website address.');
  if (!/^https?:\/\//i.test(s)) s = 'https://' + s;
  try { return new URL(s).href; } catch { throw new UserError("That doesn't look like a website address."); }
}

export async function scan(input, parts) {
  const want = new Set(parts);
  const startUrl = normalise(input);
  const out = { input: startUrl, checkedAt: new Date().toISOString() };

  const page = await get(startUrl);
  const finalUrl = new URL(page.url);
  const origin = finalUrl.origin;
  const path = finalUrl.pathname + finalUrl.search;
  out.finalUrl = page.url; out.status = page.status; out.redirects = page.hops; out.https = finalUrl.protocol === 'https:';
  out.xRobotsTag = page.headers['x-robots-tag'] || null;
  out.server = page.headers['server'] || null;

  if (want.has('page')) out.page = looksHtml(page) ? analyzePage(page.text, page.url) : null;

  let robots = null;
  if (want.has('robots') || want.has('bots') || want.has('sitemap') || want.has('pages')) {
    const r = await fetchText(`${origin}/robots.txt`, 500_000);
    const ok = r.status === 200 && !looksHtml(r);
    robots = { url: `${origin}/robots.txt`, status: r.status, found: ok, text: ok ? r.text.slice(0, 20000) : '', parsed: parseRobots(ok ? r.text : '') };
    if (want.has('robots') || want.has('bots')) {
      out.robots = { url: robots.url, status: robots.status, found: robots.found, text: robots.text, sitemaps: robots.parsed.sitemaps };
      out.bots = BOTS.map(b => {
        const home = robotsVerdict(robots.parsed, b.token, '/');
        const here = robotsVerdict(robots.parsed, b.token, path);
        return { token: b.token, owner: b.owner, use: b.use, label: b.label, uaOnly: !b.ua, robots: { home, page: here } };
      });
    }
  }

  const jobs = [];
  if (want.has('bots')) {
    jobs.push((async () => {
      const results = await Promise.all(BOTS.map(async b => {
        if (!b.ua) return null;
        try { const r = await get(page.url, { ua: b.ua, body: false }); return r.status; } catch { return 0; }
      }));
      out.bots.forEach((b, i) => { b.serverStatus = results[i]; });
      out.browserStatus = page.status;
    })());
  }
  if (want.has('llms')) {
    jobs.push((async () => {
      const [a, f] = await Promise.all([fetchText(`${origin}/llms.txt`), fetchText(`${origin}/llms-full.txt`, 50_000)]);
      const ok = a.status === 200 && !looksHtml(a) && a.text.trim().length > 0;
      out.llms = {
        url: `${origin}/llms.txt`, status: a.status, found: ok, contentType: a.headers['content-type'] || null,
        bytes: ok ? Buffer.byteLength(a.text) : 0, text: ok ? a.text.slice(0, 30000) : '', check: ok ? checkLlms(a.text) : null,
        full: { url: `${origin}/llms-full.txt`, found: f.status === 200 && !looksHtml(f) && f.text.trim().length > 0 },
      };
    })());
  }
  if (want.has('sitemap') || want.has('pages')) {
    jobs.push((async () => { out.sitemap = await sitemapUrls(origin, robots ? robots.parsed.sitemaps : []); })());
  }
  await Promise.all(jobs);

  if (want.has('pages')) {
    const home = looksHtml(page) ? analyzePage(page.text, page.url) : null;
    out.site = { origin, title: home?.siteName || home?.ogTitle || home?.title, description: home?.description || home?.ogDescription, homeTitle: home?.title };
    let urls = (out.sitemap?.sample || []).filter(u => { try { return new URL(u).host === finalUrl.host; } catch { return false; } });
    if (!urls.length && looksHtml(page)) {
      const seen = new Set();
      for (const a of page.text.match(/<a\b[^>]*href\s*=[^>]*>/gi) || []) {
        try { const u = new URL(attr(a, 'href'), page.url); u.hash = ''; if (u.host === finalUrl.host && !seen.has(u.href)) seen.add(u.href); } catch {}
      }
      urls = [...seen];
    }
    urls = urls.filter(u => !/\.(jpg|jpeg|png|gif|webp|svg|pdf|xml|css|js)(\?|$)/i.test(u)).slice(0, 40);
    const pages = [];
    for (let i = 0; i < urls.length; i += 8) {
      const batch = await Promise.all(urls.slice(i, i + 8).map(async u => {
        try {
          const r = await get(u, { max: 400_000 });
          if (r.status !== 200 || !looksHtml(r)) return null;
          const a = analyzePage(r.text, r.url);
          if (a.robotsMeta && /noindex/i.test(a.robotsMeta)) return null;
          return { url: r.url, title: a.title, description: a.description || a.ogDescription };
        } catch { return null; }
      }));
      pages.push(...batch.filter(Boolean));
    }
    out.pages = pages;
    out.pagesTotal = out.sitemap?.count || urls.length;
  }
  return out;
}

const ALL = ['page', 'robots', 'llms', 'sitemap', 'bots'];

export default async function handler(req, res) {
  const q = req.query || Object.fromEntries(new URL(req.url, 'http://x').searchParams);
  const parts = String(q.parts || ALL.join(',')).split(',').map(s => s.trim()).filter(p => [...ALL, 'pages'].includes(p));
  res.setHeader('content-type', 'application/json; charset=utf-8');
  res.setHeader('cache-control', 'public, s-maxage=300, max-age=0');
  try {
    const data = await scan(q.url, parts.length ? parts : ALL);
    res.statusCode = 200; res.end(JSON.stringify(data));
  } catch (e) {
    const user = e instanceof UserError;
    res.statusCode = user ? 400 : 500;
    res.end(JSON.stringify({ error: user ? e.message : 'Something went wrong while checking that site. Try again in a minute.' }));
    if (!user) console.error(e);
  }
}

export const config = { maxDuration: 30 };

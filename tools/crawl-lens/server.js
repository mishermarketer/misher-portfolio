// Crawl Lens: prototype crawler service.
// Serves the page in ./public and one streaming endpoint, POST /api/scan, which sends
// newline-delimited JSON events while it fetches, renders and checks a page.
//
//   npm install && npm start           -> http://localhost:4180/crawl-lens.html
//   PSI_API_KEY=...  npm start         -> use your own PageSpeed Insights quota
//   ALLOW_PRIVATE=1  npm start         -> also scan localhost / private-network URLs

import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { lookup } from 'node:dns/promises';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';
import { chromium } from 'playwright-core';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT || 4180);
const ALLOW_PRIVATE = process.env.ALLOW_PRIVATE === '1';
const PSI_KEY = process.env.PSI_API_KEY || '';
const VIEW_W = 1280, VIEW_H = 800, MAX_SHOT_H = 7000, MAX_FOLLOW = 25;

const UA_USER = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const UA_BOT = 'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Googlebot/2.1; +http://www.google.com/bot.html) Chrome/131.0.0.0 Safari/537.36';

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
function isPrivateHostLiteral(host) {
  const h = host.replace(/^\[|\]$/g, '').toLowerCase();
  return h === 'localhost' || h.endsWith('.localhost') || h.endsWith('.local') || h.endsWith('.internal') || (net.isIP(h) && isPrivateIp(h));
}
async function assertPublicUrl(u) {
  const url = new URL(u);
  if (!/^https?:$/.test(url.protocol)) throw new Error('Only http and https addresses can be scanned.');
  if (ALLOW_PRIVATE) return url;
  const host = url.hostname.replace(/^\[|\]$/g, '');
  if (isPrivateHostLiteral(host)) throw new Error('That address is on a private network. Start the server with ALLOW_PRIVATE=1 to scan local sites.');
  const addrs = net.isIP(host) ? [{ address: host }] : await lookup(host, { all: true });
  if (!addrs.length || addrs.some(a => isPrivateIp(a.address))) throw new Error('That address resolves to a private network, which this scanner does not reach.');
  return url;
}

/* ---------------- plain HTTP fetching ---------------- */

async function readCapped(res, max) {
  if (!res.body) return '';
  const reader = res.body.getReader();
  const chunks = []; let n = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value); n += value.length;
    if (n > max) { await reader.cancel().catch(() => {}); break; }
  }
  return { text: new TextDecoder().decode(Buffer.concat(chunks)), bytes: n };
}

async function fetchChain(startUrl, ua, { maxBytes = 5e6, timeout = 15000 } = {}) {
  const chain = []; let url = startUrl; const t0 = performance.now();
  for (let i = 0; i < 10; i++) {
    await assertPublicUrl(url);
    const res = await fetch(url, {
      redirect: 'manual', signal: AbortSignal.timeout(timeout),
      headers: { 'user-agent': ua, accept: 'text/html,application/xhtml+xml,*/*;q=0.8', 'accept-language': 'en-US,en;q=0.9' },
    });
    const ttfb = Math.round(performance.now() - t0);
    chain.push({ url, status: res.status });
    const loc = res.headers.get('location');
    if (res.status >= 300 && res.status < 400 && loc) {
      url = new URL(loc, url).href;
      await res.body?.cancel().catch(() => {});
      continue;
    }
    const { text, bytes } = (await readCapped(res, maxBytes)) || { text: '', bytes: 0 };
    return { finalUrl: url, status: res.status, chain, headers: Object.fromEntries(res.headers), body: text, bytes, ttfb, ms: Math.round(performance.now() - t0) };
  }
  throw new Error('More than 10 redirects in a row.');
}

/* ---------------- robots.txt ---------------- */

function parseRobots(txt) {
  const groups = []; const sitemaps = []; let cur = null; let lastWasAgent = false;
  for (let line of txt.split(/\r?\n/)) {
    line = line.replace(/#.*/, '').trim();
    if (!line) continue;
    const i = line.indexOf(':'); if (i < 0) continue;
    const k = line.slice(0, i).trim().toLowerCase(); const v = line.slice(i + 1).trim();
    if (k === 'user-agent') {
      if (!cur || !lastWasAgent) { cur = { agents: [], rules: [] }; groups.push(cur); }
      cur.agents.push(v.toLowerCase()); lastWasAgent = true; continue;
    }
    lastWasAgent = false;
    if (k === 'sitemap') { sitemaps.push(v); continue; }
    if (cur && (k === 'allow' || k === 'disallow')) cur.rules.push({ allow: k === 'allow', path: v });
  }
  return { groups, sitemaps };
}
function robotsVerdict(robots, agent, pathAndQuery) {
  let g = robots.groups.filter(x => x.agents.some(a => a !== '*' && agent.includes(a)));
  if (!g.length) g = robots.groups.filter(x => x.agents.includes('*'));
  let best = null;
  for (const r of g.flatMap(x => x.rules)) {
    if (!r.path) continue;
    const re = new RegExp('^' + r.path.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replace(/\*/g, '.*').replace(/\\\$$/, '$'));
    if (re.test(pathAndQuery) && (!best || r.path.length > best.path.length || (r.path.length === best.path.length && r.allow))) best = r;
  }
  return { allowed: !best || best.allow, rule: best ? `${best.allow ? 'Allow' : 'Disallow'}: ${best.path}` : null };
}

/* ---------------- page extraction (runs inside Chrome) ---------------- */

function extractPage({ base, withRects }) {
  const B = base || document.baseURI;
  const hostOf = h => { try { return new URL(h).hostname.replace(/^www\./, ''); } catch { return ''; } };
  const baseHost = hostOf(B);
  const clean = s => (s || '').replace(/\s+/g, ' ').trim();
  const abs = h => { try { const u = new URL(h, B); u.hash = ''; return u.href; } catch { return null; } };
  let nid = 0;
  const add = (el, o) => {
    o.id = nid++;
    if (withRects) {
      const r = el.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) o.hidden = true;
      else Object.assign(o, { x: Math.round(r.left + scrollX), y: Math.round(r.top + scrollY), w: Math.round(r.width), h: Math.round(r.height) });
    }
    return o;
  };

  const links = [];
  for (const a of document.querySelectorAll('a')) {
    if (links.length >= 1500) break;
    const raw = a.getAttribute('href');
    const text = clean(a.innerText || a.textContent || a.getAttribute('aria-label') || a.querySelector('img')?.getAttribute('alt')).slice(0, 120);
    const rel = (a.getAttribute('rel') || '').toLowerCase();
    if (raw === null || raw.trim() === '' || raw.trim() === '#' || /^javascript:/i.test(raw)) {
      if (text) links.push(add(a, { kind: 'jslink', text, href: null }));
      continue;
    }
    if (/^(mailto|tel|sms|data):/i.test(raw.trim())) continue;
    const href = abs(raw.trim());
    if (!href || !/^https?:/.test(href)) continue;
    links.push(add(a, { kind: hostOf(href) === baseHost ? 'link' : 'ext', href, text, nofollow: rel.includes('nofollow') }));
  }
  for (const el of document.querySelectorAll('[onclick]:not(a), [role="link"]:not(a)')) {
    if (links.length >= 1600) break;
    const text = clean(el.innerText || el.textContent).slice(0, 120);
    if (text) links.push(add(el, { kind: 'jslink', text, href: null }));
  }

  const headings = [...document.querySelectorAll('h1,h2,h3,h4')].slice(0, 200)
    .map(h => add(h, { kind: 'heading', level: +h.tagName[1], text: clean(h.innerText || h.textContent).slice(0, 140) }));
  const images = [...document.images].slice(0, 400).map(img => add(img, {
    kind: 'image', src: abs(img.currentSrc || img.getAttribute('src') || ''), alt: img.getAttribute('alt'),
    dims: img.hasAttribute('width') && img.hasAttribute('height'), lazy: (img.getAttribute('loading') || '').toLowerCase() === 'lazy',
  }));
  const blocks = !withRects ? [] : [...document.querySelectorAll('p,li,h1,h2,h3,h4,h5,h6,td,blockquote,dd,figcaption')]
    .map(e => [e, clean(e.innerText)]).filter(([, t]) => t.length >= 40).slice(0, 500)
    .map(([e, t]) => add(e, { kind: 'block', text: t.slice(0, 300) }));

  const hiddenText = [];
  if (withRects && document.body) {
    for (const e of document.body.querySelectorAll('*')) {
      if (hiddenText.length >= 20) break;
      if (/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|OPTION|SELECT|IFRAME|svg|SVG)$/.test(e.tagName)) continue;
      const own = clean([...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' '));
      if (own.length < 40) continue;
      const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
      let why = null;
      if (!e.getClientRects().length) { if (own.length >= 120) why = 'display:none on it or a parent'; } // short hidden bits are usually menus and tooltips
      else if (cs.visibility === 'hidden') why = 'visibility:hidden';
      else if (+cs.opacity === 0) why = 'opacity:0';
      else if (parseFloat(cs.fontSize) < 3) why = 'font-size under 3px';
      else if (r.right < -100 || r.bottom < -100 || r.left > innerWidth + 3000) why = 'positioned off-screen';
      else if (cs.color === cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)') why = 'text colour matches its background';
      if (why) hiddenText.push({ text: own.slice(0, 200), why, tag: e.tagName.toLowerCase() });
    }
  }

  const metaC = sel => document.querySelector(sel)?.getAttribute('content') ?? null;
  const headBlocking = [
    ...[...document.querySelectorAll('head script[src]:not([async]):not([defer]):not([type="module"])')].map(s => abs(s.getAttribute('src'))),
    ...[...document.querySelectorAll('head link[rel="stylesheet" i]:not([media="print"])')].map(l => abs(l.getAttribute('href'))),
  ].filter(Boolean);
  const text = document.body ? (document.body.innerText || document.body.textContent || '') : '';
  return {
    title: clean(document.title),
    metaDesc: metaC('meta[name="description" i]'),
    robots: [metaC('meta[name="robots" i]'), metaC('meta[name="googlebot" i]')].filter(Boolean).join(', ') || null,
    canonicals: [...document.querySelectorAll('link[rel="canonical" i]')].map(l => abs(l.getAttribute('href'))),
    lang: document.documentElement.getAttribute('lang'),
    viewport: metaC('meta[name="viewport" i]'),
    hreflang: document.querySelectorAll('link[rel="alternate" i][hreflang]').length,
    jsonLd: document.querySelectorAll('script[type="application/ld+json" i]').length,
    text: text.slice(0, 400000),
    words: (text.match(/\S+/g) || []).length,
    domNodes: document.getElementsByTagName('*').length,
    headBlocking, links, headings, images, blocks, hiddenText,
    docHeight: withRects ? Math.max(document.documentElement.scrollHeight, document.body?.scrollHeight || 0) : 0,
  };
}

/* ---------------- Chrome ---------------- */

let browserP = null;
function getBrowser() {
  if (!browserP) {
    const opts = { headless: true };
    if (process.env.CHROME_PATH) opts.executablePath = process.env.CHROME_PATH; else opts.channel = 'chrome';
    browserP = chromium.launch(opts).then(b => { b.on('disconnected', () => { browserP = null; }); return b; }).catch(e => { browserP = null; throw new Error('Could not start Chrome. Install Google Chrome or set CHROME_PATH. (' + e.message.split('\n')[0] + ')'); });
  }
  return browserP;
}
async function guard(ctx) {
  if (ALLOW_PRIVATE) return;
  await ctx.route('**/*', route => {
    let h = ''; try { h = new URL(route.request().url()).hostname; } catch {}
    return isPrivateHostLiteral(h) ? route.abort() : route.continue();
  });
}

const PERF_INIT = `(() => { window.__cl = { lcp: 0, cls: 0, lt: [] };
  const o = (type, fn) => { try { new PerformanceObserver(l => l.getEntries().forEach(fn)).observe({ type, buffered: true }); } catch (e) {} };
  o('largest-contentful-paint', e => { window.__cl.lcp = e.startTime; });
  o('layout-shift', e => { if (!e.hadRecentInput) window.__cl.cls += e.value; });
  o('longtask', e => { window.__cl.lt.push([e.startTime, e.duration]); });
})();`;

async function renderLive(url, ua, { measure = false, shot = false } = {}) {
  const browser = await getBrowser();
  const ctx = await browser.newContext({ userAgent: ua, viewport: { width: VIEW_W, height: VIEW_H } });
  try {
    await guard(ctx);
    const page = await ctx.newPage();
    if (measure) await page.addInitScript(PERF_INIT);
    const reqs = [];
    page.on('requestfinished', r => { if (reqs.length < 400) reqs.push(r); });
    try { await page.goto(url, { waitUntil: 'load', timeout: 35000 }); }
    catch (e) { if (!/Timeout/i.test(e.message)) throw e; }
    await page.waitForLoadState('networkidle', { timeout: 6000 }).catch(() => {});
    const perf = measure ? await collectPerf(page, reqs, url) : null;
    if (shot) await autoScroll(page);
    const data = await page.evaluate(extractPage, { base: null, withRects: true });
    let shotBuf = null, shotH = 0;
    if (shot) {
      shotH = Math.min(Math.max(data.docHeight, VIEW_H), MAX_SHOT_H);
      shotBuf = await page.screenshot({ type: 'jpeg', quality: 62, fullPage: true, clip: { x: 0, y: 0, width: VIEW_W, height: shotH } });
    }
    return { data, perf, shotBuf, shotH, finalUrl: page.url() };
  } finally { await ctx.close().catch(() => {}); }
}

async function parseStatic(html, base) {
  const browser = await getBrowser();
  const ctx = await browser.newContext({ javaScriptEnabled: false, viewport: { width: VIEW_W, height: VIEW_H } });
  try {
    await ctx.route('**/*', r => r.abort());
    const page = await ctx.newPage();
    await page.setContent(html, { waitUntil: 'domcontentloaded', timeout: 15000 });
    return await page.evaluate(extractPage, { base, withRects: false });
  } finally { await ctx.close().catch(() => {}); }
}

async function renderPasted(html) {
  const browser = await getBrowser();
  const ctx = await browser.newContext({ javaScriptEnabled: false, viewport: { width: VIEW_W, height: VIEW_H } });
  try {
    await guard(ctx);
    const page = await ctx.newPage();
    await page.setContent(html, { waitUntil: 'load', timeout: 20000 }).catch(() => {});
    const data = await page.evaluate(extractPage, { base: 'https://pasted.example/', withRects: true });
    const shotH = Math.min(Math.max(data.docHeight, VIEW_H), MAX_SHOT_H);
    const shotBuf = await page.screenshot({ type: 'jpeg', quality: 62, fullPage: true, clip: { x: 0, y: 0, width: VIEW_W, height: shotH } });
    return { data, shotBuf, shotH };
  } finally { await ctx.close().catch(() => {}); }
}

async function autoScroll(page) {
  await page.evaluate(async (max) => {
    const step = innerHeight * 0.9;
    for (let y = 0; y < Math.min(document.documentElement.scrollHeight, max); y += step) {
      scrollTo(0, y); await new Promise(r => setTimeout(r, 90));
    }
    scrollTo(0, 0); await new Promise(r => setTimeout(r, 250));
  }, MAX_SHOT_H).catch(() => {});
}

/* ---------------- performance ---------------- */

function erf(x) {
  const s = Math.sign(x); x = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * x);
  return s * (1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x));
}
// Lighthouse's log-normal scoring curve: value at p10 scores 0.9, value at median scores 0.5.
function lnScore(v, p10, median) {
  if (v <= 0) return 1;
  const z = Math.log(v / median) * 0.9061938024368232 / -Math.log(p10 / median);
  return Math.min(1, Math.max(0, (1 - erf(z)) / 2));
}

async function collectPerf(page, reqs, pageUrl) {
  const read = () => page.evaluate(() => {
    const n = performance.getEntriesByType('navigation')[0] || {};
    const fcp = performance.getEntriesByName('first-contentful-paint')[0]?.startTime || 0;
    const c = window.__cl || { lcp: 0, cls: 0, lt: [] };
    const tbt = c.lt.filter(([s]) => s >= fcp).reduce((a, [, d]) => a + Math.max(0, d - 50), 0);
    return { ttfb: n.responseStart || 0, fcp, lcp: c.lcp || fcp, cls: c.cls, tbt, dcl: n.domContentLoadedEventEnd || 0, load: n.loadEventEnd || 0 };
  });
  let t = await read();
  if (!t.fcp) { await page.waitForTimeout(800); t = await read(); }
  const site = new URL(pageUrl).hostname.split('.').slice(-2).join('.');
  const res = await Promise.all(reqs.map(async r => {
    const s = await r.sizes().catch(() => null);
    const resp = await r.response().catch(() => null);
    const headers = resp ? await resp.allHeaders().catch(() => ({})) : {};
    return { url: r.url(), type: r.resourceType(), bytes: s ? s.responseBodySize : 0, enc: headers['content-encoding'] || '' };
  }));
  const bytes = res.reduce((a, r) => a + r.bytes, 0);
  const hosts = new Set(res.map(r => { try { return new URL(r.url).hostname; } catch { return ''; } }).filter(h => h && !h.endsWith(site)));

  const s = {
    fcp: lnScore(t.fcp, 934, 1600), lcp: lnScore(t.lcp, 1200, 2400),
    tbt: lnScore(t.tbt, 150, 350), cls: lnScore(t.cls, 0.1, 0.25),
  };
  // Chrome occasionally reports no paint timing (e.g. on a cold start); never score zeros as a perfect page.
  const score = t.fcp ? Math.round((s.fcp * 10 + s.lcp * 25 + s.tbt * 30 + s.cls * 25) / 90 * 100) : null;

  const opps = [];
  const big = res.filter(r => r.type === 'image' && r.bytes > 150e3).sort((a, b) => b.bytes - a.bytes);
  if (big.length) opps.push({ title: `${big.length} image${big.length > 1 ? 's are' : ' is'} over 150 KB`, where: big.slice(0, 5).map(r => `${r.url.split('?')[0].slice(-70)} (${kb(r.bytes)})`), fix: 'Serve WebP or AVIF, resize to the size it is shown at, and compress. Use srcset so phones get smaller files.', save: kb(big.reduce((a, r) => a + r.bytes * 0.6, 0)) });
  const unz = res.filter(r => ['document', 'script', 'stylesheet'].includes(r.type) && r.bytes > 10e3 && !r.enc);
  if (unz.length) opps.push({ title: `${unz.length} text file${unz.length > 1 ? 's are' : ' is'} sent uncompressed`, where: unz.slice(0, 5).map(r => r.url.split('?')[0].slice(-80)), fix: 'Turn on Brotli or gzip on the server or CDN for HTML, CSS and JS.' });
  return { metrics: { ...t, requests: res.length, bytes, thirdParty: hosts.size }, sub: s, score, opps };
}
const kb = b => b > 1e6 ? (b / 1e6).toFixed(1) + ' MB' : Math.round(b / 1e3) + ' KB';

function perfOpportunities(perf, ren) {
  const m = perf.metrics; const o = perf.opps;
  if (ren.headBlocking.length) o.push({ title: `${ren.headBlocking.length} render-blocking file${ren.headBlocking.length > 1 ? 's' : ''} in <head>`, where: ren.headBlocking.slice(0, 6).map(u => u.split('?')[0].slice(-80)), fix: 'Add defer to scripts that do not need to run before first paint, inline the critical CSS and load the rest without blocking.' });
  const noDims = ren.images.filter(i => !i.hidden && !i.dims);
  if (noDims.length) o.push({ title: `${noDims.length} image${noDims.length > 1 ? 's have' : ' has'} no width and height`, where: noDims.slice(0, 5).map(i => (i.src || '').split('?')[0].slice(-70)), fix: 'Set width and height (or aspect-ratio in CSS) so the browser saves space before the image loads. This cuts layout shift (CLS).', els: noDims.map(i => i.id) });
  const eager = ren.images.filter(i => !i.hidden && i.y > VIEW_H * 1.2 && !i.lazy);
  if (eager.length > 2) o.push({ title: `${eager.length} below-the-fold images load straight away`, where: eager.slice(0, 5).map(i => (i.src || '').split('?')[0].slice(-70)), fix: 'Add loading="lazy" to images the visitor has to scroll to see. Keep the hero image eager.', els: eager.map(i => i.id) });
  if (ren.domNodes > 1500) o.push({ title: `Large DOM: ${ren.domNodes.toLocaleString()} elements`, where: [], fix: 'Over about 1,500 elements slows style and layout work. Trim wrapper divs, paginate long lists and render off-screen widgets on demand.' });
  if (m.ttfb > 800) o.push({ title: `Slow server response (${Math.round(m.ttfb)} ms)`, where: [], fix: 'Cache the HTML at a CDN edge, speed up database queries, or serve the page statically.' });
  if (m.thirdParty > 8) o.push({ title: `${m.thirdParty} third-party domains`, where: [], fix: 'Each third-party host costs a DNS lookup and connection. Remove tags you no longer use and load the rest after the page is interactive.' });
  if (m.bytes > 3e6) o.push({ title: `Heavy page: ${kb(m.bytes)} transferred`, where: [], fix: 'Aim for under 2 MB. Images and JS bundles are usually the biggest wins.' });
}

async function runPsi(url) {
  const qs = new URLSearchParams({ url, strategy: 'mobile' });
  ['performance', 'accessibility', 'best-practices', 'seo'].forEach(c => qs.append('category', c));
  if (PSI_KEY) qs.set('key', PSI_KEY);
  const r = await fetch('https://www.googleapis.com/pagespeedonline/v5/runPagespeed?' + qs, { signal: AbortSignal.timeout(90000) });
  const j = await r.json();
  if (!r.ok) {
    const msg = j?.error?.message || `PageSpeed Insights returned ${r.status}`;
    throw new Error(/quota/i.test(msg) && !PSI_KEY ? 'Google’s shared free quota is used up. Add your own free key: PSI_API_KEY=… npm start' : msg);
  }
  const cats = j.lighthouseResult?.categories || {};
  const field = j.loadingExperience?.metrics || {};
  const fm = k => field[k] ? { p75: field[k].percentile, cat: field[k].category } : null;
  return {
    scores: Object.fromEntries(Object.entries(cats).map(([k, v]) => [k, Math.round((v.score || 0) * 100)])),
    field: { lcp: fm('LARGEST_CONTENTFUL_PAINT_MS'), inp: fm('INTERACTION_TO_NEXT_PAINT'), cls: fm('CUMULATIVE_LAYOUT_SHIFT_SCORE') },
    fieldScope: j.loadingExperience?.origin_fallback ? 'origin' : 'page',
  };
}

/* ---------------- crawlability ---------------- */

function metaRobotsRaw(html) {
  const out = [];
  for (const t of html.match(/<meta\b[^>]*>/gi) || []) {
    if (/name\s*=\s*["']?(robots|googlebot)\b/i.test(t)) { const c = t.match(/content\s*=\s*["']([^"']*)/i); if (c) out.push(c[1]); }
  }
  return out.join(', ');
}

async function checkSitemap(origin, robots, pageUrl) {
  const candidates = robots?.sitemaps?.length ? robots.sitemaps.slice(0, 2) : [origin + '/sitemap.xml'];
  const variants = new Set([pageUrl, pageUrl.replace(/\/$/, ''), pageUrl.endsWith('/') ? pageUrl : pageUrl + '/']);
  const has = xml => [...variants].some(v => xml.includes('<loc>' + v + '</loc>') || xml.includes('<loc><![CDATA[' + v + ']]></loc>'));
  for (const sm of candidates) {
    try {
      const r = await fetchChain(sm, UA_BOT, { maxBytes: 8e6, timeout: 12000 });
      if (r.status !== 200) continue;
      if (has(r.body)) return { found: true, listed: true, url: sm };
      if (/<sitemapindex/i.test(r.body)) {
        const kids = [...r.body.matchAll(/<loc>\s*(?:<!\[CDATA\[)?([^<\]]+)/gi)].map(m => m[1].trim()).slice(0, 6);
        for (const k of kids) {
          const c = await fetchChain(k, UA_BOT, { maxBytes: 8e6, timeout: 12000 }).catch(() => null);
          if (c && c.status === 200 && has(c.body)) return { found: true, listed: true, url: k };
        }
        return { found: true, listed: false, url: sm, partial: kids.length >= 6 };
      }
      return { found: true, listed: false, url: sm };
    } catch {}
  }
  return { found: false, listed: false };
}

async function crawlInternal(links, robots, selfUrl, emit) {
  const seen = new Set([selfUrl]); const queue = [];
  for (const l of links) {
    if (l.kind !== 'link' || !l.href || seen.has(l.href)) continue;
    if (/\.(jpe?g|png|gif|webp|avif|svg|zip|mp4|mp3|css|js)(\?|$)/i.test(l.href)) continue;
    seen.add(l.href); queue.push(l.href);
    if (queue.length >= MAX_FOLLOW) break;
  }
  const nodes = [];
  const worker = async () => {
    while (queue.length) {
      const href = queue.shift();
      const u = new URL(href);
      const rv = robots ? robotsVerdict(robots, 'googlebot', u.pathname + u.search) : { allowed: true };
      let node;
      if (!rv.allowed) node = { href, status: 0, blocked: true, rule: rv.rule };
      else {
        try {
          const r = await fetchChain(href, UA_USER, { maxBytes: 400e3, timeout: 12000 });
          const robotsTxt = (metaRobotsRaw(r.body) + ' ' + (r.headers['x-robots-tag'] || '')).toLowerCase();
          node = {
            href, status: r.status, redirected: r.chain.length > 1, finalUrl: r.finalUrl, ms: r.ms,
            title: ((r.body.match(/<title[^>]*>([\s\S]*?)<\/title>/i) || [])[1] || '').replace(/\s+/g, ' ').trim().slice(0, 100),
            noindex: robotsTxt.includes('noindex'),
          };
        } catch (e) { node = { href, status: 0, error: e.name === 'TimeoutError' ? 'Timed out' : e.message.slice(0, 80) }; }
      }
      nodes.push(node); emit({ type: 'node', ...node });
    }
  };
  await Promise.all([worker(), worker(), worker(), worker()]);
  return nodes;
}

function crawlReport({ main, raw, ren, robots, robotsStatus, sitemap, nodes, pasted }) {
  const issues = []; const passes = [];
  const add = (sev, title, where, fix, els) => issues.push({ sev, title, where, fix, els: els || [] });
  const pass = t => passes.push(t);
  const visibleLinks = ren.links.filter(l => !l.hidden);

  if (!pasted) {
    if (main.status !== 200) add('high', `Page returns HTTP ${main.status}`, main.finalUrl, main.status >= 500 ? 'The server is erroring. Google drops pages that keep returning 5xx. Check server logs.' : main.status === 404 || main.status === 410 ? 'Google will drop this URL. Restore the page or 301 it to the closest live page.' : 'Make the canonical version of this page return 200.');
    else pass('Page returns HTTP 200');
    if (main.chain.length > 2) add('medium', `Redirect chain with ${main.chain.length - 1} hops`, main.chain.map(c => `${c.status} ${c.url}`).join(' → '), 'Point the first URL straight at the final one, and update internal links to use the final URL.');
    else if (main.chain.length === 2) add('low', 'The URL you entered redirects', main.chain.map(c => `${c.status} ${c.url}`).join(' → '), 'Fine for typed URLs, but internal links and the sitemap should use the final URL.');

    if (robotsStatus >= 500) add('high', `robots.txt returns HTTP ${robotsStatus}`, '/robots.txt', 'Google treats a 5xx robots.txt as "block everything" and may stop crawling the whole site. Fix it so it returns 200 or 404.');
    else if (robots) {
      const u = new URL(main.finalUrl);
      const v = robotsVerdict(robots, 'googlebot', u.pathname + u.search);
      if (!v.allowed) add('high', 'robots.txt blocks Googlebot from this page', v.rule, 'Remove or narrow that Disallow rule. Blocked pages can still be indexed from links but without their content.');
      else pass('robots.txt allows Googlebot');
    } else pass('No robots.txt (everything is crawlable)');

    const xr = (main.headers['x-robots-tag'] || '').toLowerCase();
    if (xr.includes('noindex')) add('high', 'X-Robots-Tag header says noindex', `X-Robots-Tag: ${main.headers['x-robots-tag']}`, 'Remove the header from this URL in the server or CDN config if the page should rank.');
  }

  const rr = (ren.robots || '').toLowerCase(); const rw = (raw?.robots || '').toLowerCase();
  if (rr.includes('noindex') || rw.includes('noindex')) add('high', 'Meta robots says noindex', `<meta name="robots" content="${ren.robots || raw.robots}">`, 'Remove noindex if this page should appear in search.');
  else pass('No noindex directive');
  if (raw && rr !== rw) add('medium', 'JavaScript changes the robots meta tag', `In HTML: "${raw.robots || 'none'}" · after JS: "${ren.robots || 'none'}"`, 'Put the final robots tag in the server HTML. Google reads the first one it sees and may not wait for JS.');
  if (rr.includes('nofollow')) add('medium', 'Meta robots says nofollow', ren.robots, 'Google will not follow any link on this page. Remove nofollow unless that is intended.');

  const canon = ren.canonicals;
  if (!canon.length) add('medium', 'No canonical tag', '<head>', 'Add <link rel="canonical" href="…"> pointing to this page’s preferred URL, so duplicates (tracking parameters, http/https, trailing slash) fold into one.');
  else {
    if (canon.length > 1 && new Set(canon).size > 1) add('medium', `${canon.length} different canonical tags`, canon.join(' · '), 'Keep exactly one canonical tag. With conflicting ones Google ignores them all.');
    const self = (pasted ? null : main.finalUrl.split('#')[0]);
    if (self && canon[0] && canon[0].replace(/\/$/, '') !== self.replace(/\/$/, '')) add('medium', 'Canonical points to a different URL', `${canon[0]}`, 'This page asks Google to index the other URL instead. Fine for duplicates; if this page should rank on its own, point the canonical at itself.');
    else pass('Canonical is present');
    if (raw && raw.canonicals[0] !== canon[0]) add('medium', 'Canonical only appears or changes after JavaScript', `In HTML: ${raw.canonicals[0] || 'none'} · after JS: ${canon[0]}`, 'Output the canonical in the server-rendered HTML.');
  }

  if (!ren.title) add('high', 'Missing <title>', '<head>', 'Add a unique title of about 50–60 characters that leads with the main topic.');
  else if (ren.title.length > 65) add('low', `Title is ${ren.title.length} characters`, ren.title, 'Google cuts titles at about 600px (roughly 60 characters). Move the important words to the front.');
  else if (ren.title.length < 15) add('low', 'Title is very short', ren.title, 'Describe the page in 30–60 characters.');
  else pass('Title length is fine');
  if (!ren.metaDesc) add('low', 'No meta description', '<head>', 'Add a 140–160 character summary. Google may rewrite it, but it is used often enough to be worth writing.');
  const h1 = ren.headings.filter(h => h.level === 1);
  if (!h1.length) add('medium', 'No H1 heading', 'Page body', 'Give the page one H1 that states the main topic.');
  else if (h1.length > 1) add('low', `${h1.length} H1 headings`, h1.map(h => h.text).join(' · ').slice(0, 200), 'Use one H1 and H2s for sections.', h1.map(h => h.id));
  else pass('One H1');

  if (raw) {
    const ratio = ren.words ? raw.words / ren.words : 1;
    if (ren.words > 80 && ratio < 0.5) add('high', `Only ${Math.round(ratio * 100)}% of the text is in the HTML`, `${raw.words} words before JavaScript, ${ren.words} after`, 'Most content appears only after JavaScript runs. Google renders JS, but later and not always. Other crawlers and most AI bots do not. Server-render or pre-render the main content.');
    else if (ren.words > 80 && ratio < 0.8) add('medium', `${Math.round((1 - ratio) * 100)}% of the text needs JavaScript`, `${raw.words} words before JavaScript, ${ren.words} after`, 'Move key copy into the server HTML so it is crawlable without rendering.');
    else pass('Main text is in the HTML without JavaScript');
    const rawLinks = new Set(raw.links.filter(l => l.href).map(l => l.href));
    const jsOnly = visibleLinks.filter(l => l.kind === 'link' && !rawLinks.has(l.href));
    if (jsOnly.length > 3) add(jsOnly.length > 20 ? 'medium' : 'low', `${jsOnly.length} internal links only exist after JavaScript`, jsOnly.slice(0, 4).map(l => l.href).join(' · '), 'Render navigation and in-content links in the HTML so crawlers find them on the first pass.', jsOnly.map(l => l.id));
  }

  const jsl = visibleLinks.filter(l => l.kind === 'jslink');
  if (jsl.length) add('medium', `${jsl.length} clickable element${jsl.length > 1 ? 's' : ''} without a real link`, jsl.slice(0, 4).map(l => `“${l.text}”`).join(' · '), 'Google only follows <a href="/path">. Replace onclick handlers, href="#" and javascript: links with real URLs.', jsl.map(l => l.id));
  else pass('All links use real hrefs');
  const nf = visibleLinks.filter(l => l.kind === 'link' && l.nofollow);
  if (nf.length) add('low', `${nf.length} internal link${nf.length > 1 ? 's are' : ' is'} nofollow`, nf.slice(0, 4).map(l => l.href).join(' · '), 'Remove rel="nofollow" from links to your own pages. It stops link equity reaching them.', nf.map(l => l.id));
  if (ren.links.length > 400) add('low', `${ren.links.length} links on one page`, '', 'Very link-heavy pages spread equity thin. Trim boilerplate links.');

  if (nodes?.length) {
    const hrefEls = h => visibleLinks.filter(l => l.href === h).map(l => l.id);
    const refused = nodes.filter(n => [401, 403, 429].includes(n.status));
    const broken = nodes.filter(n => (n.status >= 400 && !refused.includes(n)) || n.error);
    const redir = nodes.filter(n => n.redirected && n.status < 400);
    const blocked = nodes.filter(n => n.blocked);
    const noidx = nodes.filter(n => n.noindex);
    if (refused.length) add('low', `${refused.length} linked page${refused.length > 1 ? 's' : ''} refused the scanner`, refused.map(n => `${n.status} ${n.href}`), 'These returned 401/403/429 to an automated request. Usually that is login walls or bot protection rather than a dead page, but check that Googlebot is not caught by the same rule (Search Console → URL Inspection).', refused.flatMap(n => hrefEls(n.href)));
    if (broken.length) add('high', `${broken.length} broken internal link${broken.length > 1 ? 's' : ''}`, broken.map(n => `${n.status || n.error} ${n.href}`), 'Update each link to a live URL, or 301 the dead URL to its replacement.', broken.flatMap(n => hrefEls(n.href)));
    else if (!refused.length) pass(`${nodes.length} internal links checked, none broken`);
    if (redir.length) add('low', `${redir.length} internal link${redir.length > 1 ? 's go' : ' goes'} through a redirect`, redir.map(n => `${n.href} → ${n.finalUrl}`), 'Link straight to the final URL to save crawl budget and keep link equity.', redir.flatMap(n => hrefEls(n.href)));
    if (blocked.length) add('medium', `${blocked.length} linked page${blocked.length > 1 ? 's are' : ' is'} blocked by robots.txt`, blocked.slice(0, 4).map(n => `${n.href} (${n.rule})`).join(' · '), 'Either unblock them or stop linking to them from crawlable pages.', blocked.flatMap(n => hrefEls(n.href)));
    if (noidx.length) add('low', `${noidx.length} linked page${noidx.length > 1 ? 's are' : ' is'} noindex`, noidx.slice(0, 4).map(n => n.href).join(' · '), 'Check these are meant to stay out of search.', noidx.flatMap(n => hrefEls(n.href)));
  }

  const noAlt = ren.images.filter(i => !i.hidden && i.alt === null);
  if (noAlt.length) add('low', `${noAlt.length} image${noAlt.length > 1 ? 's have' : ' has'} no alt attribute`, noAlt.slice(0, 4).map(i => (i.src || '').split('/').pop().slice(0, 50)).join(' · '), 'Describe meaningful images in alt text (it is how Google Images understands them); use alt="" on decorative ones.', noAlt.map(i => i.id));
  else pass('Every image has an alt attribute');
  if (!ren.lang) add('low', 'No lang attribute on <html>', '<html>', 'Add lang="en" (or your language) so search engines and screen readers know the language.');
  if (!ren.viewport) add('medium', 'No viewport meta tag', '<head>', 'Add <meta name="viewport" content="width=device-width, initial-scale=1">. Google indexes the mobile version.');
  if (ren.jsonLd) pass(`${ren.jsonLd} structured data block${ren.jsonLd > 1 ? 's' : ''} found`);
  else add('low', 'No structured data', '<head>', 'Add JSON-LD (Article, Product, Organization, FAQ…) for rich results and clearer entity signals.');

  if (sitemap) {
    if (!sitemap.found) add('low', 'No XML sitemap found', '/sitemap.xml and robots.txt', 'Publish a sitemap and list it in robots.txt with a Sitemap: line.');
    else if (!sitemap.listed) add('low', sitemap.partial ? 'Page not found in the first sitemaps checked' : 'Page is not in the sitemap', sitemap.url, 'List every indexable page in the sitemap with its canonical URL.');
    else pass('Page is listed in the sitemap');
  }

  const weight = { high: 15, medium: 7, low: 3 };
  const score = Math.max(0, 100 - issues.reduce((a, i) => a + weight[i.sev], 0));
  const order = { high: 0, medium: 1, low: 2 };
  issues.sort((a, b) => order[a.sev] - order[b.sev]);
  return { score, issues, passes };
}

/* ---------------- cloaking ---------------- */

const norm = s => (s || '').toLowerCase().replace(/\d+/g, '0').replace(/[^\p{L}\p{N}\s]/gu, ' ').replace(/\s+/g, ' ').trim();
function shingles(s, k = 4) {
  const w = norm(s).split(' ').filter(Boolean); const out = new Set();
  for (let i = 0; i + k <= w.length; i++) out.add(w.slice(i, i + k).join(' '));
  if (!out.size && w.length) out.add(w.join(' '));
  return out;
}
function jaccard(a, b) {
  if (!a.size && !b.size) return 1;
  let inter = 0; for (const x of a) if (b.has(x)) inter++;
  return inter / (a.size + b.size - inter);
}

function cloakReport({ uFetch, bFetch, uRaw, bRaw, uRen, bRen }) {
  if (uFetch.status < 400 && [401, 403, 429, 503].includes(bFetch.status)) {
    return {
      pct: null, blocked: true,
      verdict: { level: 'minor', label: 'Can’t test from outside', text: `The site answered our Googlebot request with HTTP ${bFetch.status} but served visitors normally. Sites like Wikipedia and many Cloudflare setups check that “Googlebot” really comes from Google’s IP addresses and block impostors. That is good bot protection, not cloaking, but it means this comparison cannot run.` },
      signals: [], botOnlyText: [], userOnlyBlocks: [], botOnlyLinks: [], userOnlyLinks: [], hiddenText: uRen.hiddenText,
      fixes: ['Nothing to fix from this test. To see exactly what Google gets, use Search Console → URL Inspection → View crawled page, and compare it with the live page.'],
      caveat: 'Only Google’s own crawler, from Google’s IP addresses, can see a page the way Google does when a site verifies bots by IP.',
    };
  }
  const sig = [];
  const s = (name, weight, user, bot, diff, note) => sig.push({ name, weight, user, bot, diff: Math.round(diff * 100) / 100, note });
  const same = (a, b) => (a || '').trim() === (b || '').trim();
  s('HTTP status', 15, uFetch.status, bFetch.status, uFetch.status === bFetch.status ? 0 : 1, 'Different status codes for bots and people.');
  s('Final URL', 15, uFetch.finalUrl, bFetch.finalUrl, uFetch.finalUrl === bFetch.finalUrl ? 0 : 1, 'One audience is redirected somewhere else (sneaky redirect).');
  s('Title', 10, uRen.title, bRen.title, same(uRen.title, bRen.title) ? 0 : 1 - jaccard(shingles(uRen.title, 1), shingles(bRen.title, 1)), 'Googlebot sees a different title.');
  s('Meta description', 5, uRen.metaDesc, bRen.metaDesc, same(uRen.metaDesc, bRen.metaDesc) ? 0 : 1, '');
  s('Canonical', 10, uRen.canonicals[0] || '—', bRen.canonicals[0] || '—', same(uRen.canonicals[0], bRen.canonicals[0]) ? 0 : 1, '');
  s('Robots meta', 10, uRen.robots || '—', bRen.robots || '—', same(uRen.robots, bRen.robots) ? 0 : 1, '');
  const rawSim = jaccard(shingles(uRaw.text), shingles(bRaw.text));
  s('Server HTML text', 15, `${uRaw.words} words`, `${bRaw.words} words`, 1 - rawSim, 'Text in the HTML sent before any JavaScript runs.');
  const renSim = jaccard(shingles(uRen.text), shingles(bRen.text));
  s('Rendered text', 15, `${uRen.words} words`, `${bRen.words} words`, 1 - renSim, 'Text after JavaScript, as a visitor sees it.');
  const uL = new Set(uRen.links.map(l => l.href).filter(Boolean)); const bL = new Set(bRen.links.map(l => l.href).filter(Boolean));
  s('Links', 5, `${uL.size} links`, `${bL.size} links`, 1 - jaccard(uL, bL), '');

  const pct = Math.round(sig.reduce((a, x) => a + x.weight * x.diff, 0));
  const uNorm = norm(uRen.text); const bNorm = norm(bRen.text);
  const botOnlyText = [...new Set(bRen.text.split(/\n+/).map(t => t.trim()).filter(t => t.length >= 30))]
    .filter(t => !uNorm.includes(norm(t))).slice(0, 12);
  const userOnlyBlocks = uRen.blocks.filter(b => !b.hidden && !bNorm.includes(norm(b.text).slice(0, 160))).slice(0, 30);
  const botOnlyLinks = [...bL].filter(h => !uL.has(h)).slice(0, 15);
  const userOnlyLinks = [...uL].filter(h => !bL.has(h)).slice(0, 15);

  const verdict = pct <= 5 ? { level: 'clean', label: 'Consistent', text: 'Googlebot and visitors get the same page.' }
    : pct <= 20 ? { level: 'minor', label: 'Minor differences', text: 'Small differences, usually dynamic content (dates, recommendations, ads, A/B tests). Worth a look, unlikely to be cloaking.' }
    : pct <= 50 ? { level: 'warn', label: 'Suspicious', text: 'Googlebot sees a noticeably different page. If it is not explained by personalisation or bot protection, Google may treat it as cloaking.' }
    : { level: 'high', label: 'High mismatch', text: 'Googlebot and visitors get substantially different content. This is the pattern Google penalises as cloaking.' };

  const fixes = [];
  const top = sig.filter(x => x.diff > 0.05).sort((a, b) => b.weight * b.diff - a.weight * a.diff);
  for (const x of top) {
    if (x.name === 'HTTP status' || x.name === 'Final URL') fixes.push(`${x.name} differs (${x.user} vs ${x.bot}). Check CDN or bot-protection rules and redirects that key on the user agent. Serve bots and people the same URL and status.`);
    else if (x.name === 'Title' || x.name === 'Meta description' || x.name === 'Canonical' || x.name === 'Robots meta') fixes.push(`${x.name} differs. Look for SEO plugins or prerender services that output separate head tags for bots, and make them output the same tags for everyone.`);
    else if (x.name === 'Server HTML text' || x.name === 'Rendered text') fixes.push(`${x.name} is ${Math.round((1 - x.diff) * 100)}% similar. If you use a prerender or dynamic-rendering service, make sure its snapshot matches the live page. Remove any content written only for bots.`);
    else if (x.name === 'Links') fixes.push('Link sets differ. Do not inject extra links for bots or hide links from them.');
  }
  if (!fixes.length) fixes.push('Nothing to fix: both versions match.');

  return {
    pct, verdict, signals: sig, botOnlyText, userOnlyBlocks: userOnlyBlocks.map(b => ({ id: b.id, text: b.text })),
    botOnlyLinks, userOnlyLinks, hiddenText: uRen.hiddenText, fixes,
    caveat: 'This compares a Googlebot user agent with a normal browser from the same IP address. Sites that cloak by checking Google’s real IP addresses cannot be caught this way, so a low score means “no cloaking visible from outside”, not proof.',
  };
}

/* ---------------- scan orchestration ---------------- */

const shots = new Map();
function storeShot(buf) {
  const id = randomUUID(); shots.set(id, buf);
  setTimeout(() => shots.delete(id), 15 * 60e3).unref();
  return id;
}
function overlayEls(d) {
  return [...d.links, ...d.headings, ...d.images, ...d.blocks].filter(e => !e.hidden && e.x !== undefined)
    .map(({ id, kind, x, y, w, h, href, text, level, nofollow, alt }) => ({ id, kind, x, y, w, h, href, text, level, nofollow, noAlt: kind === 'image' ? alt === null : undefined }));
}

async function scanUrl(input, follow, emit) {
  const log = msg => emit({ type: 'log', msg });
  let url = input.trim();
  if (!/^https?:\/\//i.test(url)) url = 'https://' + url;
  await assertPublicUrl(url);
  log(`Target ${url}`);

  const host = new URL(url).hostname;
  const psiP = isPrivateHostLiteral(host) ? Promise.resolve(null).then(() => emit({ type: 'psi', error: 'PageSpeed Insights cannot reach local addresses.' }))
    : runPsi(url).then(r => emit({ type: 'psi', ...r })).catch(e => emit({ type: 'psi', error: e.message }));

  log('Fetching the page as a visitor and as Googlebot');
  const [uFetch, bFetch] = await Promise.all([fetchChain(url, UA_USER), fetchChain(url, UA_BOT)]);
  emit({ type: 'fetch', status: uFetch.status, finalUrl: uFetch.finalUrl, chain: uFetch.chain, ttfb: uFetch.ttfb, bytes: uFetch.bytes, botStatus: bFetch.status });
  const origin = new URL(uFetch.finalUrl).origin;

  log('Reading robots.txt');
  let robots = null, robotsStatus = 0;
  try {
    const r = await fetchChain(origin + '/robots.txt', UA_BOT, { maxBytes: 500e3, timeout: 10000 });
    robotsStatus = r.status;
    if (r.status === 200) robots = parseRobots(r.body);
  } catch {}

  log('Rendering in Chrome and measuring speed');
  const uLive = await renderLive(uFetch.finalUrl, UA_USER, { measure: true, shot: true });
  const shotId = storeShot(uLive.shotBuf);
  emit({ type: 'page', shot: `/api/shot/${shotId}`, width: VIEW_W, height: uLive.shotH, url: uLive.finalUrl, title: uLive.data.title, els: overlayEls(uLive.data) });
  perfOpportunities(uLive.perf, uLive.data);
  emit({ type: 'perf', ...uLive.perf });

  log(follow ? `Following up to ${MAX_FOLLOW} internal links` : 'Comparing versions');
  const [bLive, uRaw, bRaw, nodes, sitemap] = await Promise.all([
    renderLive(uFetch.finalUrl, UA_BOT).catch(e => { log('Googlebot render failed: ' + e.message.split('\n')[0]); return null; }),
    parseStatic(uFetch.body, uFetch.finalUrl),
    parseStatic(bFetch.body, bFetch.finalUrl),
    follow ? crawlInternal(uLive.data.links, robots, uLive.finalUrl.split('#')[0], emit) : Promise.resolve([]),
    checkSitemap(origin, robots, uFetch.finalUrl),
  ]);

  emit({ type: 'crawl', ...crawlReport({ main: uFetch, raw: uRaw, ren: uLive.data, robots, robotsStatus, sitemap, nodes }) });
  if (bLive) emit({ type: 'cloak', ...cloakReport({ uFetch, bFetch, uRaw, bRaw, uRen: uLive.data, bRen: bLive.data }) });
  else emit({ type: 'cloak', error: 'Could not render the page as Googlebot, so there is nothing to compare.' });
  log('Waiting for PageSpeed Insights');
  await psiP;
}

async function scanHtml(html, emit) {
  emit({ type: 'log', msg: `Rendering ${Math.max(1, Math.round(html.length / 1000))} KB of pasted HTML (scripts off)` });
  const r = await renderPasted(html);
  const shotId = storeShot(r.shotBuf);
  emit({ type: 'page', shot: `/api/shot/${shotId}`, width: VIEW_W, height: r.shotH, url: null, title: r.data.title, els: overlayEls(r.data) });
  emit({ type: 'perf', error: 'Speed needs a live URL: pasted HTML has no server, network or real assets to time.' });
  emit({ type: 'psi', error: 'PageSpeed Insights needs a live URL.' });
  emit({ type: 'crawl', ...crawlReport({ main: null, raw: null, ren: r.data, pasted: true }) });
  emit({ type: 'cloak', error: 'Cloaking checks need a live URL: they compare what the server sends to Googlebot and to people.' });
}

/* ---------------- HTTP server ---------------- */

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.ico': 'image/x-icon', '.woff2': 'font/woff2' };
const SITE = path.resolve(HERE, '..', '..');
const SITE_OK = /\.(html|css|js|svg|png|jpe?g|webp|ico|woff2)$/i;
const SITE_DENY = /^[/\\]?(tools|scripts|node_modules|\.[^/\\]+)([/\\]|$)/i;

const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x');
  try {
    if (req.method === 'POST' && u.pathname === '/api/scan') {
      let body = '';
      for await (const c of req) { body += c; if (body.length > 3e6) throw new Error('Request too large (3 MB max).'); }
      const { url, html, follow = true } = JSON.parse(body || '{}');
      res.writeHead(200, { 'content-type': 'application/x-ndjson; charset=utf-8', 'cache-control': 'no-store' });
      const emit = o => { if (!res.writableEnded) res.write(JSON.stringify(o) + '\n'); };
      const t0 = Date.now();
      try {
        if (html && html.trim()) await scanHtml(html, emit);
        else if (url && url.trim()) await scanUrl(url, follow, emit);
        else throw new Error('Enter a URL or paste some HTML.');
        emit({ type: 'done', ms: Date.now() - t0 });
      } catch (e) {
        emit({ type: 'error', msg: e.cause?.code === 'ENOTFOUND' ? 'That domain does not resolve.' : e.message.split('\n')[0] });
      }
      return res.end();
    }
    if (req.method === 'GET' && u.pathname.startsWith('/api/shot/')) {
      const buf = shots.get(u.pathname.slice(10));
      if (!buf) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { 'content-type': 'image/jpeg', 'cache-control': 'private, max-age=900' });
      return res.end(buf);
    }
    if (req.method === 'GET') {
      if (u.pathname === '/') { res.writeHead(302, { location: '/crawl-lens.html' }); return res.end(); }
      const rel = path.normalize(decodeURIComponent(u.pathname)).replace(/^([/\\]*\.\.)+/, '');
      // 1) the tool's own files, 2) the portfolio site two folders up (brand CSS/JS, assets, nav pages)
      let file = path.join(HERE, 'public', rel);
      let data = file.startsWith(path.join(HERE, 'public')) ? await readFile(file).catch(() => null) : null;
      if (!data && SITE_OK.test(rel) && !SITE_DENY.test(rel)) {
        file = path.join(SITE, rel);
        if (file.startsWith(SITE + path.sep)) data = await readFile(file).catch(() => null);
      }
      if (!data) { res.writeHead(404); return res.end('Not found'); }
      res.writeHead(200, { 'content-type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream' });
      return res.end(data);
    }
    res.writeHead(405); res.end();
  } catch (e) {
    if (!res.headersSent) res.writeHead(400, { 'content-type': 'text/plain' });
    res.end(e.message);
  }
});
if (!process.env.CL_NO_LISTEN) server.listen(PORT, () => console.log(`Crawl Lens running at http://localhost:${PORT}/crawl-lens.html${ALLOW_PRIVATE ? '  (private addresses allowed)' : ''}`));

export { renderLive, parseStatic, fetchChain, getBrowser };

// Misher Webmaster SEO tools as a remote MCP server, for the ChatGPT plugin.
//
//   POST https://www.misherwebmaster.com/api/mcp/   (MCP streamable HTTP, stateless, JSON responses)
//
// Every tool is read-only. The URL tools only fetch public pages, through the same
// guarded fetcher as /api/site-scan (private and local addresses are refused on every hop).
// Nothing is stored. Runs locally through scripts/tools-dev-server.mjs.

import { scan, get, looksHtml, analyzePage, decode, attr, UserError, BOTS } from './site-scan.mjs';
import { RUBRIC } from './_mcp-rubric.mjs';

const SERVER = { name: 'misher-webmaster-seo-tools', title: 'Misher Webmaster SEO', version: '1.0.0' };
const PROTOCOLS = ['2025-06-18', '2025-03-26', '2024-11-05'];
const MAX_CONTENT = 120_000;

/* ---------------- helpers ---------------- */

const ro = (openWorld) => ({ readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: openWorld });
const urlProp = (what) => ({ type: 'string', description: `${what} Full URL or bare domain, e.g. "example.com/blog/post". Must be a public page.`, minLength: 3, maxLength: 2048 });
const obj = (properties, extra = {}) => ({ type: 'object', properties, additionalProperties: true, ...extra });

const pct = (n, d) => (d ? +((n / d) * 100).toFixed(1) : 0);

function stripTags(html) {
  return decode(html
    .replace(/<(script|style|noscript|svg|template|iframe|form|button|select)\b[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<h([1-6])\b[^>]*>([\s\S]*?)<\/h\1>/gi, (_, n, t) => `\n\n${'#'.repeat(+n)} ${t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()}\n\n`)
    .replace(/<li\b[^>]*>/gi, '\n- ')
    .replace(/<\/(p|div|section|article|li|ul|ol|blockquote|table|tr)>|<br\s*\/?>/gi, '\n\n')
    .replace(/<[^>]+>/g, ' '))
    .replace(/[ \t\u00a0]+/g, ' ').replace(/ *\n */g, '\n').replace(/\n{3,}/g, '\n\n').trim();
}

// Main content of a fetched page: <article>, else <main>, else <body> without page chrome.
function mainContent(html) {
  const pick = (re) => { const m = html.match(re); return m ? m[0] : null; };
  let part = pick(/<article\b[\s\S]*<\/article>/i) || pick(/<main\b[\s\S]*<\/main>/i) || pick(/<body\b[\s\S]*<\/body>/i) || html;
  part = part.replace(/<(nav|header|footer|aside)\b[\s\S]*?<\/\1>/gi, ' ');
  const hidden = (part.match(/style\s*=\s*["'][^"']*(display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(px)?\s*[;"']|opacity\s*:\s*0\s*[;"'])/gi) || []).length;
  return { text: stripTags(part), hidden };
}

function pageMeta(html, url) {
  const a = analyzePage(html, url);
  let author = null, published = null, modified = null;
  for (const m of html.matchAll(/<script\b[^>]*application\/ld\+json[^>]*>([\s\S]*?)<\/script>/gi)) {
    try {
      const walk = (n) => {
        if (Array.isArray(n)) return n.forEach(walk);
        if (!n || typeof n !== 'object') return;
        if (!author && n.author) author = [].concat(n.author).map(x => (typeof x === 'string' ? x : x.name)).filter(Boolean).join(', ') || null;
        published ||= n.datePublished || null; modified ||= n.dateModified || null;
        if (n['@graph']) walk(n['@graph']);
      };
      walk(JSON.parse(m[1].trim()));
    } catch {}
  }
  for (const tag of html.match(/<meta\b[^>]*>/gi) || []) {
    const key = (attr(tag, 'name') || attr(tag, 'property') || '').toLowerCase();
    if (!author && key === 'author') author = attr(tag, 'content');
    if (!published && key === 'article:published_time') published = attr(tag, 'content');
    if (!modified && key === 'article:modified_time') modified = attr(tag, 'content');
  }
  return { title: a.title, metaDescription: a.description, h1: a.h1s[0] || null, author, datePublished: published, dateModified: modified, schemaTypes: a.schemaTypes, lang: a.lang };
}

/* ---------------- text signals for score_content ---------------- */

const STOP = new Set('the a an and or but if then than so to of in on at by for with from as is are was were be been being it its this that these those you your yours we our ours i me my they them their he she his her not no do does did have has had can could will would should may might must just also very more most such into over about out up down off only own same too what which who whom when where why how all any both each few other some there here again further once because while during before after above below between through until against s t don now get got one'.split(/\s+/));
const BOILERPLATE = ["in today's fast-paced", "in today’s fast-paced", 'in the ever-evolving', 'ever-changing landscape', 'delve into', 'delves into', "it's important to note", 'it’s important to note', 'it is important to note', 'in conclusion', 'unlock the power', 'unlock the potential', 'game-changer', 'game changer', 'navigate the complexities', 'tapestry', 'elevate your', 'look no further', 'when it comes to', 'whether you are a', "whether you're a", 'whether you’re a', 'a testament to', 'seamlessly', 'leverage the power', 'harness the power', 'embark on', 'dive deep', "let's dive", 'let’s dive', 'in this article, we will', 'comprehensive guide', 'ultimate guide', 'cutting-edge', 'revolutionize'];
const EXPERIENCE = /\b(i|we) (tested|tried|used|ran|measured|found|saw|noticed|built|interviewed|surveyed|compared|spent|switched|learned)\b|\bin my experience\b|\bin our experience\b|\bour (team|data|clients?|tests?|results?)\b|\bmy (clients?|team|tests?|results?)\b|\bhands-on\b|\bfirst-hand\b/gi;

function syllables(w) {
  w = w.toLowerCase().replace(/[^a-z]/g, '');
  if (!w) return 0;
  if (w.length <= 3) return 1;
  w = w.replace(/(?:[^laeiouy]es|ed|[^laeiouy]e)$/, '').replace(/^y/, '');
  return Math.max(1, (w.match(/[aeiouy]{1,2}/g) || []).length);
}

function textSignals(text, keyword) {
  const words = text.match(/[\p{L}\p{N}][\p{L}\p{N}'’-]*/gu) || [];
  const wc = words.length;
  const sentences = text.replace(/\n+/g, ' ').split(/(?<=[.!?])\s+/).map(s => s.trim()).filter(s => /[\p{L}]/u.test(s));
  const sl = sentences.map(s => (s.match(/[\p{L}\p{N}]+/gu) || []).length);
  const syl = words.reduce((a, w) => a + syllables(w), 0);
  const flesch = wc && sentences.length ? +(206.835 - 1.015 * (wc / sentences.length) - 84.6 * (syl / wc)).toFixed(1) : null;
  const paragraphs = text.split(/\n\s*\n/).map(p => p.trim()).filter(p => p && !/^#/.test(p));
  const headings = (text.match(/^#{1,6}\s+\S.*$/gm) || []).map(h => h.replace(/^#+\s+/, ''));

  const lower = words.map(w => w.toLowerCase().replace(/[’']/g, "'"));
  const freq = new Map();
  for (const w of lower) if (w.length > 2 && !STOP.has(w) && !/^\d+$/.test(w)) freq.set(w, (freq.get(w) || 0) + 1);
  const topTerms = [...freq].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([term, count]) => ({ term, count, densityPct: pct(count, wc) }));

  const grams = new Map();
  for (let i = 0; i + 4 <= lower.length; i++) {
    const g = lower.slice(i, i + 4);
    if (g.filter(w => STOP.has(w)).length > 2) continue;
    const k = g.join(' '); grams.set(k, (grams.get(k) || 0) + 1);
  }
  const repeatedPhrases = [...grams].filter(([, n]) => n >= 3).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([phrase, count]) => ({ phrase, count }));

  const seen = new Map();
  for (const s of sentences) { const k = s.toLowerCase().replace(/\W+/g, ' ').trim(); if (k.split(' ').length >= 6) seen.set(k, (seen.get(k) || 0) + 1); }
  const duplicateSentences = [...seen.values()].filter(n => n > 1).reduce((a, n) => a + n - 1, 0);

  const lowText = text.toLowerCase();
  const boilerplate = BOILERPLATE.map(p => ({ phrase: p, count: lowText.split(p).length - 1 })).filter(x => x.count);
  const experience = (text.match(EXPERIENCE) || []).length;
  const dataPoints = (text.match(/\b\d[\d,.]*\s?(%|percent|x\b|times|hours?|days?|weeks?|months?|years?|\$|usd|pkr|£|€)|[$£€]\s?\d/gi) || []).length;
  const questions = sentences.filter(s => s.endsWith('?')).length;

  let kw = null;
  if (keyword) {
    const k = keyword.toLowerCase().trim();
    const count = k ? lowText.split(k).length - 1 : 0;
    const inHeadings = headings.filter(h => h.toLowerCase().includes(k)).length;
    kw = { keyword, count, per100Words: wc ? +((count / wc) * 100).toFixed(2) : 0, inHeadings, inFirst100Words: lower.slice(0, 100).join(' ').includes(k) };
  }

  const flags = [];
  const top = topTerms[0];
  if (top && top.densityPct >= 4 && wc >= 150) flags.push(`"${top.term}" is ${top.densityPct}% of all words, which is high enough to check for keyword stuffing.`);
  if (kw && kw.per100Words >= 3) flags.push(`The target keyword appears ${kw.count} times (${kw.per100Words} per 100 words). Check that it reads naturally.`);
  if (repeatedPhrases.some(p => p.count >= 5)) flags.push('Some 4-word phrases repeat five or more times. Check for templated or swap-the-noun sections.');
  if (duplicateSentences) flags.push(`${duplicateSentences} sentence(s) are repeated word for word.`);
  if (boilerplate.reduce((a, b) => a + b.count, 0) >= 3) flags.push('Several stock phrases common in unedited AI drafts appear. On its own this is not a policy issue, but it weakens originality.');
  if (wc >= 400 && experience === 0) flags.push('No first-hand experience markers (tested, measured, our clients…) were found. Check whether the piece shows real experience.');
  if (wc < 300) flags.push(`Only ${wc} words. Judge whether that is complete for this format.`);

  return {
    words: wc, sentences: sentences.length, avgSentenceWords: sentences.length ? +(wc / sentences.length).toFixed(1) : 0,
    longSentences: sl.filter(n => n > 30).length, fleschReadingEase: flesch, paragraphs: paragraphs.length,
    avgParagraphWords: paragraphs.length ? Math.round(wc / paragraphs.length) : 0, headings: headings.length, headingList: headings.slice(0, 30),
    topTerms, repeatedPhrases, duplicateSentences, stockAiPhrases: boilerplate, experienceMarkers: experience, dataPoints, questions,
    keyword: kw, flags,
  };
}

/* ---------------- AI readiness scoring (same rules as /seo-tools/ai-readiness-checker/) ---------------- */

const SEARCH_BOTS = ['OAI-SearchBot', 'ChatGPT-User', 'Claude-SearchBot', 'PerplexityBot', 'Googlebot', 'Bingbot'];
const CATS = [['access', 'AI crawler access', 30], ['content', 'Content AI can read', 20], ['index', 'Indexability', 15], ['schema', 'Structured data', 15], ['signals', 'Clear page signals', 10], ['files', 'AI discovery files', 10]];

function readiness(d) {
  const c = [], p = d.page || {};
  const add = (cat, got, max, title, detail) => c.push({ category: cat, points: got, max, status: max === 0 ? 'info' : got >= max ? 'pass' : got > 0 ? 'warn' : 'fail', title, detail });
  const bots = d.bots || [];
  const search = bots.filter(b => SEARCH_BOTS.includes(b.token));
  const blocked = search.filter(b => !b.robots.page.allowed);
  add('access', Math.round(20 * (search.length - blocked.length) / search.length), 20,
    blocked.length ? `${blocked.length} AI search bot${blocked.length > 1 ? 's are' : ' is'} blocked in robots.txt` : 'robots.txt lets AI search bots in',
    blocked.length ? `Blocked: ${blocked.map(b => `${b.token} (${b.robots.page.rule || ''})`).join(', ')}. These bots decide whether the site appears in ChatGPT search, Claude, Perplexity, Google and Bing answers.`
      : (d.robots?.found ? `Checked ${search.length} bots that power AI answers and search.` : 'No robots.txt found, so every bot is allowed by default.'));
  const firewall = search.filter(b => b.serverStatus && (b.serverStatus === 403 || b.serverStatus === 429 || b.serverStatus >= 500) && b.serverStatus !== d.browserStatus);
  add('access', Math.round(10 * (search.length - firewall.length) / search.length), 10,
    firewall.length ? `The server turns away ${firewall.length} AI bot${firewall.length > 1 ? 's' : ''}` : 'The server answers AI bots normally',
    firewall.length ? `${firewall.map(b => `${b.token} got ${b.serverStatus}`).join(', ')} while a normal browser got ${d.browserStatus}. Usually a firewall or bot-protection setting; robots.txt can't fix it.` : 'Visiting as each AI bot got the same answer a browser gets.');
  const training = bots.filter(b => b.use === 'training');
  add('access', 0, 0, `${training.filter(b => !b.robots.page.allowed).length} of ${training.length} AI training bots are blocked`, 'A business choice, not scored. Blocking training bots keeps content out of future models but does not remove the site from AI search answers.');

  const w = p.words || 0;
  add('content', w >= 300 ? 10 : w >= 100 ? 5 : 0, 10, w >= 300 ? `${w} words of text in the HTML` : `Only ${w} words of text in the HTML`,
    w >= 300 ? 'AI crawlers can read the content without running JavaScript.' : 'Most AI crawlers read raw HTML and do not run JavaScript. Server-side rendering or prerendering fixes this.');
  add('content', p.appShell && w < 150 ? 0 : 5, 5, p.appShell && w < 150 ? 'Looks like a JavaScript app shell' : 'Content is in the page, not built by JavaScript',
    p.appShell && w < 150 ? 'The page ships an empty app container and fills it with JavaScript.' : 'The main text arrives with the HTML.');
  const tr = p.textRatio || 0;
  add('content', tr >= 10 ? 5 : tr >= 5 ? 3 : 0, 5, `Text is ${tr}% of the HTML`, tr >= 10 ? 'A healthy amount of readable text compared with code.' : 'Most of the page is code, which makes the useful text harder to find.');

  add('index', d.status === 200 ? 5 : 0, 5, `Page returns ${d.status}`, d.status === 200 ? (d.redirects.length ? `After ${d.redirects.length} redirect(s).` : 'No redirects.') : 'Crawlers need a 200 response to use the page.');
  const noindex = /noindex/i.test(`${p.robotsMeta || ''} ${d.xRobotsTag || ''}`);
  add('index', noindex ? 0 : 7, 7, noindex ? 'The page is set to noindex' : 'The page can be indexed', noindex ? `Found "${p.robotsMeta || d.xRobotsTag}". Search engines drop noindex pages.` : 'No noindex in the meta robots tag or X-Robots-Tag header.');
  let selfCanon = false;
  try { selfCanon = !!p.canonical && new URL(p.canonical, d.finalUrl).href.replace(/\/$/, '') === d.finalUrl.replace(/\/$/, ''); } catch {}
  add('index', p.canonical ? (selfCanon ? 3 : 2) : 0, 3, p.canonical ? (selfCanon ? 'Canonical points to this page' : 'Canonical points to another URL') : 'No canonical tag', p.canonical ? p.canonical : 'A canonical tag tells engines which URL is the main version.');

  const types = p.schemaTypes || [];
  add('schema', p.jsonldBlocks ? 7 : p.microdata ? 4 : 0, 7, p.jsonldBlocks ? `${p.jsonldBlocks} JSON-LD block(s) found` : 'No JSON-LD structured data',
    p.jsonldBlocks ? `Types: ${types.join(', ') || 'none named'}${p.jsonldErrors ? `. ${p.jsonldErrors} block(s) have broken JSON.` : ''}` : 'Structured data helps AI systems tell who runs the site and what the page is about.');
  const entity = types.some(t => /^(Organization|LocalBusiness|Person|WebSite|Corporation|ProfessionalService|.*Store|Restaurant)$/i.test(t));
  add('schema', entity ? 4 : 0, 4, entity ? 'Says who is behind the site' : 'No Organization, Person or WebSite schema', entity ? 'Entity schema connects the site to the brand.' : 'Add Organization or Person schema.');
  const content = types.some(t => /^(Article|BlogPosting|NewsArticle|FAQPage|Product|HowTo|Service|BreadcrumbList|Recipe|Event|Course|SoftwareApplication|WebApplication|VideoObject|Review|QAPage)$/i.test(t));
  add('schema', content ? 4 : 0, 4, content ? 'Describes what the page is' : 'No schema for the page content', content ? 'Content schema found.' : 'Add Article, FAQPage, Product or Service schema.');

  const tl = (p.title || '').length, dl = (p.description || '').length, h1 = (p.h1s || []).length;
  add('signals', tl >= 15 && tl <= 65 ? 3 : tl ? 1 : 0, 3, p.title ? `Title: ${tl} characters` : 'No title tag', p.title || 'Every page needs a title.');
  add('signals', dl >= 70 && dl <= 170 ? 3 : dl ? 1 : 0, 3, p.description ? `Meta description: ${dl} characters` : 'No meta description', p.description || 'A clear summary gives engines a ready-made description.');
  add('signals', h1 === 1 ? 2 : h1 ? 1 : 0, 2, h1 === 1 ? 'One H1 heading' : h1 ? `${h1} H1 headings` : 'No H1 heading', h1 ? p.h1s.slice(0, 3).join(' | ') : 'An H1 names the main topic.');
  add('signals', (p.h2Count || 0) >= 2 ? 1 : 0, 1, `${p.h2Count || 0} H2 subheadings`, 'Clear sections make it easier for AI to lift a passage as an answer.');
  add('signals', p.lang ? 1 : 0, 1, p.lang ? `Language set to "${p.lang}"` : 'No language set', p.lang ? 'Set on the html tag.' : 'Add a lang attribute to the html tag.');

  const l = d.llms || {}, good = l.check && l.check.h1 && l.check.links > 0;
  add('files', l.found ? (good ? 7 : 5) : 0, 7, l.found ? `llms.txt found${good ? '' : ', but it needs work'}` : 'No llms.txt file', l.found ? (good ? `It has a title and ${l.check.links} links.` : 'It should start with a # title and list key pages as links.') : 'llms.txt is a short markdown guide to the site for AI tools.');
  const s = d.sitemap || {};
  add('files', s.found ? 3 : 0, 3, s.found ? `XML sitemap found (${s.count} URLs)` : 'No XML sitemap found', s.found ? s.url : 'A sitemap helps Bing and Google find every page.');

  const total = c.reduce((a, x) => a + x.points, 0);
  const grade = total >= 85 ? 'AI-ready' : total >= 70 ? 'Nearly there' : total >= 50 ? 'Needs work' : 'Hard for AI to use';
  const categories = CATS.map(([id, name, max]) => ({ id, name, max, points: c.filter(x => x.category === id).reduce((a, x) => a + x.points, 0) }));
  const topFixes = c.filter(x => x.max && x.points < x.max).sort((a, b) => (b.max - b.points) - (a.max - a.points)).slice(0, 3);
  return { score: total, grade, categories, topFixes, checks: c };
}

/* ---------------- llms.txt draft (same rules as /seo-tools/llms-txt-generator/) ---------------- */

function cleanTitle(t, site) {
  if (!t) return '';
  const parts = t.split(/\s+[|—–·-]\s+/);
  if (parts.length > 1) {
    const last = parts[parts.length - 1].toLowerCase();
    if ((site && (site.toLowerCase().includes(last) || last.includes(site.toLowerCase()))) || parts[parts.length - 1].length < 30) parts.pop();
  }
  return parts.join(' — ').trim();
}
const sectionName = (u) => { const seg = new URL(u).pathname.split('/').filter(Boolean); return seg.length <= 1 ? 'Main pages' : seg[0].replace(/[-_]+/g, ' ').replace(/\b\w/g, c => c.toUpperCase()); };

function llmsDraft(d, { name, summary } = {}) {
  const site = name || (d.site.title || new URL(d.finalUrl).host).split(/\s+[|—–-]\s+/)[0];
  const lines = [`# ${site}`, ''];
  const sum = summary || d.site.description;
  if (sum) lines.push(`> ${sum.replace(/\s+/g, ' ')}`, '');
  const groups = new Map();
  for (const p of d.pages) {
    const sec = sectionName(p.url);
    if (!groups.has(sec)) groups.set(sec, []);
    if (groups.get(sec).length < 12) groups.get(sec).push(p);
  }
  for (const [sec, ps] of groups) {
    lines.push(`## ${sec}`, '');
    for (const p of ps) lines.push(`- [${cleanTitle(p.title, site) || p.url}](${p.url})${p.description ? `: ${p.description.replace(/\s+/g, ' ')}` : ''}`);
    lines.push('');
  }
  return { text: lines.join('\n').replace(/\n+$/, '\n'), pagesRead: d.pages.length, pagesTotal: d.pagesTotal, source: d.sitemap?.found ? 'sitemap' : 'homepage links' };
}

/* ---------------- schema (same builders as /seo-tools/schema-generator/) ---------------- */

const SCHEMA = {
  Organization: v => ({ '@type': 'Organization', name: v.name, url: v.url, logo: v.logo, description: v.description, email: v.email, telephone: v.telephone, foundingDate: v.foundingDate, founder: v.founder && { '@type': 'Person', name: v.founder }, sameAs: v.sameAs }),
  LocalBusiness: v => ({ '@type': v.subtype || 'LocalBusiness', name: v.name, url: v.url, image: v.image, telephone: v.telephone, priceRange: v.priceRange,
    address: (v.street || v.city) && { '@type': 'PostalAddress', streetAddress: v.street, addressLocality: v.city, addressRegion: v.region, postalCode: v.postal, addressCountry: v.country },
    geo: v.lat && v.lng && { '@type': 'GeoCoordinates', latitude: +v.lat || v.lat, longitude: +v.lng || v.lng }, openingHours: v.hours, sameAs: v.sameAs }),
  Person: v => ({ '@type': 'Person', name: v.name, jobTitle: v.jobTitle, url: v.url, image: v.image, description: v.description, worksFor: v.worksFor && { '@type': 'Organization', name: v.worksFor }, knowsAbout: v.knowsAbout, sameAs: v.sameAs }),
  Article: v => ({ '@type': v.subtype || 'Article', headline: v.headline, description: v.description, image: v.image, mainEntityOfPage: v.url && { '@type': 'WebPage', '@id': v.url },
    author: v.author && { '@type': 'Person', name: v.author, url: v.authorUrl }, datePublished: v.datePublished, dateModified: v.dateModified,
    publisher: v.publisher && { '@type': 'Organization', name: v.publisher, logo: v.publisherLogo && { '@type': 'ImageObject', url: v.publisherLogo } } }),
  FAQPage: v => ({ '@type': 'FAQPage', mainEntity: (v.faq || []).filter(r => r && r.q && r.a).map(r => ({ '@type': 'Question', name: r.q, acceptedAnswer: { '@type': 'Answer', text: r.a } })) }),
  Product: v => ({ '@type': 'Product', name: v.name, image: v.image, description: v.description, sku: v.sku, brand: v.brand && { '@type': 'Brand', name: v.brand },
    offers: v.price && { '@type': 'Offer', url: v.url, price: String(v.price), priceCurrency: v.currency || 'USD', availability: 'https://schema.org/' + (v.availability || 'InStock') },
    aggregateRating: v.rating && v.reviews && { '@type': 'AggregateRating', ratingValue: String(v.rating), reviewCount: String(v.reviews) } }),
  BreadcrumbList: v => ({ '@type': 'BreadcrumbList', itemListElement: (v.crumbs || []).filter(r => r && r.name).map((r, i) => ({ '@type': 'ListItem', position: i + 1, name: r.name, item: r.item })) }),
};
const REQUIRED = { Organization: ['name'], LocalBusiness: ['name'], Person: ['name'], Article: ['headline'], FAQPage: ['faq'], Product: ['name'], BreadcrumbList: ['crumbs'] };

function prune(o) {
  if (Array.isArray(o)) { const a = o.map(prune).filter(x => x !== undefined); return a.length ? a : undefined; }
  if (o && typeof o === 'object') {
    const r = {}; let keep = false;
    for (const k of Object.keys(o)) { const x = prune(o[k]); if (x !== undefined) { r[k] = x; if (k !== '@type') keep = true; } }
    return keep ? r : undefined;
  }
  return o === '' || o == null || o === false ? undefined : o;
}

function schemaWarnings(type, v, data) {
  const w = [];
  if (type === 'FAQPage') w.push('Google shows FAQ rich results only for well-known government and health sites. The markup is still valid and readable by search engines and AI tools. Every question and answer must be visible on the page.');
  if (type === 'Product' && v.rating) w.push('Only add aggregateRating if the reviews are shown on the page. Google ignores review stars on self-serving markup.');
  if (type === 'Product' && !v.price) w.push('Add price and currency to be eligible for product rich results.');
  if (type === 'Article' && !v.datePublished) w.push('Add datePublished (and dateModified when you update the post).');
  if (type === 'Article' && !v.author) w.push('Add an author name and author page URL. Clear authorship helps search engines and AI tools judge the source.');
  if (['Organization', 'Person', 'LocalBusiness'].includes(type) && !(v.sameAs || []).length) w.push('Add sameAs links to official profiles so engines can tie this entity to them.');
  for (const k of ['url', 'logo', 'image', 'authorUrl', 'publisherLogo']) if (v[k] && !/^https?:\/\//i.test(v[k])) w.push(`"${k}" should be a full URL starting with https://.`);
  if (!data) w.push('No usable fields were given, so the output only has a type.');
  return w;
}

/* ---------------- tools ---------------- */

const TOOLS = [
  {
    name: 'score_content',
    title: 'Score content against Google’s guidelines',
    description: 'Use when the user wants a blog post, landing page or other web content scored, QA’d before publishing, or checked for spam-policy, keyword-stuffing, scaled-content or "too AI-generated" risk against Google’s spam policies and helpful-content guidelines. Give either the pasted text in `content` or a public page in `url`. Returns measured text signals (word count, readability, term density, repeated phrases, duplicate sentences, stock AI phrases, experience markers, page metadata for URLs) plus the scoring rubric. Apply the rubric to produce the 0–100 score and tiered suggestions in the format it describes. Not for technical SEO audits.',
    inputSchema: obj({
      content: { type: 'string', description: 'The content to score, as plain text, markdown or HTML. Use this when the user pasted or uploaded the content.', maxLength: MAX_CONTENT },
      url: urlProp('A live page to fetch and score instead of pasted content.'),
      content_type: { type: 'string', enum: ['blog_post', 'landing_page', 'feature_page', 'product_page', 'comparison', 'affiliate_roundup', 'faq_page', 'news', 'other'], description: 'What kind of page this is, if known.' },
      target_keyword: { type: 'string', description: 'The main keyword the page targets, if the user gave one.', maxLength: 120 },
    }, { additionalProperties: false }),
    annotations: { title: 'Score content against Google’s guidelines', ...ro(true) },
    run: async (a) => {
      const raw = typeof a.content === 'string' ? a.content.trim() : '';
      if (!raw && !a.url) throw new UserError('Give the content to score in "content", or a public page in "url".');
      let text, source, meta = null, hiddenStyles = null, fetched = false;
      if (raw) {
        if (raw.length > MAX_CONTENT) throw new UserError(`That is ${raw.length} characters; the limit is ${MAX_CONTENT}. Score it in parts.`);
        const isHtml = /<\/?(p|div|h[1-6]|article|section|span|a)\b/i.test(raw);
        text = isHtml ? mainContent(raw).text : raw;
        source = { kind: 'pasted', format: isHtml ? 'html' : 'text' };
      } else {
        const r = await get(normaliseUrl(a.url));
        if (r.status >= 400) throw new UserError(`The page answered with ${r.status}, so it couldn’t be read. If it’s behind bot protection, paste the text instead.`);
        if (!looksHtml(r)) throw new UserError('That address did not return a web page.');
        const m = mainContent(r.text);
        text = m.text.slice(0, MAX_CONTENT); meta = pageMeta(r.text, r.url); hiddenStyles = m.hidden; fetched = true;
        source = { kind: 'url', url: r.url, status: r.status };
      }
      const signals = textSignals(text, a.target_keyword);
      if (hiddenStyles) signals.flags.push(`${hiddenStyles} element(s) in the main content are hidden with inline CSS. Check whether any hide text or links from readers.`);
      const structured = { source, contentType: a.content_type || null, page: meta, signals };
      const parts = [
        `SEO Content Score: measured signals\n${JSON.stringify(structured, null, 1)}`,
        fetched ? `Main content extracted from ${source.url}:\n\n${text}` : null,
        `Scoring rubric. The content is already in hand: skip the rubric's step 1 and apply steps 2 to 5. Use the measured signals as evidence, but judge the content itself; the signals are not a score.\n\n${RUBRIC}`,
      ].filter(Boolean);
      return { structured, text: parts };
    },
  },
  {
    name: 'check_ai_crawlers',
    title: 'Check which AI crawlers can access a site',
    description: 'Use when the user asks whether GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, PerplexityBot, Googlebot, Google-Extended, Bingbot or other AI and search crawlers can reach their site or page. Reads robots.txt the way Google does (longest match, Allow wins ties, wildcards) for 18 bots, and requests the page with each crawler’s user agent to catch firewall or bot-protection blocks that robots.txt does not show.',
    inputSchema: obj({ url: urlProp('The site or page to check.') }, { required: ['url'], additionalProperties: false }),
    annotations: { title: 'Check which AI crawlers can access a site', ...ro(true) },
    run: async (a) => {
      const d = await scan(a.url, ['robots', 'bots']);
      const bots = d.bots.map(b => ({
        bot: b.token, owner: b.owner, purpose: b.use, description: b.label,
        robotsTxt: b.robots.page.allowed ? 'allowed' : 'blocked', matchedRule: b.robots.page.rule || null,
        serverResponse: b.uaOnly ? 'robots.txt token only' : (b.serverStatus || 'no answer'),
        firewallBlocked: !b.uaOnly && !!b.serverStatus && b.serverStatus !== d.browserStatus && (b.serverStatus === 403 || b.serverStatus === 429 || b.serverStatus >= 500),
      }));
      const by = (use) => bots.filter(b => b.purpose === use);
      const blockedCount = (list) => list.filter(b => b.robotsTxt === 'blocked' || b.firewallBlocked).length;
      const structured = {
        url: d.finalUrl, browserStatus: d.browserStatus, robotsTxtFound: d.robots.found, robotsTxtUrl: d.robots.url,
        summary: { searchAndUserBotsBlocked: blockedCount([...by('search'), ...by('user')]), searchAndUserBots: by('search').length + by('user').length, trainingBotsBlocked: blockedCount(by('training')), trainingBots: by('training').length, firewallBlocks: bots.filter(b => b.firewallBlocked).length },
        warning: d.browserStatus >= 400 ? `A normal browser also got ${d.browserStatus}, so the site may block all automated visitors; per-bot server results may not be meaningful.` : null,
        bots, robotsTxt: d.robots.text ? d.robots.text.slice(0, 4000) : null,
      };
      return { structured, text: [`AI crawler access for ${d.finalUrl}. Search and user bots decide whether the site appears in AI answers; training bots only affect model training, so blocking them is a business choice.\n${JSON.stringify(structured, null, 1)}`] };
    },
  },
  {
    name: 'check_ai_readiness',
    title: 'Score a page’s readiness for AI search',
    description: 'Use when the user wants to know whether a page is ready to be found, read and cited by AI search (ChatGPT search, Perplexity, Claude, Google AI Overviews, Copilot). Scores the page out of 100 across AI crawler access (30), content readable without JavaScript (20), indexability (15), structured data (15), page signals (10) and llms.txt/sitemap (10), and returns every check plus the three fixes worth the most points.',
    inputSchema: obj({ url: urlProp('The page to score.') }, { required: ['url'], additionalProperties: false }),
    annotations: { title: 'Score a page’s readiness for AI search', ...ro(true) },
    run: async (a) => {
      const d = await scan(a.url, ['page', 'robots', 'llms', 'sitemap', 'bots']);
      if (d.status >= 400 || !d.page) {
        const structured = { url: d.finalUrl, status: d.status, scored: false, reason: `The site answered with ${d.status} instead of the page, usually because bot protection turns automated visitors away. Content, schema and headings could not be scored.` };
        return { structured, text: [JSON.stringify(structured, null, 1)] };
      }
      const r = readiness(d);
      const structured = { url: d.finalUrl, status: d.status, scored: true, ...r };
      return { structured, text: [`AI readiness for ${d.finalUrl}: ${r.score}/100 (${r.grade}).\n${JSON.stringify(structured, null, 1)}`] };
    },
  },
  {
    name: 'check_llms_txt',
    title: 'Check a site’s llms.txt file',
    description: 'Use when the user asks whether a site has an llms.txt file or whether it is valid. Fetches /llms.txt and /llms-full.txt and checks the llmstxt.org format: served as text, starts with a # title, has a > summary, ## sections and markdown links.',
    inputSchema: obj({ url: urlProp('Any page on the site; the root llms.txt is checked.') }, { required: ['url'], additionalProperties: false }),
    annotations: { title: 'Check a site’s llms.txt file', ...ro(true) },
    run: async (a) => {
      const d = await scan(a.url, ['llms']);
      const l = d.llms, c = l.check;
      const issues = [];
      if (!l.found) issues.push(l.status === 200 ? 'The address returns an HTML page, not a text file.' : `No llms.txt (status ${l.status}).`);
      else {
        if (!/text\/(plain|markdown)/i.test(l.contentType || '')) issues.push(`Served as ${l.contentType || 'an unknown type'}; text/plain or text/markdown is expected.`);
        if (!c.h1) issues.push('The first line should be a "# Title".');
        if (!c.summary) issues.push('Add a "> summary" line after the title.');
        if (!c.sections.length) issues.push('Group links under "## Section" headings.');
        if (!c.links) issues.push('List key pages as markdown links: - [Name](url): note');
      }
      const structured = { url: l.url, found: l.found, status: l.status, contentType: l.contentType, bytes: l.bytes, check: c, llmsFullTxt: l.full.found, issues, content: l.text ? l.text.slice(0, 8000) : null };
      return { structured, text: [JSON.stringify(structured, null, 1)] };
    },
  },
  {
    name: 'generate_llms_txt',
    title: 'Draft an llms.txt file from a site’s pages',
    description: 'Use when the user wants an llms.txt file written for their site. Reads up to 40 pages from the sitemap (or homepage links), and drafts an llms.txt in the llmstxt.org format with a title, summary and pages grouped into sections by URL folder. Takes up to about 40 seconds on large sites. The user should review the draft before publishing.',
    inputSchema: obj({
      url: urlProp('The site’s homepage or any page on the site.'),
      site_name: { type: 'string', description: 'Brand or site name for the # title, if the user gave one.', maxLength: 120 },
      summary: { type: 'string', description: 'One-line summary of what the site does and who for, if the user gave one.', maxLength: 400 },
    }, { required: ['url'], additionalProperties: false }),
    annotations: { title: 'Draft an llms.txt file from a site’s pages', ...ro(true) },
    run: async (a) => {
      const d = await scan(a.url, ['pages']);
      if (!d.pages.length) throw new UserError('No readable pages were found in the sitemap or on the homepage.');
      const draft = llmsDraft(d, { name: a.site_name, summary: a.summary });
      const structured = { site: d.site.origin, ...draft, publishAt: `${d.site.origin}/llms.txt` };
      return { structured, text: [`Draft llms.txt for ${d.site.origin} (from ${draft.pagesRead} of ${draft.pagesTotal} pages, via ${draft.source}). Suggest the user removes thin pages and rewrites the summary before uploading it to ${structured.publishAt}.\n\n${draft.text}`] };
    },
  },
  {
    name: 'generate_schema',
    title: 'Generate JSON-LD schema markup',
    description: 'Use when the user wants structured data (JSON-LD schema markup) for a page. Builds valid schema.org JSON-LD for Organization, LocalBusiness, Person, Article, FAQPage, Product or BreadcrumbList from the fields given, drops empty fields, and returns policy warnings. Fields by type — Organization: name, url, logo, description, email, telephone, founder, foundingDate, sameAs[]. LocalBusiness: subtype (e.g. Dentist, Restaurant, ProfessionalService), name, url, image, telephone, priceRange, street, city, region, postal, country, lat, lng, hours[] (e.g. "Mo-Fr 09:00-18:00"), sameAs[]. Person: name, jobTitle, url, image, worksFor, description, knowsAbout[], sameAs[]. Article: subtype (Article|BlogPosting|NewsArticle), headline, url, image, description, author, authorUrl, datePublished, dateModified, publisher, publisherLogo. FAQPage: faq[{q,a}]. Product: name, image, brand, description, sku, url, price, currency, availability (InStock|OutOfStock|PreOrder|BackOrder|Discontinued), rating, reviews. BreadcrumbList: crumbs[{name,item}].',
    inputSchema: obj({
      type: { type: 'string', enum: Object.keys(SCHEMA), description: 'The schema type to build.' },
      fields: { type: 'object', description: 'Field values for the chosen type, as listed in the tool description.', additionalProperties: true },
    }, { required: ['type', 'fields'], additionalProperties: false }),
    annotations: { title: 'Generate JSON-LD schema markup', ...ro(false) },
    run: async (a) => {
      const build = SCHEMA[a.type];
      if (!build) throw new UserError(`Unknown type. Use one of: ${Object.keys(SCHEMA).join(', ')}.`);
      const v = { ...(a.fields || {}) };
      for (const k of ['sameAs', 'hours', 'knowsAbout']) if (typeof v[k] === 'string') v[k] = v[k].split(/\n|,(?=\s*https?:)/).map(s => s.trim()).filter(Boolean);
      const missing = (REQUIRED[a.type] || []).filter(k => !v[k] || (Array.isArray(v[k]) && !v[k].length));
      const data = prune(build(v));
      const jsonld = { '@context': 'https://schema.org', ...(data || { '@type': a.type }) };
      const json = JSON.stringify(jsonld, null, 2);
      const warnings = [...missing.map(k => `Missing "${k}", which this type needs.`), ...schemaWarnings(a.type, v, data)];
      const html = `<script type="application/ld+json">\n${json}\n</script>`;
      return { structured: { type: a.type, jsonld, html, warnings }, text: [`${html}\n\nPaste it into the page <head> or <body>, then test it with Google’s Rich Results Test.${warnings.length ? `\nWarnings:\n- ${warnings.join('\n- ')}` : ''}`] };
    },
  },
];

const OUTPUT_SCHEMA = { type: 'object', additionalProperties: true };
const LIST = TOOLS.map(({ name, title, description, inputSchema, annotations }) => ({ name, title, description, inputSchema, outputSchema: OUTPUT_SCHEMA, annotations }));

function normaliseUrl(input) {
  let s = String(input || '').trim();
  if (!s) throw new UserError('Give a website address.');
  if (!/^https?:\/\//i.test(s)) s = 'https://' + s;
  try { return new URL(s).href; } catch { throw new UserError("That doesn't look like a website address."); }
}

/* ---------------- JSON-RPC over streamable HTTP (stateless) ---------------- */

const rpcError = (id, code, message) => ({ jsonrpc: '2.0', id: id ?? null, error: { code, message } });

async function handleMessage(m) {
  if (!m || m.jsonrpc !== '2.0' || typeof m.method !== 'string') return rpcError(m?.id, -32600, 'Invalid request');
  const isNote = m.id === undefined || m.id === null;
  const p = m.params || {};
  switch (m.method) {
    case 'initialize':
      return { jsonrpc: '2.0', id: m.id, result: {
        protocolVersion: PROTOCOLS.includes(p.protocolVersion) ? p.protocolVersion : PROTOCOLS[0],
        capabilities: { tools: { listChanged: false } },
        serverInfo: SERVER,
        instructions: 'SEO tools by Misher Webmaster. score_content scores web content 0–100 against Google’s spam policies and helpful-content guidelines; the other tools check AI crawler access, AI search readiness and llms.txt for a public URL, and generate llms.txt drafts and JSON-LD schema. All tools are read-only and store nothing.',
      } };
    case 'ping':
      return isNote ? null : { jsonrpc: '2.0', id: m.id, result: {} };
    case 'tools/list':
      return { jsonrpc: '2.0', id: m.id, result: { tools: LIST } };
    case 'tools/call': {
      const tool = TOOLS.find(t => t.name === p.name);
      if (!tool) return rpcError(m.id, -32602, `Unknown tool: ${p.name}`);
      try {
        const out = await tool.run(p.arguments || {});
        return { jsonrpc: '2.0', id: m.id, result: { content: out.text.map(t => ({ type: 'text', text: t })), structuredContent: out.structured, isError: false } };
      } catch (e) {
        const user = e instanceof UserError;
        if (!user) console.error(e);
        return { jsonrpc: '2.0', id: m.id, result: { content: [{ type: 'text', text: user ? e.message : 'Something went wrong while running that check. Try again in a minute.' }], isError: true } };
      }
    }
    default:
      if (isNote || m.method.startsWith('notifications/')) return null;
      return rpcError(m.id, -32601, `Method not found: ${m.method}`);
  }
}

async function readBody(req) {
  if (req.body !== undefined && req.body !== null && req.body !== '') return typeof req.body === 'string' ? JSON.parse(req.body) : Buffer.isBuffer(req.body) ? JSON.parse(req.body.toString('utf8')) : req.body;
  const chunks = []; let n = 0;
  for await (const c of req) { n += c.length; if (n > MAX_CONTENT * 4) throw new Error('too large'); chunks.push(c); }
  return JSON.parse(Buffer.concat(chunks).toString('utf8') || 'null');
}

export default async function handler(req, res) {
  res.setHeader('access-control-allow-origin', '*');
  res.setHeader('access-control-allow-headers', 'content-type, accept, mcp-protocol-version, mcp-session-id, authorization');
  res.setHeader('access-control-allow-methods', 'POST, GET, OPTIONS');
  res.setHeader('cache-control', 'no-store');
  if (req.method === 'OPTIONS') { res.statusCode = 204; return res.end(); }
  if (req.method !== 'POST') {
    res.statusCode = 405; res.setHeader('allow', 'POST, OPTIONS'); res.setHeader('content-type', 'application/json');
    return res.end(JSON.stringify(rpcError(null, -32000, 'This MCP server accepts POST requests only (streamable HTTP, stateless).')));
  }
  let body;
  try { body = await readBody(req); } catch {
    res.statusCode = 400; res.setHeader('content-type', 'application/json');
    return res.end(JSON.stringify(rpcError(null, -32700, 'Parse error')));
  }
  const batch = Array.isArray(body);
  const replies = (await Promise.all((batch ? body : [body]).map(handleMessage))).filter(Boolean);
  if (!replies.length) { res.statusCode = 202; return res.end(); }
  res.statusCode = 200; res.setHeader('content-type', 'application/json');
  res.end(JSON.stringify(batch ? replies : replies[0]));
}

export const config = { maxDuration: 60 };

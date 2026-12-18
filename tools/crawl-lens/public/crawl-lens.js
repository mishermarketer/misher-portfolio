/* Crawl Lens front end: streams scan events, animates the spider over a screenshot, renders the three reports. */
(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const NS = 'http://www.w3.org/2000/svg';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const svgEl = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent && parent.appendChild(e); return e; };
  const shortUrl = u => { try { const x = new URL(u); return (x.pathname + x.search) || '/'; } catch { return u || ''; } };
  const KIND_COLOR = { link: '--k-link', ext: '--k-ext', heading: '--k-heading', image: '--k-image', jslink: '--k-jslink', block: '--amber' };
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

  let mode = 'url';
  let S = null; // per-scan state

  /* ---------- input mode tabs ---------- */
  document.querySelectorAll('.mode').forEach(b => b.addEventListener('click', () => {
    mode = b.dataset.mode;
    document.querySelectorAll('.mode').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); x.setAttribute('aria-pressed', x === b); });
    document.querySelectorAll('.field').forEach(f => { f.hidden = f.dataset.for !== mode; });
    $('#url').required = mode === 'url';
    $('#follow').closest('.check').style.visibility = mode === 'url' ? '' : 'hidden';
  }));

  $('#darkBtn').addEventListener('click', e => {
    const on = e.currentTarget.getAttribute('aria-pressed') !== 'true';
    e.currentTarget.setAttribute('aria-pressed', on);
    $('#stage').classList.toggle('dark', on);
  });
  $('#skipBtn').addEventListener('click', () => flushQueue());

  /* ---------- scan ---------- */
  $('#scan').addEventListener('submit', async e => {
    e.preventDefault();
    const body = mode === 'url' ? { url: $('#url').value, follow: $('#follow').checked } : { html: $('#html').value };
    if (mode === 'html' && !body.html.trim()) return showErr('Paste some HTML first.');
    reset();
    $('#go').disabled = true; $('#go span').textContent = 'Crawling…';
    try {
      const res = await fetch('/api/scan', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
      if (!res.ok || !res.body) throw new Error(await res.text() || 'The scanner did not respond.');
      const reader = res.body.getReader(); const dec = new TextDecoder(); let buf = '';
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let i;
        while ((i = buf.indexOf('\n')) >= 0) { const line = buf.slice(0, i); buf = buf.slice(i + 1); if (line.trim()) handle(JSON.parse(line)); }
      }
    } catch (err) { showErr(err.message); }
    $('#go').disabled = false; $('#go span').textContent = 'Release the spider';
  });

  function showErr(m) { const el = $('#err'); el.textContent = m; el.hidden = false; }

  function reset() {
    if (S) S.walking = false;
    S = { queue: [], drawn: new Map(), byHref: new Map(), all: new Map(), prev: null, recent: [], lines: [], sp: null, hop: null, doneAt: 0, n: 0, counts: { links: 0, head: 0, img: 0, pages: 0 }, userScrollAt: 0, lastScroll: 0, pageEls: [], nodes: [] };
    $('#err').hidden = true;
    $('#lab').hidden = false; $('#reports').hidden = false;
    $('#stageWait').hidden = false; $('#waitMsg').textContent = 'Waking the spider…';
    $('#shot').removeAttribute('src');
    ['#gLines', '#gBoxes', '#gLabels'].forEach(g => { $(g).innerHTML = ''; });
    $('#spider').innerHTML = ''; $('#spider').classList.add('idle');
    $('#log').innerHTML = ''; $('#pages').innerHTML = '<li class="muted">Nothing fetched yet</li>'; $('#pagesNote').textContent = '';
    ['cLinks', 'cHead', 'cImg', 'cPages'].forEach(id => { $('#' + id).textContent = '0'; });
    $('#statusChip').textContent = '…'; $('#statusChip').className = 'pill'; $('#targetUrl').textContent = mode === 'url' ? $('#url').value : 'Pasted HTML';
    $('#rPerf .body').innerHTML = '<p class="muted loading">Measuring…</p>';
    $('#rCrawl .body').innerHTML = '<p class="muted loading">Checking…</p>';
    $('#rCloak .body').innerHTML = '<p class="muted loading">Comparing versions…</p>';
    $('#stage').classList.toggle('dark', $('#darkBtn').getAttribute('aria-pressed') === 'true');
    $('#lab').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function log(msg, sys) {
    const li = document.createElement('li'); if (sys) li.className = 'sys';
    li.innerHTML = msg; const ol = $('#log'); ol.prepend(li);
    while (ol.children.length > 90) ol.lastChild.remove();
  }

  /* ---------- event router ---------- */
  function handle(ev) {
    switch (ev.type) {
      case 'log': log('› ' + esc(ev.msg), true); $('#waitMsg').textContent = ev.msg + '…'; break;
      case 'fetch': {
        const c = $('#statusChip'); c.textContent = ev.status; c.className = 'pill ' + (ev.status === 200 ? 'ok' : 'bad');
        $('#targetUrl').textContent = ev.finalUrl;
        log(`<b style="color:var(--good)">${ev.status}</b> ${esc(shortUrl(ev.finalUrl))} · ${ev.ttfb} ms · ${Math.round(ev.bytes / 1000)} KB HTML`);
        if (ev.botStatus !== ev.status) log(`<b style="color:var(--poor)">Googlebot got ${ev.botStatus}</b>`, true);
        break;
      }
      case 'page': setupStage(ev); break;
      case 'node': addNode(ev); break;
      case 'perf': renderPerf(ev); break;
      case 'psi': renderPsi(ev); break;
      case 'crawl': renderCrawl(ev); break;
      case 'cloak': renderCloak(ev); break;
      case 'error': showErr(ev.msg); log('✕ ' + esc(ev.msg), true); $('#stageWait').hidden = true;
        ['#rPerf', '#rCrawl', '#rCloak'].forEach(id => { const b = $(id + ' .body'); if (b.querySelector('.loading')) b.innerHTML = '<p class="note">Scan stopped before this report was ready.</p>'; });
        break;
      case 'done': log(`✓ Scan finished in ${(ev.ms / 1000).toFixed(1)} s`, true); break;
    }
  }

  /* ---------- the stage ---------- */
  function setupStage(ev) {
    S.page = ev; S.H = ev.height;
    $('#ov').setAttribute('viewBox', `0 0 ${ev.width} ${ev.height}`);
    const img = $('#shot');
    img.onload = () => { $('#stageWait').hidden = true; startCrawl(); };
    img.src = ev.shot;
    ev.els.forEach(e => S.all.set(e.id, e));
    const draw = ev.els.filter(e => e.kind !== 'block').sort((a, b) => (a.y - b.y) || (a.x - b.x));
    S.queue = draw;
    for (const e of draw) if (e.href) { if (!S.byHref.has(e.href)) S.byHref.set(e.href, []); S.byHref.get(e.href).push(e.id); }
  }

  /* ---------- the spider ----------
     A procedural spider walks the page in reading order. Each stop it grabs a batch of elements,
     shooting silk to each one. Its eight legs step in alternating groups and the feet cling to nearby
     text and links. Everything is in page pixels, inside the overlay SVG. */
  const SIZE = 1.5; // spider scale in page pixels
  const LEGS = [10, 6, 2, -2].flatMap((hx, i) => [-1, 1].map(side => ({
    hx: hx * SIZE, side, a: [36, 80, 112, 148][i] * Math.PI / 180, reach: [74, 62, 60, 72][i] * SIZE,
    group: (i % 2) ^ (side > 0 ? 1 : 0),
  })));
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

  function makeSpider(x, y) {
    const g = $('#spider'); g.innerHTML = ''; g.classList.remove('idle');
    const sp = { x, y, ang: Math.PI / 2, legs: [] };
    for (const L of LEGS) sp.legs.push({ ...L, foot: null, from: null, to: null, t: 1,
      path: svgEl('polyline', { class: 'leg' }, g), knee: svgEl('circle', { r: 2.8, class: 'joint' }, g), toe: svgEl('circle', { r: 3.4, class: 'toe' }, g) });
    sp.body = svgEl('g', { class: 'sp-body' }, g);
    svgEl('ellipse', { cx: -14, cy: 0, rx: 15, ry: 10, class: 'abdomen' }, sp.body);
    svgEl('path', { d: 'M-24 0h16M-20 -5l8 5-8 5', class: 'marking' }, sp.body);
    svgEl('ellipse', { cx: 5, cy: 0, rx: 9, ry: 7.5, class: 'thorax' }, sp.body);
    svgEl('path', { d: 'M13 -3 l7 -4 M13 3 l7 4', class: 'palp' }, sp.body);
    svgEl('circle', { cx: 12, cy: -2.4, r: 1.8, class: 'eye' }, sp.body);
    svgEl('circle', { cx: 12, cy: 2.4, r: 1.8, class: 'eye' }, sp.body);
    for (const l of sp.legs) { const r = restPoint(sp, l); l.foot = snap(r[0], r[1]); }
    return sp;
  }
  const rot = (sp, bx, by) => [sp.x + bx * Math.cos(sp.ang) - by * Math.sin(sp.ang), sp.y + bx * Math.sin(sp.ang) + by * Math.cos(sp.ang)];
  const hip = (sp, l) => rot(sp, l.hx, l.side * 5 * SIZE);
  function restPoint(sp, l, lead = [0, 0]) {
    const [bx, by] = [l.hx + Math.cos(l.a) * l.reach, l.side * (5 * SIZE + Math.sin(l.a) * l.reach)];
    const p = rot(sp, bx, by);
    return [p[0] + lead[0], p[1] + lead[1]];
  }
  // feet grab the nearest element edge within reach, so the spider looks like it walks on the text
  function snap(x, y) {
    let best = null, bd = (30 * SIZE) ** 2;
    const b = Math.floor(y / 200);
    for (let k = b - 1; k <= b + 1; k++) for (const e of S.buckets.get(k) || []) {
      const px = clamp(x, e.x, e.x + e.w), py = clamp(y, e.y, e.y + e.h);
      const d = (px - x) ** 2 + (py - y) ** 2;
      if (d < bd) { bd = d; best = [px, py]; }
    }
    return best || [x, y];
  }
  function kneeOf(h, f, L, c) {
    const dx = f[0] - h[0], dy = f[1] - h[1], d = Math.hypot(dx, dy) || 1;
    const half = Math.min(d, 2 * L * .999) / 2, up = Math.sqrt(Math.max(0, L * L - half * half));
    const mx = h[0] + dx / 2, my = h[1] + dy / 2, px = -dy / d, py = dx / d;
    const k1 = [mx + px * up, my + py * up], k2 = [mx - px * up, my - py * up];
    return (k1[0] - c[0]) ** 2 + (k1[1] - c[1]) ** 2 > (k2[0] - c[0]) ** 2 + (k2[1] - c[1]) ** 2 ? k1 : k2;
  }
  function stepLegs(sp, dt, vel) {
    const lead = [vel[0] * 140, vel[1] * 140];
    const busy = [0, 0], needs = [0, 0];
    for (const l of sp.legs) {
      if (l.t < 1) { busy[l.group]++; continue; }
      const r = restPoint(sp, l);
      l.off = Math.hypot(l.foot[0] - r[0], l.foot[1] - r[1]);
      if (l.off > l.reach * .45) needs[l.group]++;
    }
    // tetrapod gait: the two groups of four take turns, so neither group can starve the other
    const mayStep = g => !busy[1 - g] && !(sp.lastGroup === g && needs[1 - g] && !busy[g]);
    for (const l of sp.legs) {
      if (l.t < 1) {
        l.t = Math.min(1, l.t + dt / l.dur);
        const e = ease(l.t);
        l.foot = [l.from[0] + (l.to[0] - l.from[0]) * e, l.from[1] + (l.to[1] - l.from[1]) * e];
        continue;
      }
      const off = l.off;
      if (off > l.reach * .45 && (mayStep(l.group) || off > l.reach * 1.3)) {
        const tgt = restPoint(sp, l, lead);
        l.from = l.foot; l.to = snap(tgt[0], tgt[1]); l.t = 0; l.dur = off > l.reach * 2 ? 70 : 120;
        busy[l.group]++; sp.lastGroup = l.group;
      }
    }
  }
  function drawSpider(sp) {
    for (const l of sp.legs) {
      const h = hip(sp, l), k = kneeOf(h, l.foot, l.reach * .62, [sp.x, sp.y]);
      l.path.setAttribute('points', `${h[0]},${h[1]} ${k[0]},${k[1]} ${l.foot[0]},${l.foot[1]}`);
      l.knee.setAttribute('cx', k[0]); l.knee.setAttribute('cy', k[1]);
      l.toe.setAttribute('cx', l.foot[0]); l.toe.setAttribute('cy', l.foot[1]);
      l.toe.setAttribute('r', l.t < 1 ? 4.6 : 3.4);
    }
    sp.body.setAttribute('transform', `translate(${sp.x} ${sp.y}) rotate(${sp.ang * 180 / Math.PI}) scale(${SIZE})`);
  }

  const centre = e => [e.x + Math.min(e.w, 400) / 2, e.y + e.h / 2];
  function startCrawl() {
    S.buckets = new Map();
    for (const e of S.all.values()) { const k = Math.floor((e.y + e.h / 2) / 200); if (!S.buckets.has(k)) S.buckets.set(k, []); S.buckets.get(k).push(e); }
    if (!S.queue.length || reduceMotion) { flushQueue(); return; }
    const hops = Math.min(S.queue.length, 60);
    S.batch = Math.ceil(S.queue.length / hops);
    const [x, y] = centre(S.queue[0]);
    S.sp = makeSpider(x, Math.max(40, y - 80));
    S.walking = true; S.last = performance.now();
    nextHop();
    requestAnimationFrame(frame);
  }
  function nextHop() {
    if (!S.queue.length) { S.hop = null; finishCrawl(); return; }
    const batch = S.queue.splice(0, S.batch);
    const pts = batch.map(centre);
    const tx = clamp(pts.reduce((a, p) => a + p[0], 0) / pts.length, 30, S.page.width - 30);
    const ty = clamp(pts.reduce((a, p) => a + p[1], 0) / pts.length, 30, S.H - 30);
    const d = Math.hypot(tx - S.sp.x, ty - S.sp.y);
    S.hop = { batch, sx: S.sp.x, sy: S.sp.y, tx, ty, t: 0, dur: clamp(d / 1.1, 180, 560), dwell: 110, arrived: false };
  }
  function frame(now) {
    if (!S || !S.walking || !S.sp) return;
    const dt = Math.min(50, now - S.last); S.last = now;
    const sp = S.sp, h = S.hop;
    const px = sp.x, py = sp.y;
    if (h) {
      h.t += dt;
      const p = ease(Math.min(1, h.t / h.dur));
      sp.x = h.sx + (h.tx - h.sx) * p; sp.y = h.sy + (h.ty - h.sy) * p;
      if (Math.hypot(h.tx - h.sx, h.ty - h.sy) > 6) {
        const want = Math.atan2(h.ty - h.sy, h.tx - h.sx);
        let da = want - sp.ang; da = Math.atan2(Math.sin(da), Math.cos(da));
        sp.ang += da * (1 - Math.exp(-dt / 90));
      }
      if (h.t >= h.dur && !h.arrived) { h.arrived = true; arrive(h.batch); }
      if (h.arrived && h.t >= h.dur + h.dwell) nextHop();
    }
    stepLegs(sp, dt, [(sp.x - px) / (dt || 16), (sp.y - py) / (dt || 16)]);
    drawSpider(sp);
    follow(sp.y);
    if (!h && now - S.doneAt > 700) { S.walking = false; return; }
    requestAnimationFrame(frame);
  }
  function arrive(batch) {
    const sp = S.sp, head = rot(sp, 20 * SIZE, 0);
    if (S.prev) {
      line(S.prev[0], S.prev[1], sp.x, sp.y, 'ln');
      if (S.recent.length > 4 && S.n % 2 === 0) {
        const o = S.recent[Math.floor(Math.random() * (S.recent.length - 2))];
        if (Math.abs(o[1] - sp.y) < 600) line(o[0], o[1], sp.x, sp.y, 'ln web');
      }
    }
    svgEl('circle', { cx: sp.x, cy: sp.y, class: 'dot', fill: css('--k-link') }, $('#gLines'));
    S.prev = [sp.x, sp.y]; S.recent.push(S.prev); if (S.recent.length > 12) S.recent.shift();
    batch.forEach((e, i) => {
      drawEl(e, true, i < 3);
      const [cx, cy] = centre(e);
      const keep = (S.n + i) % 4 === 0;
      const s = svgEl('line', { x1: head[0], y1: head[1], x2: cx, y2: cy, class: 'silk' + (keep ? ' keep' : ''), pathLength: 1, 'stroke-dasharray': 1 }, $('#gLines'));
      if (!keep) setTimeout(() => s.remove(), 1500);
    });
  }
  function flushQueue() {
    if (!S) return;
    S.hop = null;
    while (S.queue.length) drawEl(S.queue.shift(), false, false);
    finishCrawl();
  }
  function finishCrawl() { S.doneAt = performance.now(); if (!S.sp) $('#spider').classList.add('idle'); applyNodeStates(); }

  function drawEl(e, animate, logIt) {
    if (S.drawn.has(e.id)) return S.drawn.get(e.id);
    S.n++;
    const swipe = e.kind === 'link' && S.n % 13 === 0 && e.w < 500;
    const rect = svgEl('rect', { x: e.x - 2, y: e.y - 2, width: e.w + 4, height: e.h + 4, class: `box k-${e.kind}${swipe ? ' swipe' : ''}` }, $('#gBoxes'));
    if (!animate) rect.style.animation = 'none';
    S.drawn.set(e.id, rect);
    if (e.kind !== 'block') {
      if (animate && (e.kind === 'heading' || (e.text && S.n % 9 === 0))) label(e);
      count(e);
      if (logIt) {
        const what = e.kind === 'heading' ? `H${e.level}` : e.kind === 'image' ? 'IMG' : e.kind === 'jslink' ? 'FAKE' : e.kind === 'ext' ? 'EXT' : 'GET';
        log(`<b style="color:var(${KIND_COLOR[e.kind]})">${what}</b> ${esc(e.href ? shortUrl(e.href) : e.text || '')}`);
      }
    }
    return rect;
  }
  function line(x1, y1, x2, y2, cls) {
    const l = svgEl('line', { x1, y1, x2, y2, class: cls, pathLength: 1, 'stroke-dasharray': 1 }, $('#gLines'));
    S.lines.push(l);
    if (S.lines.length > 40) S.lines[S.lines.length - 41].classList.add('old');
  }
  function label(e) {
    const txt = (e.kind === 'heading' ? e.text : (e.text || shortUrl(e.href))).slice(0, 34);
    if (!txt) return;
    svgEl('text', { x: e.x + e.w + 8, y: e.y + Math.min(e.h, 30) - 4, class: 'lbl' + (e.kind === 'heading' && e.level === 1 ? ' big' : ''), fill: css(KIND_COLOR[e.kind]) }, $('#gLabels')).textContent = txt;
  }
  function count(e) {
    const c = S.counts;
    if (e.kind === 'heading') c.head++; else if (e.kind === 'image') c.img++; else c.links++;
    $('#cLinks').textContent = c.links; $('#cHead').textContent = c.head; $('#cImg').textContent = c.img;
  }

  // keep the spider in view unless the person is scrolling the stage themselves
  const stage = $('#stage');
  ['wheel', 'touchmove', 'keydown'].forEach(t => stage.addEventListener(t, () => { if (S) S.userScrollAt = Date.now(); }, { passive: true }));
  function follow(cy) {
    if (!S.page) return;
    const now = Date.now();
    if (now - S.userScrollAt < 2500 || now - S.lastScroll < 250) return;
    const scale = stage.clientWidth / S.page.width;
    const y = cy * scale - stage.clientHeight * 0.45;
    if (Math.abs(stage.scrollTop - y) > stage.clientHeight * 0.2) { stage.scrollTo({ top: y, behavior: 'smooth' }); S.lastScroll = now; }
  }

  /* ---------- internal pages ---------- */
  function addNode(n) {
    S.nodes.push(n);
    const ul = $('#pages'); if (ul.querySelector('.muted')) ul.innerHTML = '';
    const cls = n.blocked || n.error || n.status >= 400 ? 'bad' : n.redirected ? 'redir' : 'ok';
    const st = n.blocked ? 'BLOCK' : n.error ? 'ERR' : n.status;
    const li = document.createElement('li');
    const sub = n.blocked ? `robots.txt · ${n.rule}` : n.error ? n.error : [n.title, n.redirected ? '→ ' + shortUrl(n.finalUrl) : '', n.noindex ? 'noindex' : '', n.ms ? n.ms + ' ms' : ''].filter(Boolean).join(' · ');
    li.innerHTML = `<span class="st ${cls}">${esc(st)}</span><div class="p"><span class="mono">${esc(shortUrl(n.href))}</span><small>${esc(sub)}</small></div>`;
    ul.appendChild(li);
    S.counts.pages++; $('#cPages').textContent = S.counts.pages;
    $('#pagesNote').textContent = `(${S.nodes.length})`;
    log(`<b style="color:var(--${cls === 'ok' ? 'good' : cls === 'redir' ? 'gold' : 'poor'})">${esc(st)}</b> fetched ${esc(shortUrl(n.href))}`);
    applyNodeStates();
  }
  function applyNodeStates() {
    for (const n of S.nodes) {
      const cls = n.blocked || n.error || n.status >= 400 ? 's-bad' : n.redirected ? 's-redir' : 's-ok';
      for (const id of S.byHref.get(n.href) || []) S.drawn.get(id)?.classList.add(cls);
    }
  }

  /* ---------- "show on page" ---------- */
  function focusEls(ids) {
    flushQueue();
    document.querySelectorAll('.box.focus').forEach(b => b.classList.remove('focus'));
    let first = null;
    for (const id of ids) {
      const e = S.all.get(id); if (!e) continue;
      const r = drawEl(e, false, false); r.classList.add('focus');
      if (!first || e.y < first.y) first = e;
    }
    if (!first) return;
    $('#lab').scrollIntoView({ behavior: 'smooth', block: 'start' });
    const scale = stage.clientWidth / S.page.width;
    S.userScrollAt = Date.now();
    stage.scrollTo({ top: first.y * scale - stage.clientHeight * 0.3, behavior: 'smooth' });
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-els]'); if (!b) return;
    focusEls(b.dataset.els.split(',').map(Number));
  });
  const showBtn = (ids, n) => {
    const vis = (ids || []).filter(id => S.all.has(id));
    return vis.length ? `<button type="button" class="show" data-els="${vis.join(',')}">Show ${vis.length > 1 ? 'all ' + vis.length : ''} on page</button>` : '';
  };

  /* ---------- report helpers ---------- */
  const tone = s => s >= 90 ? 'good' : s >= 50 ? 'mid' : 'poor';
  function ring(value, { sm = false, invert = false, suffix = '' } = {}) {
    const r = 40, c = 2 * Math.PI * r;
    const good = invert ? 100 - value : value;
    const col = css('--' + (value === null ? 'muted' : tone(good)));
    const off = value === null ? c : c * (1 - Math.max(0, Math.min(100, value)) / 100);
    const id = 'r' + Math.random().toString(36).slice(2);
    requestAnimationFrame(() => requestAnimationFrame(() => { const v = document.getElementById(id); if (v) v.style.strokeDashoffset = off; }));
    return `<div class="ring${sm ? ' sm' : ''}"><svg viewBox="0 0 100 100"><circle class="track" cx="50" cy="50" r="${r}"/><circle id="${id}" class="val" cx="50" cy="50" r="${r}" stroke="${col}" stroke-dasharray="${c}" stroke-dashoffset="${c}"/></svg><b style="color:${col}">${value === null ? '–' : value + suffix}</b></div>`;
  }
  const ms = v => v >= 1000 ? (v / 1000).toFixed(2) + ' s' : Math.round(v) + ' ms';
  const kb = b => b > 1e6 ? (b / 1e6).toFixed(1) + ' MB' : Math.round(b / 1e3) + ' KB';
  const grade = (v, good, poor) => v <= good ? 'good' : v <= poor ? 'mid' : 'poor';

  /* ---------- A: performance ---------- */
  function renderPerf(p) {
    const box = $('#rPerf .body');
    if (p.error) { box.innerHTML = `<p class="note">${esc(p.error)}</p><div id="psiBox"></div>`; return; }
    const m = p.metrics;
    const tiles = [
      ['TTFB', ms(m.ttfb), grade(m.ttfb, 800, 1800)], ['FCP', ms(m.fcp), grade(m.fcp, 1800, 3000)], ['LCP', ms(m.lcp), grade(m.lcp, 2500, 4000)],
      ['CLS', m.cls.toFixed(3), grade(m.cls, 0.1, 0.25)], ['TBT', ms(m.tbt), grade(m.tbt, 200, 600)], ['Load', ms(m.load), grade(m.load, 2500, 5000)],
      ['Requests', m.requests, grade(m.requests, 60, 120)], ['Weight', kb(m.bytes), grade(m.bytes, 1.6e6, 4e6)], ['3rd-party', m.thirdParty + ' hosts', grade(m.thirdParty, 5, 12)],
    ];
    const label = p.score === null ? 'Could not time this load' : p.score >= 90 ? 'Fast' : p.score >= 50 ? 'Needs work' : 'Slow';
    box.innerHTML = `
      <div class="hero">${ring(p.score)}<div><h4>${label}</h4><p>Lab estimate on desktop Chrome, no throttling, using Lighthouse’s scoring curves for FCP, LCP, TBT and CLS.</p></div></div>
      <div class="metrics">${tiles.map(([k, v, g]) => `<div class="metric ${g}"><span>${k}</span><b>${esc(v)}</b></div>`).join('')}</div>
      <div class="sub">Google Lighthouse · mobile</div>
      <div id="psiBox">${S.psi ? '' : '<p class="note loading">Waiting for PageSpeed Insights (takes 20–60 s)…</p>'}</div>
      <div class="sub">What to fix</div>
      ${p.opps.length ? `<ul class="issues">${p.opps.map(o => `
        <li class="issue medium"><div class="t"><h5>${esc(o.title)}</h5>${o.save ? `<span class="sev">save ~${esc(o.save)}</span>` : ''}</div>
        ${o.where?.length ? `<div class="w"><ul>${o.where.map(w => `<li>${esc(w)}</li>`).join('')}</ul></div>` : ''}
        <p class="f">${esc(o.fix)}</p>${showBtn(o.els)}</li>`).join('')}</ul>` : '<p class="note">No obvious speed problems found.</p>'}`;
    if (S.psi) renderPsi(S.psi);
  }
  function renderPsi(r) {
    S.psi = r;
    const box = $('#psiBox'); if (!box) return;
    if (r.error) { box.innerHTML = `<p class="note">PageSpeed Insights: ${esc(r.error)}</p>`; return; }
    const names = { performance: 'Performance', accessibility: 'Accessibility', 'best-practices': 'Best practices', seo: 'SEO' };
    const f = r.field || {};
    const fld = [['LCP', f.lcp, v => ms(v)], ['INP', f.inp, v => ms(v)], ['CLS', f.cls, v => (v / 100).toFixed(2)]].filter(x => x[1]);
    box.innerHTML = `<div class="psi">${Object.entries(names).filter(([k]) => k in r.scores).map(([k, n]) => `<div class="one">${ring(r.scores[k], { sm: true })}${n}</div>`).join('')}</div>
      ${fld.length ? `<div class="sub">Real users (Chrome UX Report, ${r.fieldScope === 'origin' ? 'whole site' : 'this page'})</div>
      <div class="metrics">${fld.map(([k, v, fmt]) => `<div class="metric ${v.cat === 'FAST' ? 'good' : v.cat === 'AVERAGE' ? 'mid' : 'poor'}"><span>${k} · p75</span><b>${fmt(v.p75)}</b></div>`).join('')}</div>` : ''}`;
  }

  /* ---------- B: crawlability ---------- */
  function renderCrawl(c) {
    const box = $('#rCrawl .body');
    const n = { high: 0, medium: 0, low: 0 }; c.issues.forEach(i => n[i.sev]++);
    box.innerHTML = `
      <div class="hero">${ring(c.score)}<div><h4>${c.score >= 90 ? 'Easy to crawl' : c.score >= 60 ? 'Some blockers' : 'Hard to crawl'}</h4>
      <p>${n.high} critical · ${n.medium} warnings · ${n.low} notices</p></div></div>
      ${c.issues.length ? `<ul class="issues">${c.issues.map(i => `
        <li class="issue ${i.sev}"><div class="t"><h5>${esc(i.title)}</h5><span class="sev">${i.sev === 'high' ? 'critical' : i.sev === 'medium' ? 'warning' : 'notice'}</span></div>
        ${Array.isArray(i.where) ? `<div class="w"><ul>${i.where.slice(0, 8).map(w => `<li>${esc(w)}</li>`).join('')}${i.where.length > 8 ? `<li>…and ${i.where.length - 8} more</li>` : ''}</ul></div>` : i.where ? `<p class="w">${esc(i.where)}</p>` : ''}<p class="f">${esc(i.fix)}</p>${showBtn(i.els)}</li>`).join('')}</ul>` : '<p class="note">No crawlability issues found.</p>'}
      ${c.passes.length ? `<details class="passes"><summary>${c.passes.length} checks passed</summary><ul>${c.passes.map(p => `<li>${esc(p)}</li>`).join('')}</ul></details>` : ''}`;
  }

  /* ---------- C: cloaking ---------- */
  function renderCloak(c) {
    const box = $('#rCloak .body');
    if (c.error) { box.innerHTML = `<p class="note">${esc(c.error)}</p>`; return; }
    const barCol = d => css('--' + (d <= 0.05 ? 'good' : d <= 0.3 ? 'mid' : 'poor'));
    const ub = c.userOnlyBlocks || [];
    box.innerHTML = `
      <div class="hero">${ring(c.pct, { invert: true, suffix: c.pct === null ? '' : '%' })}<div><span class="verdict ${c.verdict.level}">${esc(c.verdict.label)}</span>
      <p>${esc(c.verdict.text)}</p></div></div>
      ${c.signals.length ? `<table class="sig"><thead><tr><th>Signal</th><th>Visitor</th><th>Googlebot</th><th>Diff</th></tr></thead><tbody>
      ${c.signals.map(s => `<tr><td>${esc(s.name)}</td><td class="v" title="${esc(s.user)}">${esc(s.user)}</td><td class="v" title="${esc(s.bot)}">${esc(s.bot)}</td>
        <td><div class="bar" title="${Math.round(s.diff * 100)}% different"><i style="width:${Math.max(4, s.diff * 100)}%;background:${barCol(s.diff)}"></i></div></td></tr>`).join('')}
      </tbody></table>` : ''}
      ${c.botOnlyText.length ? `<div class="sub">Only Googlebot sees</div><ul class="snips">${c.botOnlyText.map(t => `<li>${esc(t)}</li>`).join('')}</ul>` : ''}
      ${ub.length ? `<div class="sub">Only visitors see (${ub.length} block${ub.length > 1 ? 's' : ''})</div>${showBtn(ub.map(b => b.id))}
        <ul class="snips" style="margin-top:8px">${ub.slice(0, 5).map(b => `<li>${esc(b.text.slice(0, 160))}</li>`).join('')}</ul>` : ''}
      ${c.botOnlyLinks.length ? `<div class="sub">Links only Googlebot gets</div><ul class="snips mono">${c.botOnlyLinks.map(h => `<li>${esc(h)}</li>`).join('')}</ul>` : ''}
      ${c.userOnlyLinks.length ? `<div class="sub">Links only visitors get</div><ul class="snips mono">${c.userOnlyLinks.map(h => `<li>${esc(h)}</li>`).join('')}</ul>` : ''}
      ${c.hiddenText.length ? `<div class="sub">Hidden text on the page (related signal, not in the %)</div><ul class="snips">${c.hiddenText.slice(0, 6).map(h => `<li><b>${esc(h.why)}</b> · ${esc(h.text.slice(0, 140))}</li>`).join('')}</ul>` : ''}
      <div class="sub">How to fix</div><ol class="fixes">${c.fixes.map(f => `<li>${esc(f)}</li>`).join('')}</ol>
      <div class="sub">Limits</div><p class="note">${esc(c.caveat)}</p>`;
  }
})();

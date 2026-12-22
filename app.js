/* Portfolio — shared behaviour: glossy icons, nav, glass tilt, reveals, filters, contact form. */
(function () {
  "use strict";

  /* ---------- Glossy two-tone icon library ---------- */
  var A = "url(#gA)";   // glossy amber
  var O = "url(#gO)";   // glossy orchid
  var D = "#2A0A1C";    // plum ink
  var shine = function (d, w) {
    return '<path d="' + d + '" fill="none" stroke="#fff" stroke-width="' + (w || 1.6) + '" stroke-linecap="round" opacity=".75"/>';
  };

  var ICONS = {
    home: '<path d="M3 21V11a9 9 0 0 1 18 0v10z" fill="' + O + '"/><circle cx="12" cy="13" r="4" fill="' + A + '"/>' + shine("M6 10a6.5 6.5 0 0 1 4-4.2"),
    work: '<g transform="translate(12 10)" fill="' + O + '"><ellipse cx="0" cy="-4.5" rx="3.6" ry="5.4"/><ellipse cx="-5" cy="1.5" rx="5.4" ry="3.6"/><ellipse cx="5" cy="1.5" rx="5.4" ry="3.6"/></g><path d="M12 13v9" stroke="' + A + '" stroke-width="2.6" stroke-linecap="round"/><circle cx="12" cy="10" r="2.4" fill="' + A + '"/>' + shine("M10.4 3.6a2.6 2.6 0 0 1 1.6-1.4", 1.3),
    about: '<path d="M3 22a9 9 0 0 1 18 0z" fill="' + O + '"/><circle cx="12" cy="8" r="5" fill="' + A + '"/>' + shine("M9 6.6a3.4 3.4 0 0 1 2.2-2.2", 1.4),
    resources: '<path d="M4 5a3 3 0 0 1 3-3h13v16H7a3 3 0 0 0-3 3z" fill="' + O + '"/><path d="M4 21a3 3 0 0 1 3-3h13v4H7a3 3 0 0 1-3-1z" fill="' + A + '"/><path d="M9 7h7M9 10.5h5" stroke="#F3E7F1" stroke-width="1.8" stroke-linecap="round"/>' + shine("M6.4 4.2a2 2 0 0 1 1.4-.9", 1.3),
    contact: '<rect x="2" y="5" width="20" height="15" rx="5" fill="' + O + '"/><path d="M5.5 9.5l6.5 4.5 6.5-4.5" fill="none" stroke="' + A + '" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' + shine("M5 7.4h3"),
    open: '<circle cx="12" cy="12" r="10" fill="' + A + '"/><path d="M8.5 15.5l7-7M10 8.5h5.5V14" fill="none" stroke="' + D + '" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' + shine("M5.4 9.6a7 7 0 0 1 4-4.2"),
    back: '<circle cx="12" cy="12" r="10" fill="' + A + '"/><path d="M15 12H8.5M11.5 8.5 8 12l3.5 3.5" fill="none" stroke="' + D + '" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' + shine("M5.4 9.6a7 7 0 0 1 4-4.2"),
    star: '<path d="M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7L12 17.3 5.8 21l1.6-7L2 9.2l7.1-.6z" fill="' + A + '"/><circle cx="12" cy="12" r="3" fill="' + O + '"/>' + shine("M10.6 6.4l.9-2", 1.3),
    heart: '<path d="M12 21s-9-5.5-9-12a5 5 0 0 1 9-3 5 5 0 0 1 9 3c0 6.5-9 12-9 12z" fill="' + O + '"/><circle cx="8" cy="8.5" r="2" fill="' + A + '"/>',
    gallery: '<rect x="2" y="2" width="9" height="9" rx="4.5" fill="' + A + '"/><rect x="13" y="2" width="9" height="9" rx="3" fill="' + O + '"/><rect x="2" y="13" width="9" height="9" rx="3" fill="' + O + '"/><rect x="13" y="13" width="9" height="9" rx="4.5" fill="' + O + '"/>' + shine("M4 5.6a2.6 2.6 0 0 1 1.6-1.6", 1.3),
    cv: '<rect x="4" y="2" width="16" height="20" rx="5" fill="' + O + '"/><path d="M12 7v7M9 11l3 3 3-3M8 18h8" fill="none" stroke="' + A + '" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>' + shine("M7 5h3"),
    pin: '<path d="M12 22s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z" fill="' + O + '"/><circle cx="12" cy="10" r="3" fill="' + A + '"/>' + shine("M7.6 8a4.6 4.6 0 0 1 2.6-2.8"),
    studio: '<path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7" fill="none" stroke="' + A + '" stroke-width="2.2"/><rect x="2" y="7" width="20" height="14" rx="5" fill="' + O + '"/><rect x="2" y="12" width="20" height="3" fill="' + A + '"/>' + shine("M5 9.4h4"),
    idea: '<circle cx="12" cy="10" r="7.5" fill="' + A + '"/><rect x="8.5" y="16" width="7" height="6" rx="2" fill="' + O + '"/>' + shine("M7.4 8.4a4.8 4.8 0 0 1 3-3"),
    tool: '<path d="M4 20l1.2-5.2L15.5 4.5a2.8 2.8 0 0 1 4 4L9.2 18.8z" fill="' + O + '"/><path d="M4 20l1.2-5.2 4 4z" fill="' + A + '"/>' + shine("M14.6 7l1.8-1.8", 1.4),
    note: '<path d="M12 2l2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2z" fill="' + A + '"/><circle cx="19" cy="5" r="2.6" fill="' + O + '"/>' + shine("M10.8 6.6l.6-2", 1.3),
    gift: '<rect x="3" y="10" width="18" height="11" rx="3" fill="' + O + '"/><rect x="2" y="6.5" width="20" height="5" rx="2.5" fill="' + A + '"/><rect x="10.5" y="6.5" width="3" height="14.5" fill="' + A + '"/>' + shine("M4.5 8.4h3", 1.4),
    whatsapp: '<path d="M12 2a10 10 0 0 0-8.7 14.9L2 22l5.3-1.3A10 10 0 1 0 12 2z" fill="' + O + '"/><path d="M8.6 7.2c.3-.4.8-.4 1.1 0l1 1.7c.2.4.1.8-.2 1.1l-.6.5c.6 1.3 1.6 2.3 2.9 2.9l.5-.6c.3-.3.7-.4 1.1-.2l1.7 1c.4.3.4.8 0 1.1l-.8.8c-.6.6-1.5.7-2.3.4-2.6-1-4.6-3-5.6-5.6-.3-.8-.2-1.7.4-2.3z" fill="' + A + '"/>' + shine("M5.4 9.6a7 7 0 0 1 4-4.2"),
    phone: '<rect x="5" y="1.5" width="14" height="21" rx="4.5" fill="' + O + '"/><rect x="7.5" y="4.5" width="9" height="12" rx="2" fill="' + A + '"/><circle cx="12" cy="19.4" r="1.3" fill="' + A + '"/>' + shine("M9 6.6h2.4", 1.3),
    clock: '<circle cx="12" cy="12" r="10" fill="' + O + '"/><path d="M12 6.5V12l3.5 2.5" fill="none" stroke="' + A + '" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' + shine("M5.4 9.6a7 7 0 0 1 4-4.2"),
    motion: '<circle cx="15" cy="12" r="7" fill="' + A + '"/><path d="M2 8h5M3 12h4M2 16h5" stroke="' + O + '" stroke-width="2.4" stroke-linecap="round"/>' + shine("M11.2 10a4.2 4.2 0 0 1 2.6-2.6"),
    brand: '<path d="M12 2l9 5v10l-9 5-9-5V7z" fill="' + O + '"/><circle cx="12" cy="12" r="4" fill="' + A + '"/>' + shine("M6 7.4l3.2-1.8"),
    search: '<circle cx="10.5" cy="10.5" r="7.5" fill="' + O + '"/><circle cx="10.5" cy="10.5" r="4" fill="' + A + '"/><path d="M16 16l5.5 5.5" stroke="' + O + '" stroke-width="3.2" stroke-linecap="round"/>' + shine("M6 8.6a4.8 4.8 0 0 1 2.6-2.6"),
    services: '<circle cx="10.5" cy="10.5" r="7.5" fill="' + O + '"/><circle cx="10.5" cy="10.5" r="4" fill="' + A + '"/><path d="M16 16l5.5 5.5" stroke="' + O + '" stroke-width="3.2" stroke-linecap="round"/>' + shine("M6 8.6a4.8 4.8 0 0 1 2.6-2.6"),
    chart: '<rect x="2" y="13" width="5" height="9" rx="2" fill="' + O + '"/><rect x="9.5" y="8" width="5" height="14" rx="2" fill="' + O + '"/><rect x="17" y="3" width="5" height="19" rx="2" fill="' + A + '"/>' + shine("M18.4 5.4v3", 1.3),
    link: '<rect x="1.5" y="8" width="12" height="8" rx="4" fill="none" stroke="' + O + '" stroke-width="3"/><rect x="10.5" y="8" width="12" height="8" rx="4" fill="none" stroke="' + A + '" stroke-width="3"/>',
    doc: '<path d="M5 2h10l5 5v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z" fill="' + O + '"/><path d="M15 2v5h5z" fill="' + A + '"/><path d="M7 12h9M7 16h6" stroke="' + A + '" stroke-width="2.2" stroke-linecap="round"/>' + shine("M6 5h4"),
    target: '<circle cx="12" cy="12" r="10" fill="' + O + '"/><circle cx="12" cy="12" r="6" fill="#F4EEF2"/><circle cx="12" cy="12" r="3" fill="' + A + '"/>' + shine("M5.4 9.6a7 7 0 0 1 4-4.2"),
    x: '<circle cx="12" cy="12" r="10" fill="' + O + '"/><path d="M8 7.5l8 9M16 7.5l-8 9" stroke="' + A + '" stroke-width="2.6" stroke-linecap="round"/>' + shine("M5.4 9.6a7 7 0 0 1 4-4.2"),
    linkedin: '<rect x="2" y="2" width="20" height="20" rx="6" fill="' + O + '"/><circle cx="7.5" cy="7.6" r="1.8" fill="' + A + '"/><path d="M7.5 11v6M11.5 17v-6M11.5 13.6a2.8 2.8 0 0 1 5.5 0V17" fill="none" stroke="' + A + '" stroke-width="2.4" stroke-linecap="round"/>' + shine("M5 4.6h3"),
    xlogo: '<rect x="2" y="2" width="20" height="20" rx="6" fill="' + O + '"/><path d="M6.6 6.5h3.3l7.5 11h-3.3z" fill="' + A + '"/><path d="M16.8 6.5 7.2 17.5" fill="none" stroke="#F3E7F1" stroke-width="1.8" stroke-linecap="round"/>' + shine("M5 4.6h3"),
    instagram: '<rect x="2" y="2" width="20" height="20" rx="6" fill="' + O + '"/><rect x="6" y="6" width="12" height="12" rx="4" fill="none" stroke="' + A + '" stroke-width="2.2"/><circle cx="12" cy="12" r="2.7" fill="' + A + '"/><circle cx="16.3" cy="7.7" r="1.1" fill="' + A + '"/>' + shine("M5 4.6h3"),
    code: '<rect x="2" y="4" width="20" height="16" rx="5" fill="' + O + '"/><path d="M9 9l-3 3 3 3M15 9l3 3-3 3" fill="none" stroke="' + A + '" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' + shine("M5 6.6h4")
  };

  var DEFS =
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>' +
    '<linearGradient id="gA" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#FFD2BB"/><stop offset=".5" stop-color="#FF8552"/><stop offset="1" stop-color="#D9482F"/></linearGradient>' +
    '<linearGradient id="gO" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#D45C9E"/><stop offset=".55" stop-color="#860E4E"/><stop offset="1" stop-color="#4E052D"/></linearGradient>' +
    "</defs></svg>";

  function iconSVG(name) {
    return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + (ICONS[name] || ICONS.star) + "</svg>";
  }

  document.body.insertAdjacentHTML("afterbegin", DEFS);


  // Fill every [data-icon]
  document.querySelectorAll("[data-icon]").forEach(function (el) {
    el.innerHTML = iconSVG(el.getAttribute("data-icon"));
  });

  /* ---------- Nav ---------- */
  var page = document.body.getAttribute("data-page");
  var NAV = [
    ["home", "/", "Home"],
    ["work", "/work/", "Work"],
    ["about", "/about/", "About"],
    ["services", "/seo-services/", "SEO services"],
    ["resources", "/resources/", "Resources"],
    ["contact", "/contact/", "Contact"]
  ];
  // Pages ship a plain HTML nav (added by scripts/finalize.py) so crawlers see the links;
  // swap its contents for the icon nav.
  var nav = document.querySelector("nav.nav[data-static]") || document.createElement("nav");
  nav.className = "nav";
  nav.setAttribute("aria-label", "Main");
  nav.innerHTML = NAV.map(function (n) {
    var current = n[0] === page || ((page === "post" || page === "news") && n[0] === "resources") || (page === "project" && n[0] === "work");
    return (
      '<a href="' + n[1] + '" data-label="' + (n[3] || n[2]) + '" aria-label="' + n[2] + '"' +
      (current ? ' aria-current="page"' : "") + ">" + iconSVG(n[0]) + "</a>"
    );
  }).join("");
  // Spider mark at the start of the nav: the free SEO tools
  nav.insertAdjacentHTML("afterbegin",
    '<a class="nav-brand" href="/seo-tools/" data-label="Free SEO tools" aria-label="Free SEO tools"' +
    (page === "tools" ? ' aria-current="page"' : "") + '>' +
    '<img src="/assets/logo-spider.svg" alt="" width="32" height="32"></a>');
  if (!nav.parentNode) document.body.insertBefore(nav, document.body.firstChild);

  /* ---------- Motion (skipped for reduced motion / touch) ---------- */
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(pointer: fine)").matches;

  if (!reduce && finePointer) {
    // Glass tilt + glare that follows the cursor
    document.querySelectorAll(".card").forEach(function (card) {
      var noTilt = card.hasAttribute("data-no-tilt");
      card.addEventListener("pointermove", function (e) {
        var r = card.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width;
        var y = (e.clientY - r.top) / r.height;
        card.style.setProperty("--mx", x * 100 + "%");
        card.style.setProperty("--my", y * 100 + "%");
        if (!noTilt) {
          var strength = Math.min(5, 900 / r.height);
          card.style.setProperty("--ry", (x - 0.5) * strength + "deg");
          card.style.setProperty("--rx", (0.5 - y) * strength + "deg");
        }
      });
      card.addEventListener("pointerleave", function () {
        card.style.setProperty("--rx", "0deg");
        card.style.setProperty("--ry", "0deg");
      });
    });

    // Floating project tiles on Home drift with the cursor (parallax)
    var floaters = document.querySelectorAll(".floater");
    if (floaters.length) {
      window.addEventListener("pointermove", function (e) {
        var dx = e.clientX / window.innerWidth - 0.5;
        var dy = e.clientY / window.innerHeight - 0.5;
        floaters.forEach(function (f, i) {
          var k = 14 + i * 7;
          f.style.setProperty("--px", -dx * k + "px");
          f.style.setProperty("--py", -dy * k + "px");
        });
      });
    }
  }

  // Reveal on scroll
  var revealEls = document.querySelectorAll(".reveal");
  document.documentElement.classList.add("reveal-ready"); // turns off the CSS fallback
  if (reduce || !("IntersectionObserver" in window)) {
    revealEls.forEach(function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    // Trigger on any overlap, not a share of the element: a long article is
    // taller than 0.12 / viewport, so a ratio threshold would never fire.
    }, { threshold: 0, rootMargin: "0px 0px -8% 0px" });
    revealEls.forEach(function (el, i) {
      el.style.transitionDelay = Math.min(i, 4) * 60 + "ms";
      io.observe(el);
    });
  }

  /* ---------- Resources filter ---------- */
  var filterBar = document.querySelector("[data-filters]");
  if (filterBar) {
    var posts = document.querySelectorAll("[data-cat]");
    var empty = document.querySelector("[data-empty]");
    filterBar.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-filter]");
      if (!btn) return;
      var f = btn.getAttribute("data-filter");
      filterBar.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b === btn));
      });
      var shown = 0;
      posts.forEach(function (p) {
        var match = f === "all" || p.getAttribute("data-cat") === f;
        p.hidden = !match;
        if (match) shown++;
      });
      if (empty) empty.hidden = shown !== 0;
      document.querySelectorAll("[data-section]").forEach(function (sec) {
        sec.hidden = !sec.querySelector("[data-cat]:not([hidden])") && !sec.matches("[data-cat]:not([hidden])");
      });
    });
  }

  /* ---------- Contact form: opens the visitor's email app ---------- */
  var form = document.querySelector("[data-contact]");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var to = form.getAttribute("data-to");
      var name = form.elements.name.value.trim();
      var email = form.elements.email.value.trim();
      var msg = form.elements.message.value.trim();
      var body = msg + "\n\n— " + name + " (" + email + ")";
      window.location.href =
        "mailto:" + to + "?subject=" + encodeURIComponent("Project enquiry from " + name) +
        "&body=" + encodeURIComponent(body);
      var note = form.querySelector(".form-note");
      if (note) note.textContent = "Opening your email app…";
    });
  }

  /* ---------- Newsletter: emails the sign-up to the address in data-to ---------- */
  document.querySelectorAll("[data-newsletter]").forEach(function (news) {
    news.addEventListener("submit", function (e) {
      e.preventDefault();
      var to = news.getAttribute("data-to");
      var email = news.elements.email.value.trim();
      window.location.href =
        "mailto:" + to + "?subject=" + encodeURIComponent("Newsletter sign-up") +
        "&body=" + encodeURIComponent("Please add me to the newsletter: " + email);
      var note = news.parentElement.querySelector(".form-note");
      if (note) note.textContent = "Opening your email app. Hit send to subscribe.";
    });
  });


  /* ---------- Title search (Resources and SEO Zombie mastheads) ---------- */
  // Every word typed has to appear somewhere in a post's title, in any order.
  document.querySelectorAll("[data-search]").forEach(function (box) {
    var input = box.querySelector("[data-search-input]");
    var out = box.querySelector("[data-search-results]");
    var items = JSON.parse(box.querySelector("[data-search-index]").textContent);
    var esc = function (t) {
      return t.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
    };
    var reEsc = function (t) { return t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); };
    function run() {
      var q = input.value.trim();
      if (!q) { out.hidden = true; out.innerHTML = ""; return; }
      var words = q.toLowerCase().split(/\s+/);
      var hits = items.filter(function (it) {
        var t = it.t.toLowerCase();
        return words.every(function (w) { return t.indexOf(w) > -1; });
      });
      var mark = new RegExp("(" + words.map(function (w) { return reEsc(esc(w)); }).join("|") + ")", "gi");
      var said = "\u201c" + esc(q) + "\u201d";
      out.innerHTML = hits.length
        ? '<p class="search-count">' + hits.length + (hits.length === 1 ? " post has " : " posts have ") + said + " in the title</p><ul>" +
          hits.map(function (it) {
            return '<li><a href="' + it.u + '"><span class="meta"><span class="cat">' + it.c + "</span><span>" + it.d +
              " · " + it.m + ' min read</span></span><span class="search-title">' + esc(it.t).replace(mark, "<mark>$1</mark>") +
              "</span></a></li>";
          }).join("") + "</ul>"
        : '<p class="search-count">No post has ' + said + " in the title yet. Try a shorter or different word.</p>";
      out.hidden = false;
    }
    input.addEventListener("input", run);
    input.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { input.value = ""; run(); }
    });
    if (input.value) run(); // the browser restored a query on Back
  });


  /* ---------- Today's date (Resources masthead) ---------- */
  document.querySelectorAll("[data-today]").forEach(function (el) {
    el.textContent = new Date().toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  });

  /* ---------- Article: contents highlight + reading progress ---------- */
  var toc = document.querySelector("[data-toc]");
  if (toc) {
    var links = Array.prototype.slice.call(toc.querySelectorAll("a[href^='#']"));
    var targets = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
    var bar = toc.querySelector("[data-progress]");
    var article = document.querySelector(".article");
    var onScroll = function () {
      var current = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top < 140) current = i; });
      links.forEach(function (a, i) { a.classList.toggle("active", i === current); });
      if (bar && article) {
        var r = article.getBoundingClientRect();
        var p = Math.min(1, Math.max(0, (window.innerHeight * 0.4 - r.top) / r.height));
        bar.style.width = (p * 100).toFixed(1) + "%";
      }
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------- Copy buttons on template cards ---------- */
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = btn.closest(".template-card").querySelector("[data-copy-text]").textContent;
      var label = btn.lastChild;
      var done = function () { label.textContent = "Copied"; setTimeout(function () { label.textContent = "Copy"; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, done); else done();
    });
  });

  /* ---------- Share buttons ---------- */
  document.querySelectorAll("[data-share]").forEach(function (el) {
    var url = encodeURIComponent(location.href), title = encodeURIComponent(document.title);
    var kind = el.getAttribute("data-share");
    if (kind === "x") el.href = "https://twitter.com/intent/tweet?url=" + url + "&text=" + title;
    if (kind === "linkedin") el.href = "https://www.linkedin.com/sharing/share-offsite/?url=" + url;
    if (kind === "email") el.href = "mailto:?subject=" + title + "&body=" + url;
    if (kind === "x" || kind === "linkedin") { el.target = "_blank"; el.rel = "noopener"; }
    if (kind === "copy") el.addEventListener("click", function () {
      var note = document.querySelector("[data-share-note]");
      var done = function () { if (note) note.textContent = "Link copied."; };
      if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(done, done); else done();
    });
  });

  // Year in footer
  document.querySelectorAll("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();

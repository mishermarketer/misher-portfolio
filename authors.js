/* Authors shelf: a book slides off the shelf, turns to face you, opens, and its pages turn.
   Book content lives in the page as plain HTML (.book-src); this script only animates it. */
(function () {
  var reader = document.querySelector("[data-reader]");
  if (!reader) return;
  var q = function (s) { return reader.querySelector(s); };
  var book = q("[data-book3d]"), spine = q("[data-spine]"), left = q("[data-left]"), right = q("[data-right]");
  var cover = q("[data-cover]"), coverFront = q("[data-cover-front]"), coverBack = q("[data-cover-back]");
  var folio = q("[data-folio]"), prevBtn = q("[data-prev]"), nextBtn = q("[data-next]"), closeBtn = q("[data-close]");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var EASE = "cubic-bezier(.22,.8,.24,1)";
  var st = null, busy = false;

  function narrow() { return window.innerWidth <= 760; }
  function ms(n) { return reduce ? 0 : n; }

  // Animate el through keyframes and leave it on the last one.
  function tween(el, frames, dur, ease) {
    var last = frames[frames.length - 1];
    Object.keys(last).forEach(function (k) { el.style[k] = last[k]; });
    if (!dur || !el.animate) return Promise.resolve();
    return el.animate(frames, { duration: dur, easing: ease || EASE }).finished.catch(function () {});
  }

  function pagesOf(slug) {
    var src = document.querySelector('.book-src [data-author="' + slug + '"]');
    return Array.prototype.map.call(src.querySelectorAll(".pg"), function (pg, i) {
      var c = pg.cloneNode(true); c.removeAttribute("hidden");
      return c.outerHTML.replace(/<\/section>$/, '<span class="pg-folio">' + (i + 1) + "</span></section>");
    });
  }

  // Where the shelf spine is, as a transform for the closed book (its origin is the spine edge).
  function shelfPose(link) {
    var r = link.getBoundingClientRect(), H = book.offsetHeight, s = r.height / H;
    book.style.setProperty("--T", (r.width / s) + "px");
    var dx = r.right - window.innerWidth / 2, dy = r.top + r.height / 2 - (window.innerHeight / 2 - 20);
    return { far: "translate(" + dx + "px," + dy + "px) scale(" + s + ") rotateY(90deg)",
             up: "translate(" + dx + "px," + (dy - 46) + "px) scale(" + s + ") rotateY(90deg)" };
  }
  function closedPose() { return "translate(" + (-book.offsetWidth / 2) + "px,0px) scale(1) rotateY(0deg)"; }
  function openPose() { return narrow() ? closedPose() : "translate(0px,0px) scale(1) rotateY(0deg)"; }

  function fill(el, html, cls) { el.innerHTML = html || ""; if (cls) el.className = cls; }

  function render() {
    var n = st.pages.length;
    if (narrow()) {
      fill(right, st.pages[st.pos]);
      left.style.visibility = "hidden";
      folio.textContent = "Page " + (st.pos + 1) + " of " + n;
      prevBtn.disabled = st.pos === 0;
      nextBtn.disabled = st.pos >= n - 1;
    } else {
      var k = st.pos;
      fill(left, st.pages[2 * k]);
      fill(right, st.pages[2 * k + 1]);
      left.style.visibility = "visible";
      folio.textContent = "Pages " + (2 * k + 1) + "–" + Math.min(2 * k + 2, n) + " of " + n;
      prevBtn.disabled = k === 0;
      nextBtn.disabled = 2 * k + 2 >= n;
    }
  }

  function open(link, instant) {
    if (busy || st) return;
    busy = true;
    var slug = link.getAttribute("data-book");
    var src = document.querySelector('.book-src [data-author="' + slug + '"]');
    var color = "c-" + src.getAttribute("data-color");
    var name = src.getAttribute("data-name"), first = name.split(" ")[0], rest = name.slice(first.length + 1);
    st = { slug: slug, link: link, pages: pagesOf(slug), pos: 0 };

    reader.setAttribute("aria-label", name + ", author book");
    fill(spine, Array.prototype.filter.call(link.children, function (c) { return !c.classList.contains("sp-tip"); })
      .map(function (c) { return c.outerHTML; }).join(""), "b-spine " + color);
    fill(coverFront, '<p class="cv-eyebrow">Search Notes · Authors</p><div><h2 class="cv-name">' + first + "<br>" + rest +
      '</h2><div class="cv-rule"></div><p class="cv-eyebrow">' + src.getAttribute("data-niche") +
      '</p></div><div class="cv-imprint"><span>' + (link.querySelector(".sp-count") || {}).textContent +
      "</span><span>Vol. 1</span></div>", "b-face b-front " + color);
    fill(coverBack, st.pages[0]);
    fill(right, narrow() ? st.pages[0] : st.pages[1]);
    left.style.visibility = "hidden";
    cover.style.visibility = "visible";
    cover.style.transform = "rotateY(0deg)";

    reader.hidden = false;
    document.documentElement.style.overflow = "hidden";
    var pose = shelfPose(link);
    book.style.transform = pose.far;
    void reader.offsetWidth;
    reader.classList.add("on");
    link.classList.add("is-out");
    var d = instant ? 0 : 1;

    tween(book, [{ transform: pose.far }, { transform: pose.up, offset: 0.22 }, { transform: closedPose() }], ms(900 * d))
      .then(function () {
        return Promise.all([
          tween(cover, [{ transform: "rotateY(0deg)" }, { transform: narrow() ? "rotateY(-90deg)" : "rotateY(-180deg)" }],
            ms(narrow() ? 450 * d : 1000 * d), narrow() ? "ease-in" : EASE),
          tween(book, [{ transform: closedPose() }, { transform: openPose() }], ms(1000 * d))
        ]);
      })
      .then(function () {
        cover.style.visibility = "hidden";
        render();
        reader.classList.add("open");
        busy = false;
        (nextBtn.disabled ? closeBtn : nextBtn).focus({ preventScroll: true });
      });
    history.replaceState(null, "", "#" + slug);
  }

  function close() {
    if (busy || !st) return;
    busy = true;
    reader.classList.remove("open");
    var link = st.link;
    fill(coverBack, st.pages[0]);
    cover.style.visibility = "visible";
    left.style.visibility = "hidden";
    var pose = shelfPose(link);
    Promise.all([
      tween(cover, [{ transform: cover.style.transform }, { transform: "rotateY(0deg)" }], ms(narrow() ? 350 : 750)),
      tween(book, [{ transform: openPose() }, { transform: closedPose() }], ms(750))
    ]).then(function () {
      return tween(book, [{ transform: closedPose() }, { transform: pose.up, offset: 0.78 }, { transform: pose.far }], ms(800));
    }).then(function () {
      link.classList.remove("is-out");
      reader.classList.remove("on");
      return new Promise(function (r) { setTimeout(r, ms(300)); });
    }).then(function () {
      reader.hidden = true;
      document.documentElement.style.overflow = "";
      st = null;
      busy = false;
      link.focus({ preventScroll: true });
    });
    history.replaceState(null, "", location.pathname + location.search);
  }

  function leaf(frontHtml, backHtml) {
    var el = document.createElement("div");
    el.className = "b-leaf";
    el.innerHTML = '<div class="b-face b-front b-page">' + (frontHtml || "") + "</div>" +
      '<div class="b-face b-back b-page">' + (backHtml || "") + "</div>";
    book.appendChild(el);
    return el;
  }

  function turn(dir) {
    if (busy || !st) return;
    var n = st.pages.length, P = st.pages, done;
    if (narrow()) {
      var p = st.pos, to = p + dir;
      if (to < 0 || to >= n) return;
      busy = true;
      if (dir > 0) {
        var f = leaf(P[p]);
        fill(right, P[to]);
        done = tween(f, [{ transform: "rotateY(0deg)" }, { transform: "rotateY(-90deg)" }], ms(420), "ease-in")
          .then(function () { f.remove(); });
      } else {
        var b = leaf(P[to]);
        done = tween(b, [{ transform: "rotateY(-90deg)" }, { transform: "rotateY(0deg)" }], ms(420), "ease-out")
          .then(function () { fill(right, P[to]); b.remove(); });
      }
    } else {
      var k = st.pos, kk = k + dir;
      if (kk < 0 || 2 * kk >= n) return;
      busy = true;
      if (dir > 0) {
        var fl = leaf(P[2 * k + 1], P[2 * kk]);
        fill(right, P[2 * kk + 1]);
        done = tween(fl, [{ transform: "rotateY(0deg)" }, { transform: "rotateY(-180deg)" }], ms(800))
          .then(function () { fill(left, P[2 * kk]); fl.remove(); });
      } else {
        var bl = leaf(P[2 * kk + 1], P[2 * k]);
        bl.style.transform = "rotateY(-180deg)";
        fill(left, P[2 * kk]);
        done = tween(bl, [{ transform: "rotateY(-180deg)" }, { transform: "rotateY(0deg)" }], ms(800))
          .then(function () { fill(right, P[2 * kk + 1]); bl.remove(); });
      }
    }
    st.pos += dir;
    done.then(function () { render(); busy = false; });
  }

  document.querySelectorAll("[data-shelf] [data-book]").forEach(function (link) {
    link.addEventListener("click", function (e) { e.preventDefault(); open(link); });
  });
  nextBtn.addEventListener("click", function () { turn(1); });
  prevBtn.addEventListener("click", function () { turn(-1); });
  closeBtn.addEventListener("click", close);
  reader.addEventListener("click", function (e) { if (e.target === reader) close(); });
  document.addEventListener("keydown", function (e) {
    if (!st) return;
    if (e.key === "Escape") close();
    else if (e.key === "ArrowRight") turn(1);
    else if (e.key === "ArrowLeft") turn(-1);
    else if (e.key === "Tab") { // keep focus inside the reader
      var f = Array.prototype.filter.call(reader.querySelectorAll("button:not([disabled]), a[href]"),
        function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  var lastNarrow = narrow();
  window.addEventListener("resize", function () {
    if (!st || busy || narrow() === lastNarrow) { lastNarrow = narrow(); return; }
    lastNarrow = narrow();
    st.pos = 0;
    book.style.transform = openPose();
    render();
  });

  // The author names in "Everything they've written" open the same book.
  document.querySelectorAll("[data-open-book]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      var spineLink = document.querySelector('[data-shelf] [data-book="' + a.getAttribute("data-open-book") + '"]');
      if (!spineLink) return;
      e.preventDefault();
      spineLink.scrollIntoView({ block: "center", behavior: reduce ? "auto" : "smooth" });
      setTimeout(function () { open(spineLink); }, reduce ? 0 : 450);
    });
  });

  // "Everything they've written": the row of people becomes tabs.
  var idx = document.querySelector("[data-author-index]");
  if (idx) {
    var tabs = Array.prototype.slice.call(idx.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute("aria-controls")); });
    idx.classList.add("is-tabs");
    idx.querySelector('[role="tablist"]').hidden = false;
    panels.forEach(function (p) {
      var more = p.querySelector("[data-ai-more]");
      if (!more) return;
      p.classList.add("is-collapsed");
      more.hidden = false;
      more.addEventListener("click", function () { p.classList.remove("is-collapsed"); more.hidden = true; });
    });
    var select = function (i, focus) {
      tabs.forEach(function (t, j) {
        var on = i === j;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        panels[j].hidden = !on;
        panels[j].classList.toggle("is-in", on && !reduce);
      });
      if (focus) tabs[i].focus();
    };
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(i); });
      t.addEventListener("keydown", function (e) {
        var k = e.key, n = tabs.length;
        if (k === "ArrowRight" || k === "ArrowDown") { e.preventDefault(); select((i + 1) % n, true); }
        else if (k === "ArrowLeft" || k === "ArrowUp") { e.preventDefault(); select((i - 1 + n) % n, true); }
        else if (k === "Home") { e.preventDefault(); select(0, true); }
        else if (k === "End") { e.preventDefault(); select(n - 1, true); }
      });
    });
    select(0);
  }

  // Deep link: /authors/#zahida-misher opens that book.
  var hashLink = location.hash && document.querySelector('[data-shelf] [data-book="' + location.hash.slice(1) + '"]');
  if (hashLink) {
    hashLink.scrollIntoView({ block: "center", behavior: "instant" });
    setTimeout(function () { open(hashLink); }, 500);
  }
})();

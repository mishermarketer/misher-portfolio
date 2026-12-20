/* Free tools: shared helpers */
window.MT = (function () {
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };

  function scan(url, parts) {
    var q = '/api/site-scan/?url=' + encodeURIComponent(url) + (parts ? '&parts=' + parts.join(',') : '');
    return fetch(q).then(function (r) {
      return r.json().catch(function () { return { error: 'The checker sent back something unexpected. Try again.' }; })
        .then(function (d) { if (!r.ok || d.error) throw new Error(d.error || 'Something went wrong.'); return d; });
    });
  }

  function copy(text, btn) {
    var done = function () {
      if (!btn) return;
      var old = btn.textContent; btn.textContent = 'Copied';
      setTimeout(function () { btn.textContent = old; }, 1400);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, done);
    else { var t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); done(); }
  }

  function download(name, text, type) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: type || 'text/plain' }));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
  }

  function loading(el, msg) {
    el.innerHTML = '<div class="card" data-no-tilt><div class="loading"><span class="spinner"></span>' + esc(msg) + '</div></div>';
  }

  // Wires a URL form: prefill from ?url=, keep the address bar in sync so results can be shared.
  function urlForm(form, run) {
    var input = form.querySelector('input');
    var err = form.parentNode.querySelector('.form-error');
    var go = function (url) {
      if (err) err.textContent = '';
      var p = new URLSearchParams(location.search); p.set('url', url);
      history.replaceState(null, '', location.pathname + '?' + p.toString());
      run(url, function (msg) { if (err) err.textContent = msg; });
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = input.value.trim();
      if (!v) { if (err) err.textContent = 'Enter a website address first.'; return; }
      go(v);
    });
    var start = new URLSearchParams(location.search).get('url');
    if (start) { input.value = start; go(start); }
  }

  function host(u) { try { return new URL(u).host.replace(/^www\./, ''); } catch (e) { return u; } }

  return { esc: esc, scan: scan, copy: copy, download: download, loading: loading, urlForm: urlForm, host: host };
})();

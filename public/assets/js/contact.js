/* Wellness With Victoria — contact form (same approach as Book of Memory) */
(function () {
  var f = document.getElementById('contact-form'); if (!f) return;
  var st = f.querySelector('.contact-status'), btn = f.querySelector('button[type=submit]');
  function show(msg, ok) { st.textContent = msg; st.className = 'contact-status ' + (ok ? 'ok' : 'err'); }
  var m = location.search.match(/[?&]contact=(\w+)/);
  if (m) { show(m[1] === 'ok' ? f.dataset.ok : (m[1] === 'captcha' ? f.dataset.cap : f.dataset.err), m[1] === 'ok'); f.scrollIntoView(); }
  f.addEventListener('submit', function (e) {
    if (!window.fetch || !window.FormData) return;
    e.preventDefault();
    var fd = new FormData(f);
    if (!fd.get('cf-turnstile-response')) { show(f.dataset.cap, false); return; }
    btn.disabled = true; show('…', true);
    fetch(f.action, { method: 'POST', body: fd, headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (j.ok) { f.reset(); show(f.dataset.ok, true); }
        else show(j.error === 'captcha' ? f.dataset.cap : f.dataset.err, false);
      })
      .catch(function () { show(f.dataset.err, false); })
      .then(function () { btn.disabled = false; try { window.turnstile && turnstile.reset(); } catch (x) {} });
  });
})();

/* Cookie consent: Google Consent Mode v2. Analytics stays off until the visitor accepts. */
(function () {
  var KEY = 'wwv-consent', box = document.getElementById('consent');
  if (!box) return;
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function apply(v) {
    if (typeof gtag === 'function') gtag('consent', 'update', { analytics_storage: v === 'granted' ? 'granted' : 'denied' });
    window.dataLayer && dataLayer.push({ event: 'consent_update', consent: v });
  }
  if (!get()) box.hidden = false;
  box.addEventListener('click', function (e) {
    var v = e.target.getAttribute('data-consent'); if (!v) return;
    set(v); apply(v); box.hidden = true;
  });
  var s = document.getElementById('cookie-settings');
  if (s) s.addEventListener('click', function () { box.hidden = false; box.querySelector('button').focus(); });
})();

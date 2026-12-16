/* Wellness With Victoria — menu, scroll reveals, parallax, marquee, counters */
(function () {
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  // Menu
  var toggle = document.querySelector('.menu-toggle'), nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var o = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', o);
      toggle.innerHTML = o ? '&#10005;' : '&#9776;';
      document.body.classList.toggle('menu-open', o);
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) toggle.click(); });
  }
  var y = document.getElementById('y'); if (y) y.textContent = new Date().getFullYear();

  // Split headings into words for the line-by-line reveal
  document.querySelectorAll('.split-words').forEach(function (el) {
    var i = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            var w = document.createElement('span'), s = document.createElement('span');
            w.className = 'w'; s.textContent = part; s.style.setProperty('--i', i++);
            w.appendChild(s); frag.appendChild(w);
          });
          n.parentNode.replaceChild(frag, n);
        } else if (n.nodeType === 1 && !n.classList.contains('hl')) { walk(n); }
        else if (n.nodeType === 1) { n.style.setProperty('--i', i); n.classList.add('w'); var s2 = document.createElement('span'); while (n.firstChild) s2.appendChild(n.firstChild); s2.style.setProperty('--i', i++); n.appendChild(s2); }
      });
    })(el);
  });

  // Reveal on scroll
  var targets = document.querySelectorAll('.reveal, .split-words, .pop, [data-count]');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('in');
        if (en.target.hasAttribute('data-count')) count(en.target);
        io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    targets.forEach(function (t) { io.observe(t); });
  } else { targets.forEach(function (t) { t.classList.add('in'); }); }

  // Count-up numbers, e.g. <span data-count="30">30</span>
  function count(el) {
    var to = parseFloat(el.getAttribute('data-count')), pre = el.getAttribute('data-pre') || '';
    if (reduce.matches || !to) return;
    var t0 = null;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / 1400, 1), v = Math.round(to * (1 - Math.pow(1 - p, 3)));
      el.textContent = pre + v;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // Scroll-driven motion: parallax [data-speed], sideways text [data-scroll-x], marquee, header shadow
  var header = document.querySelector('.site-header');
  var par = Array.prototype.slice.call(document.querySelectorAll('[data-speed]'));
  var side = Array.prototype.slice.call(document.querySelectorAll('[data-scroll-x]'));
  var tracks = Array.prototype.slice.call(document.querySelectorAll('.marquee-track'));
  var arcs = Array.prototype.slice.call(document.querySelectorAll('[data-arc]'));
  var lastY = window.scrollY, dir = 1, offset = 0, ticking = false, running = false;

  function frame() {
    var vh = window.innerHeight, sy = window.scrollY;
    if (header) header.classList.toggle('scrolled', sy > 10);
    if (reduce.matches) return;
    par.forEach(function (el) {
      var r = el.parentElement.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return;
      var c = r.top + r.height / 2 - vh / 2;
      el.style.transform = 'translate3d(0,' + (c * parseFloat(el.getAttribute('data-speed'))).toFixed(1) + 'px,0)';
    });
    arcs.forEach(function (tp) {
      var r = tp.closest('svg').getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      tp.setAttribute('startOffset', (-((vh - r.top) / (vh + r.height)) * 40).toFixed(2) + '%');
    });
    side.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return;
      var p = (vh - r.top) / (vh + r.height);
      el.style.transform = 'translate3d(' + ((p - 0.5) * parseFloat(el.getAttribute('data-scroll-x'))).toFixed(1) + '%,0,0)';
    });
  }
  function onScroll() {
    var sy = window.scrollY; if (sy !== lastY) dir = sy > lastY ? 1 : -1; lastY = sy;
    if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; frame(); }); }
  }
  // Marquee: runs constantly, reverses with scroll direction
  function marquee() {
    if (reduce.matches) { running = false; tracks.forEach(function (t) { t.style.transform = ''; }); return; }
    offset -= 0.6 * dir;
    tracks.forEach(function (t) {
      var w = t.scrollWidth / 2; if (!w) return;
      if (offset < -w) offset += w; if (offset > 0) offset -= w;
      t.style.transform = 'translate3d(' + offset + 'px,0,0)';
    });
    requestAnimationFrame(marquee);
  }
  function start() { if (!running && !reduce.matches && tracks.length) { running = true; requestAnimationFrame(marquee); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  if (reduce.addEventListener) reduce.addEventListener('change', function () { par.concat(side).forEach(function (el) { el.style.transform = ''; }); frame(); start(); });
  frame(); start();

  // Autoplaying muted video frames: play only when visible and motion is allowed; tap the button for sound
  var vids = Array.prototype.slice.call(document.querySelectorAll('video[data-auto]'));
  function syncVideos() { vids.forEach(function (v) { if (reduce.matches) { v.pause(); v.controls = true; } }); }
  if ('IntersectionObserver' in window && vids.length) {
    var vo = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (reduce.matches) return; if (en.isIntersecting) { var p = en.target.play(); if (p && p.catch) p.catch(function () {}); } else en.target.pause(); });
    }, { threshold: 0.25 });
    vids.forEach(function (v) { v.removeAttribute('autoplay'); vo.observe(v); });
  }
  syncVideos(); if (reduce.addEventListener) reduce.addEventListener('change', syncVideos);
  document.querySelectorAll('.frame .mute').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.parentNode.querySelector('video'), on = v.muted;
      vids.forEach(function (o) { if (o !== v) { o.muted = true; } });
      document.querySelectorAll('.frame .mute').forEach(function (o) { o.setAttribute('aria-pressed', 'false'); o.innerHTML = '&#128263;'; });
      v.muted = !on; if (on) { v.play(); b.setAttribute('aria-pressed', 'true'); b.innerHTML = '&#128266;'; }
    });
  });

  // Cursor dot (pointer devices only)
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var dot = document.createElement('div'); dot.className = 'cursor-dot'; dot.setAttribute('aria-hidden', 'true'); document.body.appendChild(dot);
    document.addEventListener('mousemove', function (e) { dot.style.opacity = 1; dot.style.left = e.clientX + 'px'; dot.style.top = e.clientY + 'px'; });
    document.addEventListener('mouseover', function (e) { dot.classList.toggle('big', !!e.target.closest('a, button, summary, .tile')); });
    document.addEventListener('mouseleave', function () { dot.style.opacity = 0; });
  }
})();

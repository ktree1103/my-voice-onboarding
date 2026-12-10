/* Slide engine. A deck is <main id="deck"> with one <section class="slide"> per slide.
   → / Space: next step or slide, ←: back, F: fullscreen, Home/End.
   Add ?rec to the URL to hide the presenter bar (the recorder does this) and #3 to open slide 3.
   The recorder drives the deck through window.Deck. */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const W = 1600, H = 900;
  const REC = new URLSearchParams(location.search).has('rec');
  const RM = !REC && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (REC) document.documentElement.classList.add('rec');

  const deck = $('#deck');
  const slides = $$('#deck > .slide');
  const company = document.body.dataset.company || '';
  const logo = document.body.dataset.logo || '';
  const title = document.body.dataset.title || '';

  /* stage + frame around the deck, wipe layer on top, presenter bar below */
  const stage = document.createElement('div'); stage.id = 'stage';
  const frame = document.createElement('div'); frame.id = 'frame';
  deck.before(stage); stage.append(frame); frame.append(deck);
  const wipe = document.createElement('div'); wipe.id = 'wipe'; wipe.setAttribute('aria-hidden', 'true');
  wipe.innerHTML = '<i></i><i></i>'; frame.append(wipe);
  const bar = document.createElement('div'); bar.id = 'bar';
  bar.innerHTML = '<span class="count"></span><span class="sec"></span><span class="track"><i></i></span>' +
    '<button data-a="prev" aria-label="이전">←</button><button data-a="next" aria-label="다음">→</button>' +
    '<button data-a="fs">전체화면 F</button>';
  document.body.append(bar);
  /* gradient shared by the wave blobs of every blue slide */
  document.body.insertAdjacentHTML('afterbegin', '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' +
    '<linearGradient id="gBlob" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/>' +
    '<stop offset="1" stop-color="#fff" stop-opacity=".04"/></linearGradient></defs></svg>');
  const BLOBS = '<svg class="blobs" viewBox="0 0 1600 900" preserveAspectRatio="none" aria-hidden="true">' +
    '<path class="b1" d="M1600 0H980c40 90 150 150 300 170s250 110 320 220z"/>' +
    '<path class="b2" d="M1600 900H900c80-120 230-150 380-190s220-150 320-180z"/>' +
    '<path class="b3" d="M0 900V650c140 30 260 130 420 250z"/></svg>';

  const BLUE = ['cover', 'closing', 'section', 'focus'];
  /* pieces that rise in one after another when a slide opens (steps are left out) */
  const IN = 'h2,.kicker,.lead,.sub,.meta,.mark,.src,.toc>div,.bullets>li,.cards>.card,.steps>li,.stats>.stat,' +
    '.kv>dt,.kv>dd,.tbl,.check>li,.note,.panel,.figure';
  slides.forEach(s => {
    const blue = BLUE.some(c => s.classList.contains(c));
    if (blue) {
      s.classList.add('blue');
      s.insertAdjacentHTML('afterbegin', BLOBS);
      $$('h1,.big', s).forEach(el => el.classList.add('kin'));
    } else {
      /* content slides: section label, thin rule, company mark. data-sec="01 · 근무와 휴가" */
      const parts = (s.dataset.sec || '').split(' · ');
      const h = document.createElement('div'); h.className = 'hdr'; h.setAttribute('aria-hidden', 'true');
      h.innerHTML = '<span class="lb"><b></b><small></small></span><i class="rule"></i>';
      $('b', h).textContent = parts.length > 1 ? parts[1] : parts[0];
      $('small', h).textContent = parts.length > 1 ? 'PART ' + parts[0] : title;
      if (logo) { const im = document.createElement('img'); im.src = logo; im.alt = ''; h.append(im); }
      else { const c = document.createElement('span'); c.className = 'brand'; c.textContent = company; h.append(c); }
      s.prepend(h);
    }
    let k = 0;
    $$(IN, s).forEach(el => {
      if (el.closest('.frag,.with,.hdr,.kin')) return;
      if (el.parentElement.closest('.in')) return;
      el.classList.add('in'); el.style.setProperty('--i', el.tagName === 'DD' ? k - 1 : k++);
    });
    $$('.mascot', s).forEach((el, n) => { el.classList.add('pop'); el.style.setProperty('--p', n + 2); });
  });
  /* headline letters come in one by one */
  $$('.kin').forEach(el => {
    let n = 0;
    (function walk(node) {
      [...node.childNodes].forEach(c => {
        if (c.nodeType === 3) {
          const f = document.createDocumentFragment();
          [...c.textContent].forEach(ch => {
            if (ch === ' ') { f.append(' '); return; }
            const sp = document.createElement('span'); sp.className = 'ch'; sp.style.setProperty('--i', n++); sp.textContent = ch; f.append(sp);
          });
          c.replaceWith(f);
        } else if (c.nodeType === 1 && c.tagName !== 'BR') walk(c);
      });
    })(el);
  });

  let i = -1, busy = false, timers = [];
  const counters = new WeakMap();
  function countUp(el) {
    const to = parseFloat(el.dataset.count), dec = (el.dataset.count.split('.')[1] || '').length;
    /* thousands separators only if the slide wrote the number with them (10,000 yes, 2015 no) */
    if (!('grouped' in el.dataset)) el.dataset.grouped = el.textContent.includes(',') ? '1' : '';
    const fmt = v => v.toLocaleString('ko-KR', { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: !!el.dataset.grouped });
    const id = {}; counters.set(el, id);
    if (RM) { el.textContent = fmt(to); return; }
    const t0 = performance.now() + 350, ms = 1300;
    el.textContent = fmt(0);
    const tick = now => {
      if (counters.get(el) !== id) return;
      const p = Math.max(0, Math.min(1, (now - t0) / ms));
      el.textContent = fmt(to * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
  const runCounts = (root, self) => (self && root.matches('[data-count]') ? [root] : []).concat($$('[data-count]', root))
    .forEach(el => { if (self || !el.closest('.frag,.with')) countUp(el); });

  function fit() {
    const r = stage.getBoundingClientRect(), sc = Math.min(r.width / W, r.height / H);
    frame.style.width = W * sc + 'px'; frame.style.height = H * sc + 'px';
    deck.style.transform = 'scale(' + sc + ')';
  }
  /* .with pieces are not steps of their own: they follow the .frag before them */
  const group = f => {
    const all = $$('.frag,.with', f.closest('.slide')), out = [f];
    for (let k = all.indexOf(f) + 1; k < all.length && all[k].classList.contains('with'); k++) out.push(all[k]);
    return out;
  };
  const reveal = (f, on) => group(f).forEach(el => { el.classList.toggle('shown', on); if (on) runCounts(el, true); });

  function swap(n, fromEnd) {
    slides.forEach((s, k) => s.classList.toggle('on', k === n));
    i = n;
    const s = slides[i];
    $$('.frag', s).forEach(f => reveal(f, !!fromEnd));
    runCounts(s, false);
    $('.count', bar).textContent = String(i + 1).padStart(2, '0') + ' / ' + slides.length;
    $('.sec', bar).textContent = s.dataset.sec || '';
    $('.track i', bar).style.width = ((i + 1) / slides.length * 100) + '%';
    try { history.replaceState(null, '', '#' + (i + 1)); } catch (e) { }
  }
  /* slide change: two diagonal capsules sweep across; the slide is swapped while they cover it */
  function show(n, fromEnd) {
    n = Math.max(0, Math.min(slides.length - 1, n));
    if (n === i) return;
    timers.forEach(clearTimeout); timers = [];
    if (RM || i < 0) { busy = false; swap(n, fromEnd); return; }
    const dir = n > i ? 1 : -1;
    busy = true;
    [...wipe.children].forEach((b, k) => b.animate(
      [{ transform: `rotate(-30deg) translateX(${-3600 * dir}px)` }, { transform: `rotate(-30deg) translateX(${3600 * dir}px)` }],
      { duration: 1000, delay: k * 90, easing: 'cubic-bezier(.7,0,.3,1)' }));
    timers.push(setTimeout(() => swap(n, fromEnd), 540), setTimeout(() => { busy = false; }, 1000));
  }
  function step() {
    const f = $('.frag:not(.shown)', slides[i]);
    if (!f) return false;
    reveal(f, true); return true;
  }
  function next() { if (busy) return; if (!step()) show(i + 1); }
  function prev() {
    if (busy) return;
    const shown = $$('.frag.shown', slides[i]);
    if (shown.length) reveal(shown[shown.length - 1], false); else show(i - 1, true);
  }
  function fs() { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => { }); } catch (e) { } }

  bar.addEventListener('click', e => { const a = e.target.dataset.a; if (a === 'next') next(); else if (a === 'prev') prev(); else if (a === 'fs') fs(); });
  document.addEventListener('keydown', e => {
    if (e.target.tagName === 'BUTTON' && (e.key === ' ' || e.key === 'Enter')) return;
    if (['ArrowRight', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); next(); }
    else if (['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); prev(); }
    else if (e.key === 'Home') show(0); else if (e.key === 'End') show(slides.length - 1);
    else if (e.key === 'f' || e.key === 'F') fs();
  });
  if (!REC) frame.addEventListener('click', e => { const r = frame.getBoundingClientRect(); (e.clientX - r.left) > r.width / 3 ? next() : prev(); });
  window.addEventListener('resize', fit);
  const fromHash = () => { const m = location.hash.match(/^#(\d+)$/); return m ? +m[1] - 1 : 0; };
  window.addEventListener('hashchange', () => { if (fromHash() !== i) show(fromHash()); });

  window.Deck = {
    count: slides.length,
    go: n => show(n - 1),                 // 1-based slide number; the new slide is on after ~0.55 s
    step,                                 // reveal the next .frag; false when none is left
    current: () => i + 1,
    pending: () => $$('.frag:not(.shown)', slides[i]).length,
  };
  fit();
  show(fromHash());
})();

/* Overscroll: keep scrolling past the end of a page and the page lifts a little, its bottom edge
   sags, and a big black dome (a circle as wide in radius as the page) rises underneath with the
   mascot's eyes peeking over the top. Let go and it all springs back.
   At the very top of the landing page the hero eyes get surprised instead.
   It only reacts: the page's own scrolling and the browser's bounce are never blocked or changed. */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const MAX = 170;                      // how far the page can lift, in px
  let pull = 0, shown = 0, vel = 0, raf = 0, idle = 0, touchY = null, topFired = false;

  const css = document.createElement('style');
  css.textContent = `
    .os { position: fixed; left: 0; right: 0; bottom: 0; z-index: 30; height: 0; overflow: hidden; pointer-events: none; }
    .os svg { display: block; width: 100%; height: 100%; }
    .os-eyes { position: absolute; left: 50%; display: flex; gap: 12px; align-items: center;
      transform: translate(calc(-50% + var(--x, 0px)), var(--y, -3px)); transition: transform .3s cubic-bezier(.2,.8,.2,1); }
    .os-eyes i { display: block; width: 16px; height: 30px; border-radius: 99px; background: #f7f7ef; transform: rotate(-8deg) scaleY(var(--b, 1)); transition: transform .09s ease; }
    .os-eyes i + i { margin-top: -10px; }
    .os-eyes.blink i { --b: .1; }
  `;
  document.head.append(css);

  const el = document.createElement('div');
  el.className = 'os';
  el.setAttribute('aria-hidden', 'true');
  el.innerHTML = '<svg preserveAspectRatio="none"></svg><div class="os-eyes"><i></i><i></i></div>';
  document.body.append(el);
  const svg = el.firstElementChild, eyes = el.lastElementChild;
  const shift = [...document.body.children].filter(c => c.tagName !== 'SCRIPT' && c !== el);

  function render(v) {
    const y = Math.max(0, v), W = innerWidth;
    // the page really moves up, so you can scroll a little past the end
    shift.forEach(c => { c.style.transform = y > .5 ? `translateY(${(-y).toFixed(1)}px)` : ''; });
    el.style.height = y.toFixed(1) + 'px';
    if (y < .5) { svg.innerHTML = ''; return; }
    svg.setAttribute('viewBox', `0 0 ${W} ${y.toFixed(1)}`);
    const bow = y * .28;                                   // how far the page's edge sags in the middle
    const top = y * .21;                                   // the dome's top tucks just under that edge
    const bg = getComputedStyle(document.body).backgroundColor;
    svg.innerHTML =
      `<circle cx="${(W / 2).toFixed(1)}" cy="${(top + W).toFixed(1)}" r="${W}" fill="#161616"/>` +
      `<path d="M0 0H${W}V1C${W * .72} ${bow.toFixed(1)} ${W * .28} ${bow.toFixed(1)} 0 1Z" fill="${bg}"/>`;
    // the eyes sit on the dome's crest and come up as it rises
    eyes.style.top = (top + Math.max(12, y * .22)).toFixed(1) + 'px';
    eyes.style.opacity = Math.min(1, Math.max(0, (y - 40) / 50)).toFixed(2);
  }
  render(0);

  function tick() {
    vel += (pull - shown) * 0.18;
    vel *= 0.72;
    shown += vel;
    render(shown);
    if (Math.abs(pull - shown) > 0.3 || Math.abs(vel) > 0.3) raf = requestAnimationFrame(tick);
    else { raf = 0; shown = pull; render(shown); }
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(tick); };
  const release = () => { clearTimeout(idle); idle = setTimeout(() => { pull = 0; kick(); }, 140); };
  const atBottom = () => innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
  const atTop = () => scrollY <= 0;
  function surpriseTop() {
    if (topFired) return;
    topFired = true;
    dispatchEvent(new CustomEvent('mnemo:eyes-surprise'));
    setTimeout(() => { topFired = false; }, 1200);
  }

  // At the top, the eyes only react to a deliberate push upward: not to the momentum of a
  // scroll that just arrived there, and not to one small wheel tick.
  let topSince = atTop() ? 0 : Infinity, upPush = 0, upTimer = 0;
  addEventListener('scroll', () => { if (!atTop()) topSince = Infinity; else if (topSince === Infinity) topSince = performance.now(); }, { passive: true });

  // elastic: the further you pull, the harder it gets
  addEventListener('wheel', e => {
    if (e.deltaY > 0 && atBottom()) { pull = Math.min(MAX, pull + e.deltaY * 0.35 * (1 - pull / (MAX * 1.15))); kick(); release(); }
    else if (e.deltaY < 0 && atTop()) {
      if (performance.now() - topSince < 600) return;   // still coasting in from a scroll
      upPush -= e.deltaY;
      clearTimeout(upTimer); upTimer = setTimeout(() => { upPush = 0; }, 300);
      if (upPush > 260) { upPush = 0; surpriseTop(); }
    }
    else if (pull) { pull = 0; kick(); }
  }, { passive: true });
  // Touch: measure the pull from where the finger was when the page reached its end, not from
  // where the touch started, so a swipe that scrolls down to the bottom doesn't jump straight to full.
  // At the bottom the browser's own bounce is switched off so it doesn't stack with this one.
  // Everywhere else, pull-to-refresh at the top included, the browser behaves as normal.
  const setNativeBounce = on => { document.documentElement.style.overscrollBehaviorY = on ? '' : 'none'; };
  addEventListener('scroll', () => setNativeBounce(!atBottom()), { passive: true });
  setNativeBounce(!atBottom());
  let edgeY = null;
  let touchFromTop = false;
  addEventListener('touchstart', e => { touchY = e.touches[0].clientY; edgeY = atBottom() ? touchY : null; touchFromTop = atTop(); }, { passive: true });
  addEventListener('touchmove', e => {
    if (touchY === null) return;
    const y = e.touches[0].clientY;
    if (atBottom()) {
      if (edgeY === null) edgeY = y;
      const dy = edgeY - y;                     // finger moving up past the end
      pull = dy > 0 ? MAX * (1 - Math.exp(-dy * 0.5 / MAX)) : 0;
      kick();
    } else {
      edgeY = null;
      if (pull) { pull = 0; kick(); }
      if (touchFromTop && atTop() && y - touchY > 110) surpriseTop();
    }
  }, { passive: true });
  addEventListener('touchend', () => { touchY = null; edgeY = null; pull = 0; kick(); }, { passive: true });
  addEventListener('touchcancel', () => { touchY = null; edgeY = null; pull = 0; kick(); }, { passive: true });

  // the eyes look toward the pointer while they're up, and blink now and then
  addEventListener('pointermove', e => {
    if (shown < 40) return;
    const r = eyes.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
    const d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 300);
    eyes.style.setProperty('--x', (dx / d * 5 * k).toFixed(1) + 'px');
    eyes.style.setProperty('--y', (dy / d * 4 * k).toFixed(1) + 'px');
  }, { passive: true });
  const blink = () => {
    if (shown > 40) { eyes.classList.add('blink'); setTimeout(() => eyes.classList.remove('blink'), 140); }
    setTimeout(blink, 2200 + Math.random() * 2600);
  };
  setTimeout(blink, 1800);
})();

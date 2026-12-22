/* The site's bar: Home, Gallery, Music, Adventure Journal. Every page loads this one file:  <script src="/nav.js" defer></script>
   It stays hidden, slides in when the pointer moves (or on a tap, or a Tab key), and leaves again shortly after.
   It has no colour of its own: it softens what is behind it. A page sets --bar on <html> to the colour there, and the text turns dark or light to suit. */
{
  const PAGES = [['Home', '/'], ['Gallery', '/gallery/'], ['Music', '/music/'], ['Adventure Journal', null]];      // null: not built yet, shown dimmed
  const STAY = 1800, FIRST = 3500;                    // how long it stays after the pointer stops, and when the page opens (ms)
  const css = document.createElement('style');
  css.textContent = `
#sitebar{position:fixed;z-index:40;top:0;left:0;right:0;display:flex;justify-content:center;gap:clamp(2px,1.6vw,22px);padding:10px max(12px,env(safe-area-inset-left)) 30px;pointer-events:none;
  color:var(--bar-ink,#f6efe4);
  font:400 17px/1.2 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;opacity:0;transform:translateY(-14px);transition:opacity .45s,transform .45s}
#sitebar::before{content:"";position:absolute;inset:0;z-index:-1;background:color-mix(in srgb,var(--bar,#1a1210) 22%,transparent);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);-webkit-mask:radial-gradient(330px 100% at 50% 0,#000 50%,transparent);mask:radial-gradient(330px 100% at 50% 0,#000 50%,transparent)}
#sitebar.on,#sitebar:focus-within{opacity:1;transform:none}
#sitebar a{display:flex;align-items:center;min-height:44px;padding:0 12px;color:inherit;text-decoration:none;white-space:nowrap;pointer-events:none}
#sitebar.on a[href],#sitebar:focus-within a[href]{pointer-events:auto}
#sitebar span{padding:3px 0;border-bottom:1.5px solid transparent;transition:border-color .2s}
#sitebar a[href]:hover span,#sitebar a[aria-current] span{border-color:currentColor}
#sitebar a:not([href]){opacity:.62;cursor:default}
#sitebar a:focus-visible{outline:2px solid currentColor;outline-offset:-4px;border-radius:6px}
@media(max-width:560px){#sitebar{font-size:15px;gap:0;justify-content:space-between}#sitebar a{padding:0 6px}#sitebar::before{-webkit-mask:linear-gradient(#000 60%,transparent);mask:linear-gradient(#000 60%,transparent)}}
@media(prefers-reduced-motion:reduce){#sitebar{transform:none;transition:none}}`;
  document.head.append(css);
  const bar = document.createElement('nav'); bar.id = 'sitebar'; bar.setAttribute('aria-label', 'Site');
  const here = location.pathname.replace(/index\.html$/, '');
  for (const [name, url] of PAGES) {
    const a = document.createElement('a'), s = document.createElement('span'); s.textContent = name; a.append(s);
    if (url) { a.href = url; if (url === here) a.setAttribute('aria-current', 'page'); } else { a.setAttribute('aria-disabled', 'true'); a.title = 'Coming soon'; }
    bar.append(a);
  }
  document.body.prepend(bar);
  let timer = 0, over = false;
  const hide = () => { if (!over) bar.classList.remove('on'); };
  const show = (ms = STAY) => { bar.classList.add('on'); clearTimeout(timer); timer = setTimeout(hide, ms); };
  let x = -1, y = -1;
  addEventListener('pointermove', e => {               // a real move of the mouse; not while dragging to look around
    const r = bar.getBoundingClientRect(); over = bar.classList.contains('on') && e.pointerType === 'mouse' && e.clientY < r.bottom - 18;
    if (e.buttons || e.pointerType !== 'mouse' || (e.clientX === x && e.clientY === y)) return; x = e.clientX; y = e.clientY; show();
  }, { passive: true, capture: true });
  document.documentElement.addEventListener('pointerleave', e => { if (e.pointerType !== 'mouse') return; over = false; show(600); });
  addEventListener('pointerup', e => { if (e.pointerType !== 'mouse') show(3000); }, { passive: true, capture: true });
  const ink = () => {                                  // dark text on a light page, light text on a dark one
    const c = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); c.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--bar').trim() || '#1a1210';
    c.fillRect(0, 0, 1, 1); const [r, g, b] = c.getImageData(0, 0, 1, 1).data; const L = [r, g, b].map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
    bar.style.setProperty('--bar-ink', .2126 * L[0] + .7152 * L[1] + .0722 * L[2] > .2 ? '#1d1712' : '#f6efe4');
  };
  new MutationObserver(ink).observe(document.documentElement, { attributes: true, attributeFilter: ['style'] }); ink();
  show(FIRST);
}

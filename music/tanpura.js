/* The tanpura's story, written on the back wall of its alcove, behind the instrument. Pointing at the alcove shows the name; a click
   takes the view up to it and the rest appears on either side of the neck.
   room/alcove.webp is the alcove in close-up, from the same seat as base.jpg, and room/tanpura.webp the instrument alone, cut out: the
   words go between the two (made by tools/blender/music_room.py with ONLY=alcove). All sizes below are in the pixels of those pictures,
   three to one pixel of base.jpg, except on the wall, which is 1080 x 1790 of its own units. */
const CROP = [.745, .215], SIZE = [1114, 1923];                                                       // the close-up's top left corner in the room picture (0-1), and its size
const WALL = [[211.7, 484.8], [984.8, 383.9], [984.8, 1738.3], [211.7, 1677.9]], UW = 1080, UH = 1790;    // the back wall: top left, top right, bottom right, bottom left
const HEAD = [530, 520], NECK = [492, 900], PEG = [638, 740], TOP = 414;                                    // where the instrument crosses it, and where the text starts
const FRAME = { x: 575, y: 1010, h: 1560, w: 1180 };                                                         // what fills the window when up close

export function alcove({ box, zoom, back, homography, onclose }) {
  const M = homography(UW, UH, WALL), inverse = new DOMMatrix(M).inverse(), body = document.body.classList;
  const x = ([a, b]) => { const p = inverse.transformPoint(new DOMPoint(a, b, 0, 1)); return p.x / p.w; };      // across the wall, behind a point of the picture
  const dir = new URL('./room/', import.meta.url), left = [30, x(NECK) - 20], right = [x(PEG) + 16, 994];
  box.innerHTML = `<img class="wall" alt=""><div class="words" lang="en">
    <div class="name" style="left:${x(HEAD)}px"><h2>Tanpura</h2><div class="hi" lang="hi">तानपूरा</div><div class="say">taan-POO-raa</div><div class="say more">Click for more</div></div>
    <div class="col" style="left:${left[0]}px;width:${left[1] - left[0]}px;top:${TOP}px"><p>This is my tanpura, handcrafted by skilled artisans in Miraj, Maharashtra, India where this craft thrives.</p><p>The round base is made from gourd and the neck is made from red cedar.</p><p>It has four strings.</p></div>
    <div class="col" style="left:${right[0]}px;width:${right[1] - right[0]}px;top:${TOP}px"><p>The first is tuned to Pa, Ma or Ni, depending on the raga. The middle two are almost always Sa and the last is Sa again, an octave lower.</p><p>Together, their resonance creates an atmosphere that gives the artist and the listener an anchor.</p></div>
  </div><img class="cut" alt="">`;
  const [wall, cut] = box.querySelectorAll('img'), words = box.querySelector('.words'), [A, B] = box.querySelectorAll('.col');
  words.style.transform = M; words.setAttribute('aria-hidden', true);
  let fitted = false, ready = false, open = false, at = null;
  // both columns end on the same line, whatever the font: the largest letters, then the narrowest column, at which they do
  function fit() {
    const w = right[1] - right[0]; let best = null;
    const set = (f, d) => { A.style.fontSize = B.style.fontSize = f + 'px'; B.style.width = w + d + 'px'; return Math.abs(A.offsetHeight - B.offsetHeight); };
    for (let f = 42; f >= 34 && !(best && best[0] === 0); f--) for (const d of [0, 8, 16]) { const e = set(f, d); if (!best || e < best[0]) best = [e, f, d]; if (!e) break; }
    set(best[1], best[2]); fitted = true;
  }
  function move() {
    if (!open || !at) { zoom.style.transform = ''; return; }
    const k = Math.min(innerHeight * .97 / FRAME.h, innerWidth * .97 / FRAME.w) / at.k, cx = at.x + FRAME.x * at.k, cy = at.y + FRAME.y * at.k;
    zoom.style.transform = `translate(${innerWidth / 2 - cx * k}px,${innerHeight / 2 - cy * k}px) scale(${k})`;
  }
  const api = {
    // place: where the room picture is ({ W, H, s, ox, oy }), or null where there is no room
    layout(place) {
      at = place && { k: place.s * place.W / 2560 / 3, x: place.ox + CROP[0] * place.W * place.s, y: place.oy + CROP[1] * place.H * place.s };
      if (!at) { api.close(true); return; }
      box.style.transform = `translate(${at.x}px,${at.y}px) scale(${at.k})`; if (!fitted) fit(); move();
      if (!wall.src) { wall.src = new URL('alcove.webp', dir); cut.src = new URL('tanpura.webp', dir); Promise.all([wall.decode(), cut.decode()]).then(() => { ready = true; }).catch(e => console.warn('tanpura', e)); }
    },
    get ready() { return ready && !!at; }, get opened() { return open; },
    name(on) { body.toggle('named', on && ready); },
    open(byKey) { if (!ready || !at || open) return; open = true; body.add('named', 'near'); words.removeAttribute('aria-hidden'); move(); if (byKey) back.focus({ preventScroll: true }); },
    close(now) { if (!open) return; open = false; body.remove('near', 'named'); words.setAttribute('aria-hidden', true); move(); onclose?.(now); },
  };
  // up close, a click anywhere but on the alcove goes back, and does nothing else
  addEventListener('click', e => { if (!open) return; const b = back.contains(e.target), r = box.getBoundingClientRect(); e.stopPropagation(); e.preventDefault();
    if (b || e.clientX < r.left + r.width * .1 || e.clientX > r.right - r.width * .1) api.close(); }, true);
  addEventListener('keydown', e => { if (open && e.key === 'Escape') { e.stopPropagation(); api.close(); } }, true);
  return api;
}

/* The tower of laps (WebGL, no library): every bit of road is a flat ribbon turned to the screen. index.html says what the page is. */
const $ = s => document.querySelector(s), ride = $('#ride'), stage = $('#stage'), canvas = $('#stage canvas'), words = $('#words'), read = $('#read');
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = v => (v = clamp(v)) * v * (3 - 2 * v), mix = (a, b, k) => a + (b - a) * k, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const LAP = 7, OPEN = 90, CLOSE = 110;                       // how much scrolling (in % of the window's height) a lap takes, the tilt from the map at the start, and the view of the finished tower at the end
const RISE = .0063;                                          // how far each lap lies above the last, in miles; the loop is about half a mile long
const get = (u, how) => fetch(u, { cache: 'no-cache' }).then(r => { if (!r.ok) throw r.status; return r[how](); });

const R = await get('ride.json', 'json').catch(() => null), gl = R && canvas.getContext('webgl', { antialias: true, alpha: false });
if (!gl) { const p = document.createElement('p'); p.id = 'sorry'; p.textContent = R ? 'This browser can’t draw the tower.' : 'The ride didn’t load. Reload the page to try again.'; stage.append(p); read.hidden = true; throw new Error('no tower'); }

/* ---------- the road ---------- */
const N = R.x.length, S = 1 / 16093.44, px = R.x.map(v => v * S), pz = R.y.map(v => -v * S), lapOf = i => i / R.per, high = lap => lap * RISE;
const point = lap => { const f = clamp(lap * R.per, 0, N - 1), i = Math.min(N - 2, Math.floor(f)), k = f - i; return [mix(px[i], px[i + 1], k), high(f / R.per), mix(pz[i], pz[i + 1], k)]; };
const along = (key, lap) => { const V = R[key], f = clamp(lap * R.per / R.every, 0, V.length - 1), i = Math.min(V.length - 2, Math.floor(f)); return mix(V[i], V[i + 1], f - i); };
const build = (n, at, from = 0) => {                                 // two triangles for each step of the road: its two ends, which end and which side a corner is, and how far along it lies
  const v = new Float32Array((n - 1) * 6 * 9); let o = 0;
  for (let i = 0; i < n - 1; i++) { const a = at(i), b = at(i + 1); for (const [e, s] of [[0, -1], [0, 1], [1, -1], [1, -1], [0, 1], [1, 1]]) { v.set([...a, ...b, e, s, lapOf(from + i + e)], o); o += 9; } }
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); return { buf, n: v.length / 9 };
};
const path = build(N, i => [px[i], high(lapOf(i)), pz[i]]);
const once = 3 * R.per, loop = build(R.per + 1, i => { const j = once + (i % R.per); return [px[j], 0, pz[j]]; });      // the bare loop, as on a map

/* ---------- drawing ---------- */
const program = (vs, fs) => { const p = gl.createProgram(); for (const [t, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, 'precision highp float;' + fs]]) { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); } gl.linkProgram(p); return new Proxy({ p }, { get: (o, k) => k in o ? o[k] : o[k] = gl.getUniformLocation(p, k) }); };
const line = program(`attribute vec3 a,b; attribute vec3 c; uniform mat4 view; uniform vec2 size; uniform float wide,near,deep; varying float lap,side,back;
void main(){ vec4 p=view*vec4(a,1.),q=view*vec4(b,1.); vec2 d=(q.xy/q.w-p.xy/p.w)*size; d=length(d)>.0001?normalize(d):vec2(1.,0.); vec4 o=c.x<.5?p:q; float w=wide+2.;
  o.xy+=(vec2(-d.y,d.x)*c.y*w+d*(c.x*2.-1.)*wide*.4)/size*o.w; gl_Position=o; lap=c.z; side=c.y*w; back=clamp((o.w-near)/deep,0.,1.); }`,
`uniform float wide,head,all,bright; uniform vec3 plain; varying float lap,side,back;
vec3 tone(float f){ vec3 a=vec3(.27,.45,.84),b=vec3(.87,.43,.44),c=vec3(1.,.81,.48); return f<.5?mix(a,b,f*2.):mix(b,c,f*2.-1.); }
void main(){ if(lap>head) discard; float e=1.-smoothstep(wide*.5-.6,wide*.5+.6,abs(side)); float fresh=exp(-(head-lap)*1.1)*bright; vec3 k=all>.5?plain:tone(lap/83.); k=mix(k,vec3(1.,.95,.84),fresh*(all>1.5?.2:.75));
  float o=mix(1.,.24,smoothstep(.25,.8,back)); o=all>.5&&all<1.5?.55*bright:mix(o,1.,fresh*.6)*(all>1.5?.74:1.); gl_FragColor=vec4(k,e*o); }`);
const dot = program(`attribute vec3 a; uniform mat4 view; uniform float big; void main(){ gl_Position=view*vec4(a,1.); gl_PointSize=big; }`,
`uniform float star; uniform vec3 tint; void main(){ float r=length(gl_PointCoord-.5)*2.; if(star>0.){ gl_FragColor=vec4(.86,.89,1.,star*(1.-smoothstep(.3,1.,r))); return; } gl_FragColor=vec4(tint,(1.-smoothstep(.17,.22,r))+.55*pow(max(0.,1.-r),2.5)); }`);
const spot = gl.createBuffer(), stars = gl.createBuffer(); let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
gl.bindBuffer(gl.ARRAY_BUFFER, stars); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(Array.from({ length: 220 }, () => [rnd() * 2 - 1, rnd() * 2 - 1, .999]).flat()), gl.STATIC_DRAW);
gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(.029, .038, .078, 1);
const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };

let W, H, D, small, total, under = 0;
function lay() {
  D = Math.min(devicePixelRatio || 1, 2); W = stage.clientWidth; H = stage.clientHeight; small = W <= 900 || W <= H; canvas.width = W * D; canvas.height = H * D; gl.viewport(0, 0, canvas.width, canvas.height);
  { const t = $('#title').getBoundingClientRect().top, q = $('#title').lastElementChild.getBoundingClientRect().bottom; under = small ? clamp((q - t + 24) / H, .3, .68) : 0; }      // on a phone the map goes under the title
  total = OPEN + LAP * R.laps + CLOSE; ride.style.height = (total + 100) / 100 * H + 'px';
  for (const c of words.querySelectorAll('.card')) c.style.top = (OPEN + LAP * (c.dataset.lap - 1)) / 100 * H + H * (small ? .62 : .5) + 'px';
}
const FOV = 26 * Math.PI / 180;
function camera(open, close, lap, turn) {                    // straight down on the map with north up, tipping over to the side as the first lap is ridden; at the end back, to take in the whole tower
  const tall = high(R.laps), aspect = W / H, whole = small ? aspect * (H - 190) / H : Math.min(1, aspect * .5), pitch = mix(mix(89.5, 25, open), 17, close) * Math.PI / 180, yaw = (mix(0, 58, open) + lap * 2.35) * Math.PI / 180 + turn;
  const fit = v => v / 2 / Math.tan(FOV / 2), map = fit(small ? Math.max(.47 / (.95 - under), .26 / aspect) : .62), side = fit(small ? Math.max(.62, .52 / aspect) : .7), end = fit(small ? Math.max(.86, .58 / aspect) : .82);
  const dist = mix(mix(map, side, open), end, close), ty = mix(mix(0, Math.max(high(lap) - .075, high(lap) * .5), open), tall * .5, close);
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), r = [cy, 0, -sy], f = [-sy * cp, -sp, -cy * cp], u = [-sy * sp, cp, -cy * sp], eye = [sy * cp * dist, ty + sp * dist, cy * cp * dist], t = v => -(v[0] * eye[0] + v[1] * eye[1] + v[2] * eye[2]);
  const V = new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, t(r), t(u), -t(f), 1]), k = 1 / Math.tan(FOV / 2), a = .05, b = 20;
  const ox = small ? 0 : mix(.1, .05, open), oy = small ? mix(.05 - under, mix(.02, -.1, close), open) : 0, P = new Float32Array([k / aspect, 0, 0, 0, 0, k, 0, 0, -ox, -oy, (a + b) / (a - b), -1, 0, 0, 2 * a * b / (a - b), 0]);      // ox, oy: where the tower stands in the window
  return { m: mul(P, V), dist };
}
const bind = (buf, prog, list, stride) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf); for (let i = 0; i < 3; i++) gl.disableVertexAttribArray(i); for (const [name, off] of list) { const at = gl.getAttribLocation(prog.p, name); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 3, gl.FLOAT, false, stride, off); } };

/* ---------- the friends: a line in story.txt says who rode which laps; each has a colour, a light and a thread in the tower just outside mine ---------- */
const COLOURS = [[.56, .90, .80], [.90, .74, 1]], story = await get('story.txt', 'text').catch(() => ''), BESIDE = .011;
const beside = (f, out = 1) => { const i = Math.min(N - 2, Math.floor(f)), k = f - i, a = Math.max(0, i - 3), b = Math.min(N - 1, i + 4), dx = px[b] - px[a], dz = pz[b] - pz[a], l = Math.hypot(dx, dz) || 1; return [mix(px[i], px[i + 1], k) - dz / l * BESIDE * out, high(f / R.per) + RISE * (out % 2 ? .5 : 0), mix(pz[i], pz[i + 1], k) + dx / l * BESIDE * out]; };
const friends = [...story.matchAll(/^[ \t]*\[with ([^:\]]+):\s*laps? ([^\]]+)\]/gim)].map((m, n) => {
  const legs = [...m[2].matchAll(/(\d+)(?:\s*(?:to|-|–)\s*(\d+))?/g)].map(q => { const a = clamp(q[1] - 1, 0, R.laps), b = clamp(+(q[2] || q[1]), a, R.laps), from = Math.round(a * R.per); return { a, b, path: build(Math.round((b - a) * R.per) + 1, i => beside(from + i, n + 1), from) }; });
  const colour = COLOURS[n % COLOURS.length], sign = document.createElement('div'); sign.className = 'with'; sign.textContent = `with ${m[1].trim()}`; sign.style.color = `rgb(${colour.map(v => Math.round(v * 255))})`; read.append(sign); return { name: m[1].trim(), legs, colour, sign, place: n + 1 };
});

/* ---------- the numbers and the stops ---------- */
const out = Object.fromEntries([...read.querySelectorAll('[data-k]')].map(e => [e.dataset.k, e])), put = (e, t) => { if (e.textContent !== t) e.textContent = t; };
const labels = R.stops.map(([at, min]) => { const e = document.createElement('div'); e.className = 'stop'; e.textContent = `${min} min stop`; stage.append(e); return { at, e }; });
function numbers(lap) {
  const n = Math.min(R.laps, Math.floor(lap) + 1), m = along('min', lap), h = Math.floor(m / 60);
  put(read.firstElementChild, String(n)); put(out.clock, `${(h + 11) % 12 + 1}:${String(Math.floor(m % 60)).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`);
  for (const f of friends) f.sign.style.opacity = lap < R.laps && f.legs.some(g => lap >= g.a && lap < g.b) ? 1 : 0;
}

/* ---------- scrolling and turning ---------- */
let now = null, turn = 0, spin = 0, held = null, old = '';
const want = () => clamp((scrollY - ride.offsetTop) / H * 100, 0, total);
function frame() {
  requestAnimationFrame(frame); const to = want(); now = now === null || calm || Math.abs(to - now) < .01 ? to : now + (to - now) * .14;
  if (held === null) { turn += spin; spin = Math.abs(spin) < 1e-4 ? 0 : spin * .94; }
  const state = [now.toFixed(3), turn.toFixed(4), W, H, D].join(); if (state === old) return; old = state;
  const open = ease(now / OPEN), lap = now < OPEN ? clamp((now / OPEN - .3) / .7) : clamp(1 + (now - OPEN) / LAP * (R.laps - 1) / R.laps, 0, R.laps), close = ease((now - OPEN - LAP * R.laps) / (CLOSE * .8)), cam = camera(open, close, lap, turn);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(dot.p); bind(stars, dot, [['a', 0]], 12); gl.uniformMatrix4fv(dot.view, false, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); gl.uniform1f(dot.big, 2.4 * D); gl.uniform1f(dot.star, .34); gl.drawArrays(gl.POINTS, 0, 220);
  gl.useProgram(line.p); gl.uniformMatrix4fv(line.view, false, cam.m); gl.uniform2f(line.size, canvas.width / 2, canvas.height / 2);
  const strip = (what, wide, head, all, bright, colour = [.72, .74, .82]) => { gl.uniform3f(line.plain, ...colour); bind(what.buf, line, [['a', 0], ['b', 12], ['c', 24]], 36); gl.uniform1f(line.wide, wide * D); gl.uniform1f(line.head, head); gl.uniform1f(line.all, all); gl.uniform1f(line.bright, bright); gl.uniform1f(line.near, cam.dist - .26); gl.uniform1f(line.deep, .52); gl.drawArrays(gl.TRIANGLES, 0, what.n); };
  strip(loop, 2.2, 99, 1, mix(1.5, .35, open)); if (lap > 0) strip(path, mix(small ? 1.5 : 1.9, small ? 1.1 : 1.5, close), lap, 0, 1 - close);
  for (const f of friends) for (const leg of f.legs) if (lap > leg.a) strip(leg.path, mix(small ? .9 : 1.2, small ? .9 : 1.4, close), lap, 2, 1 - close, f.colour);
  const lights = [[point(lap), [1, .93, .78], 46], ...friends.flatMap(f => f.legs.filter(g => lap >= g.a && lap < g.b).map(g => [beside(Math.max(0, lap - .014 * f.place) * R.per, f.place), f.colour, 42 * Math.min(1, (lap - g.a) * 4, (g.b - lap) * 4)]))];
  if (close < 1) { gl.useProgram(dot.p); gl.uniformMatrix4fv(dot.view, false, cam.m); gl.uniform1f(dot.star, 0); for (const [p, tint, big] of lights.reverse()) { gl.bindBuffer(gl.ARRAY_BUFFER, spot); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(p), gl.DYNAMIC_DRAW); bind(spot, dot, [['a', 0]], 12); gl.uniform3f(dot.tint, ...tint); gl.uniform1f(dot.big, big * D * (1 - close)); gl.drawArrays(gl.POINTS, 0, 1); } }
  numbers(lap); read.style.opacity = Math.min(ease((now - OPEN * .55) / 30), 1 - close);
  let lowest = 1e9; const room = small || close > .5 ? W - 12 : W - Math.max(26, W * .05) - 200;
  for (const { at, e } of labels) {                       // each long stop is named beside the tower, level with its lap
    let x = -1e9, y = 0; for (let i = Math.floor(at) * R.per, j = i + R.per; i < j; i += 2) { const X = px[i], Y = high(lapOf(i)), Z = pz[i], m = cam.m, w = m[3] * X + m[7] * Y + m[11] * Z + m[15], sx = ((m[0] * X + m[4] * Y + m[8] * Z + m[12]) / w + 1) / 2 * W; if (sx > x) { x = sx; y = (1 - (m[1] * X + m[5] * Y + m[9] * Z + m[13]) / w) / 2 * H; } }
    y = Math.min(y, lowest - 21); lowest = y; const on = lap > at && y > 70 && y < H - (small ? 150 : 40) && x + 132 < room;
    e.style.opacity = on ? 1 : 0; e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translateY(-50%)`;
  }
}
canvas.addEventListener('pointerdown', e => { if (e.button) return; held = e.clientX; spin = 0; canvas.setPointerCapture(e.pointerId); canvas.classList.add('held'); });
canvas.addEventListener('pointermove', e => { if (held === null) return; spin = -(e.clientX - held) * .006; turn += spin; held = e.clientX; });
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { held = null; canvas.classList.remove('held'); });

/* ---------- the words ---------- */
const el = (t, c, text) => { const e = document.createElement(t); if (c) e.className = c; if (text) e.textContent = text; return e; };
let into = $('#title'), first = true;
for (const part of story.replace(/\r/g, '').split('\n').filter(l => !/^\s*(\/\/|\[with )/i.test(l)).join('\n').replace(/^[ \t]*(\[(?:lap\s+\d+|end|photo [^\]]*)\]|# .*)[ \t]*$/gim, '\n$1\n').split(/\n\s*\n/)) {
  const s = part.trim(), lap = /^\[lap\s+(\d+)\]$/i.exec(s), photo = /^\[photo ([^\s:\]]+)(?::\s*([^\]]*))?\]$/i.exec(s); if (!s) continue;
  if (lap) { into = el('div', 'card'); into.dataset.lap = clamp(+lap[1], 1, R.laps); words.append(into); continue; } if (/^\[end\]$/i.test(s)) { into = $('#after'); continue; }
  let e; if (photo) { e = el('figure'); const i = el('img'); i.src = `/photos/journal/cheesman/${photo[1]}-1600.jpg`; i.alt = photo[2] || ''; i.loading = 'lazy'; e.append(i); if (photo[2]) e.append(el('figcaption', '', photo[2])); }
  else if (s.startsWith('# ')) e = el('h2', '', s.slice(2)); else e = el('p', into.id === 'title' ? 'more' : '', s.replace(/\s*\n\s*/g, ' '));
  if (into.id === 'title') into.insertBefore(e, into.querySelector('.hint')); else into.append(e);
}
if (new URLSearchParams(location.search).has('guide') && !words.querySelector('.card')) for (const n of [3, 12, 22, 37, 48, 58, 70, 80]) { const c = el('div', 'card guide', `[lap ${n}] in story.txt puts words or a photo here`); c.dataset.lap = n; words.append(c); }
lay(); new ResizeObserver(() => { if (stage.clientWidth !== W || stage.clientHeight !== H) { const k = want(); lay(); if (k > 0 && k < total) scrollTo(0, ride.offsetTop + k * H / 100); if (now !== null) now = k;   /* the same lap in the new size of window */ } }).observe(stage); requestAnimationFrame(frame); window.READY = true;

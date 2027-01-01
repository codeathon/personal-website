/* The land and the run (WebGL, no library): every line is a flat ribbon turned to the screen, and the ground under the lines hides what is behind it. index.html says what the page is. */
const $ = s => document.querySelector(s), run = $('#run'), stage = $('#stage'), canvas = $('#stage canvas'), words = $('#words'), clock = $('#clock');
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = v => (v = clamp(v)) * v * (3 - 2 * v), mix = (a, b, k) => a + (b - a) * k, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const OPEN = 70, CLOSE = 110, PACE = 1.15;                   // scrolling, in % of the window's height: from the whole land down to the runner, back up at the end, and for each minute of the run
const TALL = 1.7;                                            // the hills are drawn this much taller than they are
const PLACES = [['Tunnel Drive', 1.7], ['Royal Gorge Bridge', 16.74], ['Temple Canyon', 24.4]];      // each at its mile
const STILL = new URLSearchParams(location.search).has('still');      // the picture for the night sky: the view at the end of the page, only the lines, on nothing
const get = (u, how) => fetch(u, { cache: 'no-cache' }).then(r => { if (!r.ok) throw r.status; return r[how](); });
const [L, R] = await Promise.all([get('land.json', 'json'), get('ride.json', 'json')]).catch(() => []), gl = R && canvas.getContext('webgl', { antialias: true, alpha: STILL, preserveDrawingBuffer: STILL });
if (!gl) { const p = document.createElement('p'); p.id = 'sorry'; p.textContent = R ? 'This browser can’t draw the land.' : 'The run didn’t load. Reload the page to try again.'; stage.append(p); throw new Error('no land'); }

/* ---------- lines and ground, in km ---------- */
const N = L.run.length, T0 = R.min[0], T1 = R.min[N - 1], up = h => h / 1000 * TALL, P = L.run.map(([x, y, z]) => [x / 1000, up(y + 9), z / 1000]);
const when = t => { let a = 0, b = N - 1; while (b - a > 1) { const c = a + b >> 1; if (R.min[c] <= t) a = c; else b = c; } return a + clamp((t - R.min[a]) / (R.min[b] - R.min[a] || 1)); };      // where on the route, for a time of day
const lerp = (V, f) => { const i = Math.min(N - 2, Math.floor(f)), k = f - i; return [0, 1, 2].map(j => mix(V[i][j], V[i + 1][j], k)); };
const calmPath = P.map((_, i) => { const s = [0, 0, 0]; let w = 0; for (let j = -90; j <= 90; j += 6) { const q = P[clamp(i + j, 0, N - 1)], g = Math.exp(-j * j / 3200); w += g; for (const k of [0, 1, 2]) s[k] += q[k] * g; } return s.map(v => v / w); });      // the route without its bends, for the camera to follow
const ribbon = parts => {                                   // [points, value of each point] → two triangles for each step
  let n = 0; for (const [p] of parts) n += p.length - 1; const v = new Float32Array(n * 54); let o = 0;
  for (const [p, val] of parts) for (let i = 0; i < p.length - 1; i++) for (const [e, s] of [[0, -1], [0, 1], [1, -1], [1, -1], [0, 1], [1, 1]]) { v.set(p[i], o); v.set(p[i + 1], o + 3); v[o + 6] = e; v[o + 7] = s; v[o + 8] = val(i + e); o += 9; }
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW); return { buf, n: n * 6 };
};
const contours = ribbon(L.lines.map(l => { const p = [], f = []; for (let i = 1; i < l.length; i += 3) { p.push([l[i] / 1000, up(l[0]), l[i + 1] / 1000]); f.push(l[i + 2] / 99); } return [p, i => f[i]]; }));
const river = ribbon([[L.river.map(q => [q[0] / 1000, up(q[1] + 4), q[2] / 1000]), i => L.river[i][3] / 99]]), path = ribbon([[P, i => i]]);
const top = Math.max(...L.lines.map(l => l[0])), ground = (() => {
  const { x, z, step, w, h } = L.grid, rows = h.length / w, v = new Float32Array(h.length * 3), tri = [], full = new Int32Array(h.length);
  for (let r = 0; r < rows; r++) { let a = 0; for (let c = 0; c < w; c++) { const i = r * w + c; a += h[i]; full[i] = a; v.set([(x + c * step) / 1000, up(a - 6), (z + r * step) / 1000], i * 3); } }
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < w - 1; c++) { const i = r * w + c; if (full[i] >= 0 && full[i + 1] >= 0 && full[i + w] >= 0 && full[i + w + 1] >= 0) tri.push(i, i + w, i + 1, i + 1, i + w, i + w + 1); }
  const flat = new Float32Array(tri.length * 3); tri.forEach((i, k) => flat.set(v.subarray(i * 3, i * 3 + 3), k * 3)); const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, flat, gl.STATIC_DRAW); return { buf, n: tri.length };
})();

/* ---------- drawing ---------- */
const program = (vs, fs) => { const p = gl.createProgram(); for (const [t, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, 'precision highp float;' + fs]]) { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); } gl.linkProgram(p); return new Proxy({ p }, { get: (o, k) => k in o ? o[k] : o[k] = gl.getUniformLocation(p, k) }); };
const line = program(`attribute vec3 a,b; attribute vec3 c; uniform mat4 view; uniform vec2 size; uniform float wide,focus; varying float val,side,h,far;
void main(){ vec4 p=view*vec4(a,1.),q=view*vec4(b,1.); vec2 d=(q.xy/q.w-p.xy/p.w)*size; d=length(d)>.0001?normalize(d):vec2(1.,0.); vec4 o=c.x<.5?p:q; float w=wide+2.;
  o.xy+=(vec2(-d.y,d.x)*c.y*w+d*(c.x*2.-1.)*wide*.4)/size*o.w; gl_Position=o; val=c.z; side=c.y*w; h=mix(a.y,b.y,c.x); far=o.w/focus; }`,
`uniform float wide,head,kind,top,o; varying float val,side,h,far;
vec3 tone(float f){ vec3 a=vec3(.25,.42,.80),b=vec3(.85,.42,.43),c=vec3(1.,.80,.47); return f<.42?mix(a,b,f/.42):mix(b,c,clamp((f-.42)/.42,0.,1.)); }
void main(){ float e=1.-smoothstep(wide*.5-.6,wide*.5+.6,abs(side)); vec3 k; float s=o;
  if(kind<.5){ k=tone(h/top); s*=val*mix(1.,.45,smoothstep(1.,1.9,far)); } else if(kind<1.5){ k=vec3(.50,.72,.95); s*=val; } else { if(val>head) discard; k=mix(vec3(1.,.90,.70),vec3(1.),exp(-(head-val)*.03)); }
  gl_FragColor=vec4(k,e*s); }`);
const dot = program(`attribute vec3 a; uniform mat4 view; uniform float big; void main(){ gl_Position=view*vec4(a,1.); gl_PointSize=big; }`,
`uniform float star; void main(){ float r=length(gl_PointCoord-.5)*2.; if(star>0.){ gl_FragColor=vec4(.86,.89,1.,star*(1.-smoothstep(.3,1.,r))); return; } gl_FragColor=vec4(1.,.93,.78,(1.-smoothstep(.17,.22,r))+.55*pow(max(0.,1.-r),2.5)); }`);
const plain = program(`attribute vec3 a; uniform mat4 view; void main(){ gl_Position=view*vec4(a,1.); }`, `void main(){ gl_FragColor=vec4(.029,.038,.078,1.); }`);
const spot = gl.createBuffer(), stars = gl.createBuffer(); let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
gl.bindBuffer(gl.ARRAY_BUFFER, stars); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(Array.from({ length: 220 }, () => [rnd() * 2 - 1, rnd() * 2 - 1, .999]).flat()), gl.STATIC_DRAW);
gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(.029, .038, .078, 1); if (STILL) gl.clearColor(0, 0, 0, 0); gl.depthFunc(gl.LEQUAL); gl.enable(gl.POLYGON_OFFSET_FILL);
const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const bind = (buf, prog, list, stride) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf); for (let i = 0; i < 3; i++) gl.disableVertexAttribArray(i); for (const [name, off] of list) { const at = gl.getAttribLocation(prog.p, name); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 3, gl.FLOAT, false, stride, off); } };

/* ---------- the way through the page: how far scrolled ↔ what time it was ---------- */
let W, H, D, small, total, way = [];
function lay() {
  D = Math.min(devicePixelRatio || 1, 2); W = stage.clientWidth; H = stage.clientHeight; small = W <= 900 || W <= H; canvas.width = W * D; canvas.height = H * D; gl.viewport(0, 0, canvas.width, canvas.height);
  way = [[OPEN, T0]]; let half = 0; const cards = [...words.querySelectorAll('.card')];      // the clock goes evenly, but slows down where words or photos need the room
  for (const c of cards) { const t = +c.dataset.min, h = c.offsetHeight / H * 100 / 2, [s, was] = way.at(-1); way.push([Math.max(s + (t - was) * PACE, s + half + h + (half ? small ? 40 : 24 : 30)), t]); half = h; }
  const [s, was] = way.at(-1); way.push([Math.max(s + (T1 - was) * PACE, s + half + 40), T1]); total = way.at(-1)[0] + CLOSE; run.style.height = (total + 100) / 100 * H + 'px';
  cards.forEach((c, i) => c.style.top = way[i + 1][0] / 100 * H + H * (small ? .3 : .5) - c.offsetHeight / 2 + 'px');
}
const time = s => { let i = 1; while (i < way.length - 1 && way[i][0] < s) i++; const [a, t] = way[i - 1], [b, u] = way[i]; return mix(t, u, clamp((s - a) / (b - a))); };

const FOV = 28 * Math.PI / 180, fit = v => v / 2 / Math.tan(FOV / 2);
function camera(open, close, f, turn) {                      // the whole land from the south-east, then beside the runner and slowly round, and the whole land again
  const aspect = W / H, whole = Math.max(0, 1 - open + close), q = lerp(calmPath, f), pitch = mix(27, 41, whole) * Math.PI / 180, yaw = (mix(22, mix(10, 172, f / (N - 1)), 1 - whole) + (STILL ? 150 : close > 0 ? close * 150 : 0)) * Math.PI / 180 + turn;
  const dist = mix(fit(small ? 6.2 : 4.4), fit(STILL ? 9.4 : small ? Math.max(9, 11.2 / aspect) : Math.max(9.2, 17.5 / aspect)), whole), t = [mix(q[0], 0, whole), mix(q[1], up(330), whole), mix(q[2], 0, whole)];
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), r = [cy, 0, -sy], n = [-sy * cp, -sp, -cy * cp], u = [-sy * sp, cp, -cy * sp], eye = [t[0] + sy * cp * dist, t[1] + sp * dist, t[2] + cy * cp * dist], d = v => -(v[0] * eye[0] + v[1] * eye[1] + v[2] * eye[2]);
  const V = new Float32Array([r[0], u[0], -n[0], 0, r[1], u[1], -n[1], 0, r[2], u[2], -n[2], 0, d(r), d(u), -d(n), 1]), k = 1 / Math.tan(FOV / 2), a = 1, b = 120, ox = small || STILL ? 0 : .27 * (1 - close), oy = small && !STILL ? -.3 * (1 - close) : 0;
  return { m: mul(new Float32Array([k / aspect, 0, 0, 0, 0, k, 0, 0, -ox, -oy, (a + b) / (a - b), -1, 0, 0, 2 * a * b / (a - b), 0]), V), dist };
}
const names = PLACES.map(([n, mile]) => { const e = document.createElement('div'); e.className = 'place'; e.textContent = n; stage.append(e); let i = 0; while (i < N - 1 && R.mile[i] < mile) i++; return { i, e }; });

let now = null, turn = 0, spin = 0, held = null, old = '';
const want = () => clamp((scrollY - run.offsetTop) / H * 100, 0, total);
let lead = 0, off = null;      // while the page is at its top, the dot goes the whole way by itself, again and again; it comes back as soon as you scroll
function wander(t) { if (calm || STILL || now > .3) { off = null; lead = lead < .002 ? 0 : lead * .88; return; } off ??= t + 900; const k = ((t - off) % 21000) / 17000; lead = t < off ? lead * .9 : k < 1 ? clamp(k) : k < 1.08 ? 1 : lead * .86; }
function frame(ms) {
  requestAnimationFrame(frame); const to = want(); now = now === null || calm || Math.abs(to - now) < .01 ? to : now + (to - now) * .12; if (held === null) { turn += spin; spin = Math.abs(spin) < 1e-4 ? 0 : spin * .94; }
  wander(ms || 0); const state = [now.toFixed(3), lead, turn.toFixed(4), W, H, D].join(); if (state === old) return; old = state;
  const t = time(now), f = STILL ? N - 1 : Math.max(lead && when(mix(T0, T1, lead)), when(t)), open = STILL ? 0 : ease(now / (OPEN * 1.25)), close = STILL ? 0 : ease((now - total + CLOSE) / (CLOSE * .8)), cam = camera(open, close, f, turn), thick = small ? .85 : 1;
  gl.depthMask(true); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.disable(gl.DEPTH_TEST);
  if (!STILL) { gl.useProgram(dot.p); bind(stars, dot, [['a', 0]], 12); gl.uniformMatrix4fv(dot.view, false, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); gl.uniform1f(dot.big, 2.4 * D); gl.uniform1f(dot.star, .34); gl.drawArrays(gl.POINTS, 0, 220); }
  gl.enable(gl.DEPTH_TEST); gl.colorMask(!STILL, !STILL, !STILL, !STILL); gl.useProgram(plain.p); bind(ground.buf, plain, [['a', 0]], 12); gl.uniformMatrix4fv(plain.view, false, cam.m); gl.polygonOffset(1.5, 4); gl.drawArrays(gl.TRIANGLES, 0, ground.n); gl.polygonOffset(0, 0); gl.colorMask(true, true, true, true); gl.depthMask(false);
  gl.useProgram(line.p); gl.uniformMatrix4fv(line.view, false, cam.m); gl.uniform2f(line.size, canvas.width / 2, canvas.height / 2); gl.uniform1f(line.top, up(top * .92)); gl.uniform1f(line.focus, cam.dist);
  const strip = (what, kind, wide, o, head = 1e9) => { bind(what.buf, line, [['a', 0], ['b', 12], ['c', 24]], 36); gl.uniform1f(line.kind, kind); gl.uniform1f(line.wide, wide * D * (STILL ? 1 : thick)); gl.uniform1f(line.o, o); gl.uniform1f(line.head, head); gl.drawArrays(gl.TRIANGLES, 0, what.n); };
  const all = 1 - open + close; strip(contours, 0, STILL ? 1.3 : mix(1.35, 1.1, clamp(all)), STILL ? .8 : .62); strip(river, 1, STILL ? 4.5 : 2.2, STILL ? .95 : .75);
  gl.disable(gl.DEPTH_TEST); strip(path, 2, 1.6, STILL ? .5 : .2); if (f > 0) strip(path, 2, 2.6, .3, f); gl.enable(gl.DEPTH_TEST); if (f > 0) strip(path, 2, STILL ? 4.2 : 3.4, 1, f); gl.disable(gl.DEPTH_TEST);
  if (!STILL && close < 1) { gl.useProgram(dot.p); bind(spot, dot, [], 12); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(lerp(P, f)), gl.DYNAMIC_DRAW); bind(spot, dot, [['a', 0]], 12); gl.uniformMatrix4fv(dot.view, false, cam.m); gl.uniform1f(dot.big, 50 * D * (1 - close)); gl.uniform1f(dot.star, 0); gl.drawArrays(gl.POINTS, 0, 1); }
  const h = Math.floor(t / 60), c = `${(h + 11) % 12 + 1}:${String(Math.floor(t % 60)).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`; if (clock.textContent !== c) clock.textContent = c; clock.style.opacity = Math.min(ease((now - OPEN * .5) / 30), 1 - close);
  for (const { i, e } of names) { const p = P[i], m = cam.m, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15], x = ((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w + 1) / 2 * W, y = (1 - (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w) / 2 * H; e.style.opacity = !STILL && (all > .8 || Math.abs(R.min[i] - t) < 45) && x > (small ? 0 : W * .36) && x < W - 170 && y > 60 && y < H - 40 ? 1 : 0; e.style.transform = `translate(${(x + 16).toFixed(1)}px,${(y - 20).toFixed(1)}px)`; }
}
canvas.addEventListener('pointerdown', e => { if (e.button) return; held = e.clientX; spin = 0; canvas.setPointerCapture(e.pointerId); canvas.classList.add('held'); });
canvas.addEventListener('pointermove', e => { if (held === null) return; spin = -(e.clientX - held) * .005; turn += spin; held = e.clientX; });
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { held = null; canvas.classList.remove('held'); });

/* ---------- the words ---------- */
const el = (t, c, text) => { const e = document.createElement(t); if (c) e.className = c; if (text) e.textContent = text; return e; }, FILES = '/photos/journal/everything-hurts/';
const story = STILL ? '' : await get('story.txt', 'text').catch(() => ''), after = $('#after'); let into = $('#title');
for (const part of story.replace(/\r/g, '').split('\n').filter(l => !l.trim().startsWith('//')).join('\n').replace(/^[ \t]*(\[(?:\d{1,2}:\d\d ?[ap]m|end|(?:photo|clip) [^\]]*)\]|# .*)[ \t]*$/gim, '\n$1\n').split(/\n\s*\n/)) {
  const s = part.trim(), at = /^\[(\d{1,2}):(\d\d) ?([ap])m\]$/i.exec(s), pic = /^\[(photo|clip) ([^\s:\]]+)(?::\s*([^\]]*))?\]$/i.exec(s); if (!s) continue;
  if (at) { into = el('div', 'card'); into.dataset.min = clamp(at[1] % 12 * 60 + +at[2] + (/p/i.test(at[3]) ? 720 : 0), T0, T1); words.append(into); continue; } if (/^\[end\]$/i.test(s)) { into = after; continue; }
  let e; if (pic) {
    e = el('figure'); const film = /clip/i.test(pic[1]), i = el(film ? 'video' : 'img'); i.onerror = () => { e.remove(); lay(); }; i.onload = i.onloadedmetadata = () => lay();
    if (film) { i.muted = i.loop = i.playsInline = true; i.poster = FILES + pic[2] + '.jpg'; i.preload = 'metadata'; if (!calm) new IntersectionObserver(([v]) => v.isIntersecting ? i.play().catch(() => {}) : i.pause()).observe(i); else i.controls = true; } else i.alt = pic[3] || '';
    i.src = FILES + pic[2] + (film ? '.mp4' : '-1600.jpg'); e.append(i); if (pic[3]) e.append(el('figcaption', '', pic[3]));
  } else if (s.startsWith('# ')) e = el('h2', '', s.slice(2)); else e = el('p', into.id === 'title' ? 'more' : '', s.replace(/\s*\n\s*/g, ' '));
  into.insertBefore(e, into.id === 'title' ? into.querySelector('.hint') : into === after ? after.querySelector('.back') : null);
}
for (const c of [...words.querySelectorAll('.card')].sort((a, b) => a.dataset.min - b.dataset.min)) words.append(c);
lay(); new ResizeObserver(() => { if (stage.clientWidth !== W || stage.clientHeight !== H) { const s = want(), t = time(s), inside = s > OPEN && s < total - CLOSE; lay(); if (inside) { let i = 1; while (i < way.length - 1 && way[i][1] < t) i++; const [a, u] = way[i - 1], [b, v] = way[i], k = mix(a, b, clamp((t - u) / (v - u || 1))); scrollTo(0, run.offsetTop + k * H / 100); now = k; } } }).observe(stage); requestAnimationFrame(frame); window.READY = true;

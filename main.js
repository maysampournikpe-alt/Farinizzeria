'use strict';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const motion = document.documentElement.classList.contains('motion');
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const seg = (p, a, b) => clamp((p - a) / (b - a));
const ease = t => t * t * (3 - 2 * t);
const mix = (a, b, t) => a + (b - a) * t;

/* ---- Open now, always in Edinburg time ---- */
function openState(now = new Date()) {
  const f = Object.fromEntries(new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' })
    .formatToParts(now).map(p => [p.type, p.value]));
  const day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(f.weekday), min = +f.hour * 60 + +f.minute;
  const close = day ? 21 * 60 + 30 : 20 * 60 + 30, till = day ? '9:30 PM' : '8:30 PM';
  if (min >= 660 && min < close) return { day, open: true, text: close - min <= 30 ? `Closing soon, ${till}` : `Open now until ${till}` };
  return { day, open: false, text: min < 660 ? 'Closed, opens 11 AM' : 'Closed, opens 11 AM tomorrow' };
}
function showStatus() {
  const s = openState();
  $$('[data-status]').forEach(el => {
    el.classList.toggle('open', s.open); el.classList.toggle('closed', !s.open);
    el.firstElementChild.textContent = s.text;
  });
  $$('tr[data-days]').forEach(tr => tr.classList.toggle('today', (tr.dataset.days === '0') === (s.day === 0)));
}
showStatus(); setInterval(showStatus, 30000);

/* ---- Menu filter ---- */
const dishes = $$('.dish'), filters = $$('[data-filter]');
function applyFilter(k) {
  filters.forEach(b => b.setAttribute('aria-pressed', b.dataset.filter === k));
  dishes.forEach(d => { d.hidden = k !== 'all' && d.dataset.style !== k; d.classList.add('seen'); });
  $('[data-count]').textContent = `Showing ${dishes.filter(d => !d.hidden).length} dishes`;
}
function filter(k) {
  if (!motion || !document.startViewTransition) return applyFilter(k);
  dishes.forEach((d, i) => d.style.viewTransitionName = 'dish' + i);
  const t = document.startViewTransition(() => applyFilter(k));
  t.ready.catch(() => {}); // a faster second tap skips the first animation
  t.finished.finally(() => dishes.forEach(d => d.style.viewTransitionName = ''));
}
filters.forEach(b => b.addEventListener('click', () => filter(b.dataset.filter)));
$$('[data-go]').forEach(a => a.addEventListener('click', () => applyFilter(a.dataset.go)));

const top_ = $('.top');
const solid = () => top_.classList.toggle('solid', scrollY > innerHeight * .35 || !motion);
addEventListener('scroll', solid, { passive: true }); solid();

if (motion) {
  /* ---- Reveals ---- */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  $$('.menu h2,.dish,.cat-body>*,.visit-info h2').forEach(el => { el.classList.add('rise'); io.observe(el); });

  /* ---- Hero: the Dolce Inferno, built by scroll ---- */
  const hero = $('.hero'), cv = $('.hero canvas'), h1 = $('.hero h1'), intro = $('.intro'), recipe = $('.recipe'), items = $$('.recipe li');
  let cx = cv.getContext('2d');
  const art = {}, load = n => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = `assets/art/${n}.webp`; art[n] = i; });
  Promise.all(['dough-raw', 'toppings'].map(load)).then(() => ['sauce', 'dough-baked', 'cheese', 'honey'].forEach(load));
  const ready = n => art[n] && art[n].naturalWidth > 0;
  // Scroll windows for each step, in recipe order.
  const STEP = { sauce: [.13, .25], moz: [.25, .39], pep: [.38, .53], bake: [.53, .61], ric: [.61, .70], bas: [.68, .78], honey: [.77, .88], slice: [.90, .98] };
  const bits = [];
  const ring = (kind, n, R, first, count, off, size) => {
    for (let i = 0; i < n; i++) {
      const a = i * 2.39996 + off, r = R * Math.sqrt((i + .55) / n);
      bits.push({ kind, i, n, x: Math.cos(a) * r, y: Math.sin(a) * r, rot: a * 1.7, cell: first + i % count, size });
    }
  };
  ring('moz', 17, 385, 8, 3, .4, 190); ring('pep', 17, 372, 0, 3, 1.1, 205); ring('ric', 8, 330, 6, 2, 2.6, 200); ring('bas', 7, 330, 3, 3, 4.4, 205);
  // Where the visible floaters rest before they fall: [x, y] as a share of the screen, then size.
  const REST = { wide: { moz: [[.93, .60, 1.2], [.30, .56, .9]], pep: [[.045, .53, 1.5], [.80, .52, 1.2], [.955, .86, 1.9], [.31, .77, .8]], ric: [[.875, .74, 1.1], [.36, .69, .8]], bas: [[.735, .62, 1.2], [.225, .60, 1.4], [.90, .47, 1.1]] },
    tall: { moz: [[.93, .50, 1.1], [.10, .66, .8]], pep: [[.07, .55, 1.5], [.80, .47, 1.1], [.97, .75, 1.5]], ric: [[.62, .475, .9]], bas: [[.93, .60, 1.3], [.30, .505, 1.2]] } };
  const soft = Object.assign(document.createElement('canvas'), { width: 64, height: 64 });
  { const g = soft.getContext('2d'), r = g.createRadialGradient(32, 32, 4, 32, 32, 32); r.addColorStop(0, '#1a0508a0'); r.addColorStop(1, '#1a050800'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); }
  const mask = Object.assign(document.createElement('canvas'), { width: 700, height: 700 }), mx = mask.getContext('2d');
  let W, H, dpr;
  function size() {
    W = cv.clientWidth; H = cv.clientHeight; dpr = Math.min(devicePixelRatio || 1, 1.75);
    cv.width = W * dpr; cv.height = H * dpr;
  }
  // The assembled pizza is cached and only repainted when something on it changes.
  const plate = Object.assign(document.createElement('canvas'), { width: 1000, height: 1000 }), px = plate.getContext('2d');
  let plateKey = '';
  function pizza(p, D) {
    const key = [seg(p, ...STEP.sauce).toFixed(2), seg(p, ...STEP.bake).toFixed(2), seg(p, ...STEP.honey).toFixed(2), bits.filter(b => fall(b, p) >= 1).length, Object.keys(art).filter(ready).length].join();
    if (key !== plateKey) { plateKey = key; paint(p); }
    cx.drawImage(plate, -D / 2, -D / 2, D, D);
  }
  function paint(p) {
    const main = cx; cx = px; cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, 1000, 1000); cx.save(); cx.translate(500, 500);
    const layer = (n, a = 1) => { if (a > 0 && ready(n)) { cx.globalAlpha = a; cx.drawImage(art[n], -500, -500, 1000, 1000); cx.globalAlpha = 1; } };
    const bake = ease(seg(p, ...STEP.bake)), sp = seg(p, ...STEP.sauce);
    layer('dough-raw'); layer('dough-baked', bake);
    if (sp >= 1) layer('sauce');
    else if (sp > 0 && ready('sauce')) { // a ladle spiralling out from the middle
      mx.globalCompositeOperation = 'source-over'; mx.clearRect(0, 0, 700, 700); mx.lineWidth = 118; mx.lineCap = mx.lineJoin = 'round'; mx.beginPath();
      for (let k = 0; k <= sp; k += .006) { const a = k * 6.283 * 3.6, r = 300 * Math.pow(k, .8); mx.lineTo(350 + Math.cos(a) * r, 350 + Math.sin(a) * r); }
      mx.stroke(); mx.globalCompositeOperation = 'source-in'; mx.drawImage(art.sauce, 0, 0, 700, 700);
      cx.drawImage(mask, -500, -500, 1000, 1000);
    }
    layer('cheese', bake);
    bits.forEach(b => landed(b, p, bake));
    const h = seg(p, ...STEP.honey);
    if (h > 0 && ready('honey')) { const y = 170 + 660 * h; cx.drawImage(art.honey, 0, 0, 1000, y, -500, -500, 1000, y); }
    cx.restore(); cx = main;
  }
  const fall = (b, p) => { const [a, z] = STEP[b.kind], s = (z - a) * .55, o = b.i / b.n * (z - a - s); return seg(p, a + o, a + o + s); };
  function sprite(b, s, a = 1) { cx.globalAlpha = a; cx.drawImage(art.toppings, b.cell * 200, 0, 200, 200, -s / 2, -s / 2, s, s); cx.globalAlpha = 1; }
  function landed(b, p, bake) {
    if (fall(b, p) < 1) return;
    const a = b.kind === 'moz' ? 1 - bake : 1; if (a <= 0) return;
    cx.save(); cx.translate(b.x, b.y); cx.globalAlpha = a * .8; cx.drawImage(soft, -68, -62, 150, 150); cx.rotate(b.rot); sprite(b, b.size, a); cx.restore();
  }
  let cur = -1, state = -1;
  function drawHero(p, t) {
    cx.setTransform(dpr, 0, 0, dpr, 0, 0); cx.clearRect(0, 0, W, H);
    const wide = W >= 900, m = ease(seg(p, 0, .13)), end = ease(seg(p, ...STEP.slice));
    const D0 = wide ? Math.min(W * .54, H * 1.1) : W * 1.12, D1 = wide ? Math.min(W * .53, H * .86) : Math.min(W * .94, H * .47, H - 350);
    const D = mix(D0, D1, m), X = mix(W / 2, wide ? W * .70 : W / 2, m), Y = mix(wide ? H * 1.08 : H * .88, wide ? H * .54 : Math.max(66 + D1 / 2, 66 + (H * .9 - 281) / 2), m), rot = -.35 + p * .75;
    cx.save(); cx.translate(X, Y);
    cx.globalAlpha = .75; cx.drawImage(soft, -D * .60, -D * .55, D * 1.27, D * 1.27); cx.globalAlpha = 1;
    cx.rotate(rot);
    if (end > 0) { // cut one slice and pull it out
      const a0 = -.62 - rot + .1, a1 = a0 + .785, am = (a0 + a1) / 2, wedge = inv => { cx.beginPath(); cx.moveTo(0, 0); inv ? cx.arc(0, 0, D * .52, a1, a0 + 6.2832) : cx.arc(0, 0, D * .52, a0, a1); cx.closePath(); cx.clip(); };
      cx.save(); wedge(true); pizza(p, D); cx.restore();
      cx.save(); cx.translate(Math.cos(am) * D * .085 * end, Math.sin(am) * D * .085 * end); cx.rotate(.05 * end); wedge(false); pizza(p, D); cx.restore();
    } else pizza(p, D);
    cx.restore();
    if (ready('toppings')) { // anything still in the air
      const cos = Math.cos(rot), sin = Math.sin(rot), k = D / 1000, rest = REST[wide ? 'wide' : 'tall'];
      for (const b of bits) {
        const f = fall(b, p); if (f >= 1) continue;
        let q = rest[b.kind][b.i]; if (q && !wide && H < 700 && q[1] < .56) q = null; // short phones: keep the copy clear
        const e = f * f * (3 - 2 * f), bob = Math.sin(t / 1700 + b.i * 2 + b.rot) * 9 * (1 - f);
        if (!q && f <= 0) continue;
        const tx = X + (b.x * cos - b.y * sin) * k, ty = Y + (b.x * sin + b.y * cos) * k;
        const sx = q ? q[0] * W : tx + (b.x > 0 ? 1 : -1) * W * .22, sy = q ? q[1] * H - p * H * .5 - (wide && q[0] < .6 ? m * H : 0) : -140; // clear the recipe text
        const base = b.size * k, s = mix(q ? Math.max(base, wide ? 118 : 78) * q[2] : base * 2.3, base, e);
        const x = mix(sx, tx, e), y = mix(sy, ty, e) + bob;
        if (f > .25) { cx.globalAlpha = (f - .25); cx.drawImage(soft, x - s * .5 + (1 - e) * 60, y - s * .5 + (1 - e) * 90, s * 1.1, s * 1.1); cx.globalAlpha = 1; }
        cx.save(); cx.translate(x, y); cx.rotate(b.rot + rot + (1 - e) * (2.4 + t / 9000)); sprite(b, s); cx.restore();
      }
    }
    // words
    const o = seg(p, .015, .10);
    h1.children[0].style.transform = `translateX(${-o * 115}vw)`; h1.children[1].style.transform = `translateX(${o * 115}vw)`;
    intro.style.opacity = 1 - seg(p, 0, .05); intro.style.visibility = p > .05 ? 'hidden' : '';
    const r = seg(p, .10, .15); recipe.style.opacity = r; recipe.style.visibility = r > 0 ? 'visible' : 'hidden';
    const n = ['sauce', 'moz', 'pep', 'ric', 'bas', 'honey'].filter(k => p >= STEP[k][0]).length + (p > .895 ? 1 : 0);
    if (n !== state) { state = n; items.forEach((li, i) => { li.className = i < n - 1 ? 'in' : i === n - 1 ? 'now' : ''; }); recipe.classList.toggle('done', n > 6); }
  }

  /* ---- Dough: the whole screen is the proving tub ---- */
  const dough = $('.dough'), layer = $('.layer'), fill = layer.cloneNode(true);
  fill.classList.add('fill'); fill.setAttribute('aria-hidden', 'true'); $('h2', fill).removeAttribute('id');
  const bc = document.createElement('canvas'); fill.prepend(bc); layer.after(fill);
  const bx = bc.getContext('2d'), clocks = $$('.clock b'), words = $$('.clock span'), stops = $$('.stops li'), HOURS = [0, 12, 24, 36, 48];
  let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const bub = Array.from({ length: 64 }, () => ({ x: rnd(), y: .03 + rnd() * .9, r: .25 + rnd() ** 2.6, w: rnd() * 6.3, at: rnd() * .55, sq: .72 + rnd() * .26 }));
  function sizeDough() { bc.width = bc.clientWidth * dpr; bc.height = bc.clientHeight * dpr; }
  let dcur = -1, hour = -1;
  function drawDough(p, t) {
    const w = bc.width / dpr, h = bc.height / dpr, k = seg(p, .02, .86), over = ease(seg(p, .88, 1));
    const lvl = h * (.08 + .78 * k + .34 * over), y0 = h - lvl, dome = Math.min(h * .09, w * .1) * (.35 + k);
    const wob = i => Math.sin(t / 1500 + i * 1.7) * 4 * (1 - over), pts = [];
    for (let i = 0; i <= 8; i++) { const u = i / 8; pts.push([u * w, y0 + dome * (Math.pow(2 * u - 1, 2)) - dome * .5 + wob(i) + Math.sin(u * 9 + 1) * dome * .16]); }
    let d = `M0 ${h}L0 ${pts[0][1].toFixed(1)}`;
    for (let i = 0; i < 8; i++) { const [a, b] = pts[i], [c, e] = pts[i + 1], m = (a + c) / 2; d += `C${m.toFixed(1)} ${b.toFixed(1)} ${m.toFixed(1)} ${e.toFixed(1)} ${c.toFixed(1)} ${e.toFixed(1)}`; }
    fill.style.clipPath = `path("${d}L${w} ${h}Z")`;
    bx.setTransform(dpr, 0, 0, dpr, 0, 0); bx.clearRect(0, 0, w, h);
    const big = Math.min(w, h) * .105, fade = 1 - over * .999;
    for (const b of bub) {
      const g = ease(seg(k, b.at, b.at + .5)); if (g <= 0) continue;
      const r = big * b.r * g, x = b.x * w, y = h - b.y * lvl + Math.sin(t / 1900 + b.w) * 2.5;
      bx.globalAlpha = fade; bx.beginPath(); bx.ellipse(x, y, r, r * b.sq, 0, 0, 6.2832); bx.fillStyle = '#f3d9a9'; bx.fill();
      bx.beginPath(); bx.ellipse(x + r * .07, y + r * .10, r * .88, r * b.sq * .86, 0, 0, 6.2832); bx.fillStyle = '#fae8c6'; bx.fill();
    }
    bx.globalAlpha = 1;
    const hr = Math.round(k * 48), st = 50 + 78 * k;
    if (hr !== hour) { hour = hr; const on = HOURS.reduce((a, x, i) => hr >= x - 3 ? i : a, 0); clocks.forEach(c => c.textContent = hr); stops.forEach((li, i) => li.classList.toggle('on', i % 5 === on)); }
    clocks.forEach(c => c.style.fontStretch = st.toFixed(1) + '%'); words.forEach(c => c.style.fontStretch = st.toFixed(1) + '%');
  }

  /* ---- One loop drives everything, and sleeps when nothing is on screen ---- */
  const prog = el => { const r = el.getBoundingClientRect(); return clamp(-r.top / (r.height - innerHeight)); };
  const near = el => { const r = el.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; };
  const versus = $('.versus'), belt = $('.belt div'), cat = $('.catering'), bye = $('.bye');
  let raf = 0, last = 0;
  function frame(t) {
    raf = 0;
    const dt = Math.min(64, t - last || 16), f = 1 - Math.exp(-dt / 90); last = t; let live = false;
    if (near(hero)) { const p = prog(hero); cur = cur < 0 ? p : mix(cur, p, f); drawHero(cur, t); live ||= Math.abs(cur - p) > 1e-4 || cur < .8 || Object.keys(art).length < 6 || !Object.keys(art).every(ready); }
    if (near(dough)) { const p = prog(dough); dcur = dcur < 0 ? p : mix(dcur, p, f); drawDough(dcur, t); live = true; }
    if (near(versus)) { const r = versus.getBoundingClientRect(); versus.style.setProperty('--in', `${-(1 - ease(clamp((innerHeight - r.top) / (innerHeight * .9)))) * Math.min(innerWidth * .3, 320)}px`); }
    if (near(cat)) { const r = cat.getBoundingClientRect(); belt.style.transform = `translateX(${-(1 - r.bottom / (innerHeight + r.height)) * belt.scrollWidth * .42}px)`; }
    if (near(bye)) bye.style.setProperty('--s', ease(clamp((innerHeight - bye.getBoundingClientRect().top) / (innerHeight * .45))).toFixed(3));
    if (live && !document.hidden) wake();
  }
  const wake = () => { raf = raf || requestAnimationFrame(frame); };
  const resize = () => { size(); sizeDough(); state = hour = -1; wake(); };
  addEventListener('scroll', wake, { passive: true }); addEventListener('resize', resize); document.addEventListener('visibilitychange', wake);
  resize();
}

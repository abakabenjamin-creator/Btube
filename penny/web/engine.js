// Suit (MAIN MONK) — graphics engine (Canvas 2D, deterministic: drawAt(t) paints frame t).
// Palette MAIN MONK: red #D3161C (shrinking money, warnings, Simon), gold #FFD21F (the one key word/number), green #0B7A3B (money growing, Solomon), black, white.
const C = { red: '#D3161C', white: '#FFFFFF', yellow: '#FFD21F', green: '#0B7A3B', black: '#0A0A0A',
  dim: 'rgba(255,255,255,0.55)', faint: 'rgba(255,255,255,0.14)', glass: 'rgba(10,10,10,0.72)' };
const W = 1920, H = 1080;
// Typeface: Google Sans (closest open match to the monk1 template's rounded geometric sans), tight tracking.
const F = { disp: '"Google Sans", sans-serif', body: '"Google Sans", sans-serif' };
let SHADOW = false;   // soft drop shadow for text that sits on footage (template look)

const cv = document.getElementById('c'); cv.width = W; cv.height = H;
const G0 = cv.getContext('2d');
const oc = document.createElement('canvas'); oc.width = W; oc.height = H; const OG = oc.getContext('2d');
let g = G0;

// ---------- easing / helpers
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = x => { x = clamp(x); return 1 - Math.pow(1 - x, 3); };
const easeIO = x => { x = clamp(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const prog = (t, a, d) => clamp((t - a) / d);
function rr(x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function font(size, weight = 700, fam) {   // Inter for everything; Poppins Bold for big titles and numbers (fam 'pop')
  if (fam === 'pop') { g.font = `${weight >= 800 ? 800 : 700} ${size}px "Poppins", sans-serif`; g.letterSpacing = `${(-0.01 * size).toFixed(2)}px`; return; }
  const w = weight === 900 ? 900 : weight >= 750 ? 800 : weight >= 650 ? 700 : 600;
  g.font = `${w} ${size}px "Inter", sans-serif`; g.letterSpacing = `${(-0.015 * size).toFixed(2)}px`; }
// Word entrance (template DNA): the next word rises slowly from below, small and dim, and settles into line beside the previous one.
const RISE = { dur: 0.6, dy: 0.6, s0: 0.72, a0: 0.2 };
function wordIn(p) { const q = ease(p); return { dy: (1 - q) * RISE.dy, sc: RISE.s0 + (1 - RISE.s0) * q, a: RISE.a0 + (1 - RISE.a0) * q * q }; }
function shadowOn(k = 1) { if (!SHADOW) return; g.shadowColor = `rgba(0,0,0,${0.5 * k})`; g.shadowBlur = 18 * SC; g.shadowOffsetY = 3 * SC; }
function shadowOff() { g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0; }
// Frosted-glass capsule (template style): translucent white gradient, bright rim, soft top sheen. tint = optional accent glass
function glass(x, y, w, h, r, tint) {
  const gr = g.createLinearGradient(x, y, x + w, y + h);
  if (tint) { gr.addColorStop(0, hexA(tint, 0.55)); gr.addColorStop(1, hexA(tint, 0.85)); }
  else { gr.addColorStop(0, 'rgba(40,40,44,0.62)'); gr.addColorStop(0.5, 'rgba(120,120,126,0.48)'); gr.addColorStop(1, 'rgba(225,225,230,0.50)'); }
  rr(x, y, w, h, r); g.fillStyle = gr; g.fill();
  const sh = g.createLinearGradient(0, y, 0, y + h); sh.addColorStop(0, 'rgba(255,255,255,0.28)'); sh.addColorStop(0.5, 'rgba(255,255,255,0)');
  g.fillStyle = sh; g.fill();
  g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.75)'; g.stroke();
}
function money(v, d = 0) { return '$' + Number(v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); }
function fmtNum(v, e) {
  if (e.fmt === 'money') return money(v, e.dec || 0);
  if (e.fmt === 'M') return '$' + (v / 1e6).toFixed(e.dec ?? 2) + 'M';
  if (e.fmt === 'k') return '$' + Math.round(v / 1000).toLocaleString('en-US') + 'k';
  return (e.prefix || '') + Number(v).toLocaleString('en-US', { minimumFractionDigits: e.dec || 0, maximumFractionDigits: e.dec || 0 }) + (e.suffix || '');
}

// ---------- rich text: "plain *yellow* [green] {red} ~white~" markers color single words/phrases
function parseRich(s) {
  const out = []; const re = /(\*[^*]+\*|\[[^\]]+\]|\{[^}]+\}|~[^~]+~)/g; let i = 0, m;
  while ((m = re.exec(s))) {
    if (m.index > i) out.push({ s: s.slice(i, m.index), c: null });
    const k = m[0][0], body = m[0].slice(1, -1);
    out.push({ s: body, c: k === '*' ? C.yellow : k === '[' ? C.green : k === '{' ? C.red : C.white });
    i = m.index + m[0].length;
  }
  if (i < s.length) out.push({ s: s.slice(i), c: null });
  // split into words keeping color
  const words = []; let lastSpace = true;
  for (const p of out) { const toks = p.s.split(/(\s+)/);
    toks.forEach(w => { if (!w) return; if (!w.trim()) { lastSpace = true; return; }
      if (w === '|') { words.push({ w: '', br: true, c: null }); lastSpace = true; return; }
      words.push({ w, c: p.c, glue: !lastSpace && words.length > 0 }); lastSpace = false; }); }
  return words;
}

// Draw a line of rich text, optionally word-by-word reveal. Returns width.
function richLine(e, t) {
  if (e.shadow) { const S0 = SHADOW; SHADOW = true; const r = richLine({ ...e, shadow: false }, t); SHADOW = S0; return r; }
  let size = (e.size || 64) * (e.impact ? 1.15 : 1); font(size, e.impact ? 900 : (e.weight || 700), e.fam);
  const words = parseRich(e.str); let sp = g.measureText(' ').width;
  let widths = words.map(w => g.measureText(w.w).width);
  const gaps = words.filter((w, i) => i && !w.glue).length;
  let total = widths.reduce((a, b) => a + b, 0) + sp * gaps;
  if (e.maxw && total > e.maxw) { size *= e.maxw / total; font(size, e.impact ? 900 : (e.weight || 700));
    sp = g.measureText(' ').width; widths = words.map(w => g.measureText(w.w).width); total = widths.reduce((a, b) => a + b, 0) + sp * gaps; }
  let x = e.align === 'left' ? e.x : e.align === 'right' ? e.x - total : e.x - total / 2;
  const n = words.length, span = e.span ?? (e.words ? Math.min(1.2, 0.18 * n) : 0);
  g.textBaseline = 'alphabetic';
  words.forEach((w, i) => {
    const a0 = e.at + (n > 1 ? span * i / (n - 1) : 0);
    const p = prog(t, a0, RISE.dur);
    if (t >= a0) { const wi = wordIn(p);
      g.globalAlpha = wi.a * (e.alpha ?? 1) * fadeOut(e, t);
      g.fillStyle = w.c || e.color || C.white;
      const sc = wi.sc; g.save(); g.translate(x, e.y + wi.dy * size); g.scale(sc, sc);
      shadowOn(); g.fillText(w.w, 0, 0); shadowOff(); g.restore();
    }
    x += widths[i] + ((words[i + 1] && !words[i + 1].glue) ? sp : 0);
  });
  g.globalAlpha = 1;
  if (e.strike != null) {   // red strike-through drawn left→right
    const p = ease(prog(t, e.strike, 0.35));
    const x0 = e.align === 'left' ? e.x : e.align === 'right' ? e.x - total : e.x - total / 2;
    g.fillStyle = C.red; g.fillRect(x0 - 8, e.y - size * 0.33, (total + 16) * p, Math.max(6, size * 0.09));
  }
  return total;
}
function fadeOut(e, t) { return e.until != null ? 1 - ease(prog(t, e.until, 0.3)) : 1; }

// ---------- elements
const EL = {
  text: richLine,
  shade(e, t) { if (t < e.at) return;   // legibility shade for full-screen people photos: bottom and left edges
    let gr = g.createLinearGradient(0, H, 0, H * 0.45); gr.addColorStop(0, 'rgba(10,10,10,0.85)'); gr.addColorStop(1, 'rgba(10,10,10,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    gr = g.createLinearGradient(0, 0, W * 0.5, 0); gr.addColorStop(0, 'rgba(10,10,10,0.5)'); gr.addColorStop(1, 'rgba(10,10,10,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); },
  num(e, t) {   // count-up number
    const p = easeIO(prog(t, e.at, e.dur ?? 1.2)); if (t < e.at) return;
    const v = (e.from ?? 0) + ((e.to) - (e.from ?? 0)) * p;
    font(e.size || 120, e.impact === false ? 700 : 900, e.fam); g.fillStyle = e.color || C.white;
    g.textAlign = e.align || 'center'; g.globalAlpha = ease(prog(t, e.at, 0.25)) * fadeOut(e, t);
    g.fillText(fmtNum(v, e), e.x, e.y); g.textAlign = 'left'; g.globalAlpha = 1;
  },
  pill(e, t) {   // rounded label box
    const p = ease(prog(t, e.at, 0.35)); if (p <= 0) return;
    font(e.size || 40, e.weight || 600, e.font || F.body);
    const tw = g.measureText(e.str).width, pw = e.w || tw + 64, ph = (e.size || 40) * 1.9;
    const x = e.align === 'left' ? e.x : e.x - pw / 2, y = e.y - ph / 2 + (1 - p) * 20;
    g.globalAlpha = p * fadeOut(e, t);
    glass(x, y, pw, ph, ph / 2, e.tint === undefined ? C.red : e.tint);
    g.fillStyle = e.color || C.white; g.textBaseline = 'middle'; SHADOW = true; shadowOn(0.8);
    g.fillText(e.str, x + (pw - tw) / 2, y + ph / 2 + 2); shadowOff(); g.textBaseline = 'alphabetic'; g.globalAlpha = 1;
  },
  rect(e, t) { const p = ease(prog(t, e.at, e.dur ?? 0.4)); if (p <= 0) return; g.globalAlpha = (e.alpha ?? 1) * fadeOut(e, t);
    g.fillStyle = e.color; const w = e.grow === 'x' ? e.w * p : e.w, h = e.grow === 'y' ? e.h * p : e.h;
    rr(e.x, e.grow === 'y' ? e.y + e.h - h : e.y, Math.max(w, 0.1), Math.max(h, 0.1), e.r ?? 10); g.fill(); g.globalAlpha = 1; },
  line(e, t) { const p = ease(prog(t, e.at, e.dur ?? 0.5)); if (p <= 0) return; g.strokeStyle = e.color || C.faint; g.lineWidth = e.lw || 3;
    g.globalAlpha = fadeOut(e, t); g.beginPath(); g.moveTo(e.x1, e.y1); g.lineTo(e.x1 + (e.x2 - e.x1) * p, e.y1 + (e.y2 - e.y1) * p); g.stroke(); g.globalAlpha = 1; },
  dot(e, t) { const p = ease(prog(t, e.at, 0.3)); if (p <= 0) return; g.globalAlpha = fadeOut(e, t); g.fillStyle = e.color || C.red;
    g.beginPath(); g.arc(e.x, e.y, (e.r || 12) * p, 0, 7); g.fill(); g.globalAlpha = 1; },
  lower(e, t) { const p = ease(prog(t, e.at, 0.4)); if (p <= 0) return; g.globalAlpha = p * fadeOut(e, t);
    glass(e.x, e.y - (1 - p) * 14, e.w, e.h, 30, null); g.globalAlpha = 1; },
  photo(e, t) { if (e.scroll) return receipt(e, t);
    if (e.fit === 'full') {   // person full screen: whole photo at full height + the same photo blurred behind it, filling every pixel
      const im = IMG[e.src]; if (!im || t < e.at) return; const z = 1.03 + 0.05 * prog(t, e.at, e.dur ?? 8);
      const bs = Math.max(W / im.width, H / im.height) * 1.15; g.save(); g.filter = 'blur(40px) brightness(0.45)';
      g.drawImage(im, (W - im.width * bs) / 2, (H - im.height * bs) * 0.4, im.width * bs, im.height * bs); g.filter = 'none';
      const sc = H / im.height * z, dw = im.width * sc, dh = im.height * sc, cx = e.cx ?? W / 2;
      g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 60; g.drawImage(im, cx - dw / 2, (H - dh) * 0.3, dw, dh); shadowOff(); g.restore();
      if (e.credit) { font(20, 600); g.fillStyle = 'rgba(255,255,255,0.7)'; g.textAlign = 'right'; g.fillText(e.credit, Math.min(cx + dw / 2, W) - 16, H - 18); g.textAlign = 'left'; }
      return; }
    const im = IMG[e.src]; if (!im || t < e.at) return; const p = ease(prog(t, e.at, 0.6));
    const z = 1.04 + 0.06 * prog(t, e.at, e.dur ?? 8), iw = im.width, ih = im.height;
    const sc = Math.max(e.w / iw, e.h / ih) * z, dw = iw * sc, dh = ih * sc;
    const fx = e.fx ?? 0.5, fy = e.fy ?? 0.35;
    g.save(); g.globalAlpha = p * fadeOut(e, t); rr(e.x, e.y, e.w, e.h, e.r ?? 0); g.clip();
    if (e.gray) g.filter = 'grayscale(1) contrast(1.08)';
    g.drawImage(im, e.x + (e.w - dw) * fx, e.y + (e.h - dh) * fy, dw, dh); g.filter = 'none';
    if (e.fade === 'left') { const gr = g.createLinearGradient(e.x, 0, e.x + 260, 0);
      if (CLEAR) { g.globalCompositeOperation = 'destination-out'; gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); }   // soft edge into the clip
      else { gr.addColorStop(0, C.black); gr.addColorStop(1, 'rgba(10,10,10,0)'); }
      g.fillStyle = gr; g.fillRect(e.x, e.y, 260, e.h); g.globalCompositeOperation = 'source-over'; }
    const gb = g.createLinearGradient(0, e.y + e.h - 220, 0, e.y + e.h); gb.addColorStop(0, 'rgba(10,10,10,0)'); gb.addColorStop(1, 'rgba(10,10,10,0.7)'); g.fillStyle = gb; g.fillRect(e.x, e.y + e.h - 220, e.w, 220);
    g.restore();
    if (e.credit) { g.globalAlpha = p * fadeOut(e, t); font(20, 600); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillText(e.credit, e.x + 280, e.y + e.h - 18); g.globalAlpha = 1; }
  },
  para: drawPara, marks: drawMarks, rule: drawRule, calc: drawCalc, minicard: drawMini, bubble: drawBubble,
  chapter: drawChapter, tiles: drawTiles, acro: drawAcro, stmt: drawStmt,
  chart: drawChart, bars: drawBars, wave: drawWave, tree: drawTree, map: drawMap,
};

// Wrapped rich paragraph, centred block (principle / framework titles); set with the card, no typing

// ---------- MONK 2 elements (monk2/MONK2_DNA.md, mapped to brand colours)
const TILE = c => c === 'gold' ? [C.yellow, '#111111'] : c === 'green' ? [C.green, C.white] : [C.red, C.white];
function wordsRow(ws, t, x, y, size, opts = {}) {   // words rise in one by one at their time; key words in a gold box (black text)
  font(size, 800, opts.fam); const sp = size * 0.28; let tot = 0; const wd = ws.map(w => g.measureText(w.s).width); tot = wd.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
  let cx = opts.align === 'left' ? x : x - tot / 2;
  ws.forEach((w, i) => {
    if (t >= w.t - 0.05) { const q = wordIn(prog(t, w.t - 0.05, RISE.dur)); g.save(); g.globalAlpha *= q.a;
      g.translate(cx + wd[i] / 2, y + q.dy * size); g.scale(q.sc, q.sc);
      if (w.key) { rr(-wd[i] / 2 - size * 0.18, -size * 0.86, wd[i] + size * 0.36, size * 1.12, size * 0.16); g.fillStyle = w.kc || C.yellow; g.fill(); }
      g.fillStyle = w.key ? (w.kt || '#111111') : (w.color || opts.color || C.white); g.textAlign = 'center'; g.fillText(w.s, 0, 0); g.restore(); }
    cx += wd[i] + sp; });
  g.textAlign = 'left';
}
function drawChapter(e, t) {   // white card, number tile (gold/green/red), title built word by word, last words in a coloured pill
  const p = ease(prog(t, e.at, 0.45)), [tc, tt] = TILE(e.color); const w = 1320, h = 430, x = (W - w) / 2, y = 330;
  g.save(); g.globalAlpha = p; g.translate(W / 2, y + h / 2); g.rotate(-0.012); g.scale(0.92 + 0.08 * p, 0.92 + 0.08 * p); g.translate(-W / 2, -(y + h / 2));
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 50; g.shadowOffsetY = 18; rr(x, y, w, h, 34); g.fillStyle = '#FFFFFF'; g.fill(); shadowOff();
  const tp = ease(prog(t, e.at + 0.15, 0.4)); g.save(); g.translate(x + 70 + 125, y + h / 2); g.scale(tp, tp); g.rotate((1 - tp) * -0.4);
  rr(-125, -125, 250, 250, 40); g.fillStyle = tc; g.fill(); font(190, 800, 'pop'); g.fillStyle = tt; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(e.n), 0, 10); g.restore();
  g.textBaseline = 'alphabetic'; font(34, 800); g.fillStyle = 'rgba(10,10,10,0.45)'; g.textAlign = 'left'; g.fillText('TRUTH ' + e.n + ' OF 6', x + 370, y + 110);
  const L1 = e.words.filter(w => !w.pill), L2 = e.words.filter(w => w.pill);
  wordsRow(L1, t, x + 370, y + 230, 96, { align: 'left', color: '#111111', fam: 'pop' });
  if (L2.length) { const t2 = L2[0].t, q = ease(prog(t, t2 - 0.05, 0.35)); font(96, 800, 'pop');
    const txt = L2.map(w => w.s).join(' '), tw = g.measureText(txt).width; g.globalAlpha = p * q;
    rr(x + 350, y + 262, (tw + 60) * q, 130, 65); g.fillStyle = tc; g.fill(); g.fillStyle = tt; g.textAlign = 'left'; if (q > 0.6) g.fillText(txt, x + 380, y + 360); }
  g.restore();
}
function drawTiles(e, t) {   // hook map: 6 chapter tiles build in a 3x2 grid, colour cycle gold > green > red
  const cols = 3, tw = 470, th = 250, gx = 40, gy = 44, x0 = (W - (cols * tw + (cols - 1) * gx)) / 2, y0 = 260;
  if (e.title) { font(46, 800); g.fillStyle = C.dim; g.textAlign = 'center'; g.globalAlpha = ease(prog(t, e.at, 0.3)); g.fillText(e.title, W / 2, 190); g.globalAlpha = 1; }
  e.items.forEach((it, i) => { const a = it.at ?? e.at + 0.12 * i; if (t < a) return; const p = ease(prog(t, a, 0.4)), [tc, tt] = TILE(['gold', 'green', 'red'][i % 3]);
    const x = x0 + (i % cols) * (tw + gx), y = y0 + Math.floor(i / cols) * (th + gy);
    g.save(); g.globalAlpha = p; g.translate(x + tw / 2, y + th / 2 + (1 - p) * 60); g.rotate((i % 2 ? 1 : -1) * 0.01);
    rr(-tw / 2, -th / 2, tw, th, 26); g.fillStyle = '#FFFFFF'; g.fill();
    rr(-tw / 2 + 26, -th / 2 + 26, 96, 96, 20); g.fillStyle = tc; g.fill(); font(70, 800, 'pop'); g.fillStyle = tt; g.textAlign = 'center'; g.fillText(String(i + 1), -tw / 2 + 74, -th / 2 + 99);
    font(44, 800, 'pop'); g.fillStyle = '#111111'; g.textAlign = 'left'; it.label.split('\n').forEach((l, k) => g.fillText(l, -tw / 2 + 30, 40 + 52 * k)); g.restore(); });
}
function drawAcro(e, t) {   // framework card: big acronym letters stacked, each lights gold (black letter) on its word, phrase rises beside it
  const n = e.letters.length, gap = e.gap || Math.min(210, 640 / n), y0 = e.y || (H / 2 - gap * (n - 1) / 2 + 20), x = e.x || 440;
  if (e.title) { font(44, 800); g.fillStyle = C.dim; g.textAlign = 'center'; g.globalAlpha = ease(prog(t, e.at, 0.3)); g.fillText(e.title, W / 2, y0 - gap * 0.9); g.globalAlpha = 1; }
  const cur = e.letters.reduce((k, L, i) => t >= L.at ? i : k, -1);
  e.letters.forEach((L, i) => { const y = y0 + i * gap, on = i === cur, past = t >= L.at; const p = ease(prog(t, e.at + 0.06 * i, 0.35));
    g.save(); g.globalAlpha = p; rr(x - 80, y - 80, 160, 160, 30); g.fillStyle = on ? C.yellow : past ? 'rgba(255,255,255,0.16)' : 'rgba(255,255,255,0.07)'; g.fill();
    g.lineWidth = 3; g.strokeStyle = on ? C.yellow : 'rgba(255,255,255,0.28)'; g.stroke();
    font(120, 800, 'pop'); g.fillStyle = on ? '#111111' : past ? C.white : 'rgba(255,255,255,0.35)'; g.textAlign = 'center'; g.fillText(L.L, x, y + 43); g.restore();
    if (past) { const q = wordIn(prog(t, L.at, RISE.dur)); g.save(); g.globalAlpha = q.a * (on ? 1 : 0.62); g.translate(x + 140, y + 22 + q.dy * 30);
      font(e.size || 66, 800); g.fillStyle = C.white; g.textAlign = 'left'; g.fillText(L.s, 0, 0); g.restore(); } });
}
function drawStmt(e, t) {   // statement / quote: lines of words rising in on their word, key words boxed gold (black text)
  const size = e.size || 92, lh = size * 1.45, y0 = e.y || H / 2 - (e.lines.length - 1) * lh / 2 + size * 0.35;
  if (e.title) { font(44, 800); g.fillStyle = C.dim; g.textAlign = 'center'; g.globalAlpha = ease(prog(t, e.at, 0.3)); g.fillText(e.title, W / 2, y0 - lh); g.globalAlpha = 1; }
  e.lines.forEach((ws, i) => wordsRow(ws, t, W / 2, y0 + i * lh, size, { fam: e.fam }));
}
function drawBadge(b, t) {   // chapter badge, top-left, on presenter and b-roll for the whole chapter
  const p = ease(prog(t, b.t0, 0.4)) * (1 - ease(prog(t, b.t1 - 0.3, 0.3))); if (p <= 0) return; const [tc, tt] = TILE(b.color);
  g.save(); g.globalAlpha = p; g.translate((1 - p) * -40, 0); font(30, 800); const lw = g.measureText(b.label).width;
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 16; rr(48, 44, 92 + lw + 40, 72, 18); g.fillStyle = 'rgba(255,255,255,0.94)'; g.fill(); shadowOff();
  rr(56, 52, 56, 56, 12); g.fillStyle = tc; g.fill(); font(40, 800, 'pop'); g.fillStyle = tt; g.textAlign = 'center'; g.fillText(String(b.n), 84, 95);
  font(30, 800); g.fillStyle = '#111111'; g.textAlign = 'left'; g.fillText(b.label, 128, 91); g.restore();
}
function drawPara(e, t) {
  if (t < e.at) return; font(e.size, e.weight || 700, e.fam); const words = parseRich(e.str); const sp = g.measureText(' ').width;
  const lines = [[]]; let lw = 0;
  for (const w of words) { if (w.br) { lines.push([]); lw = 0; continue; } const ww = g.measureText(w.w).width;
    if (!w.glue && lw + ww > e.maxw && lines[lines.length - 1].length) { lines.push([]); lw = 0; }
    lines[lines.length - 1].push({ ...w, ww }); lw += ww + (w.glue ? 0 : sp); }
  const lh = e.size * 1.18, y0 = e.y - (lines.length - 1) * lh / 2 + e.size * 0.35;
  g.globalAlpha = (e.alpha ?? 1) * fadeOut(e, t);
  lines.forEach((ln, k) => { const tot = ln.reduce((a, w, j) => a + w.ww + (j && !w.glue ? sp : 0), 0); let x = e.left ? e.x : e.x - tot / 2;
    ln.forEach((w, j) => { if (j && !w.glue) x += sp; g.fillStyle = w.c || e.color || C.white; shadowOn(); g.fillText(w.w, x, y0 + k * lh); shadowOff(); x += w.ww; }); });
  g.globalAlpha = 1;
}
function drawRule(e, t) { if (t < e.at) return; g.fillStyle = C.yellow; rr(e.x - e.w / 2, e.y, e.w, 8, 4); g.fill(); }
// Five framework markers: done = white, current = red with a white ring, to come = outline
function drawMarks(e, t) {
  const R = e.small ? 15 : 22, gap = e.small ? 48 : 70, x0 = e.x - gap * (e.n - 1) / 2;
  for (let k = 0; k < e.n; k++) {
    const p = ease(prog(t, e.at + (e.stagger || 0) * k, 0.3)); if (p <= 0) continue;
    const x = x0 + gap * k, n = k + 1; g.globalAlpha = p * fadeOut(e, t); shadowOn(0.6);
    g.beginPath(); g.arc(x, e.y, R * (0.6 + 0.4 * p), 0, 7);
    if (e.active && n < e.active) { g.fillStyle = C.white; g.fill(); }
    else if (n === e.active) { g.fillStyle = C.red; g.fill(); g.lineWidth = 4; g.strokeStyle = C.white; g.stroke(); }
    else { g.fillStyle = e.active ? 'rgba(10,10,10,0.6)' : 'rgba(10,10,10,0.55)'; g.fill(); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.stroke(); }
    shadowOff(); font(e.small ? 17 : 24, 800); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = (e.active && n < e.active) ? C.black : C.white; g.fillText(String(n), x, e.y + 1); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  }
  g.globalAlpha = 1;
}
// Phone calculator: the math worked out key by key (state replayed in Python: [t, key, display, expression])
const KEYS = [['C', '±', '%', '÷'], ['7', '8', '9', '×'], ['4', '5', '6', '−'], ['1', '2', '3', '+'], ['0', '.', '=']];
function drawCalc(e, t) {
  const p = ease(prog(t, e.at, 0.4)); if (p <= 0) return; const s = e.sc || 1;
  const W0 = 400 * s, H0 = 800 * s, x = e.x - W0 / 2, y = e.y - H0 / 2 + (1 - p) * 40;
  g.globalAlpha = p * fadeOut(e, t);
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 40; g.shadowOffsetY = 14;
  rr(x, y, W0, H0, 56 * s); g.fillStyle = '#050505'; g.fill(); shadowOff();
  g.lineWidth = 5 * s; g.strokeStyle = '#3a3a3e'; g.stroke();
  let st = null; for (const q of e.seq) if (t >= q[0]) st = q;
  const disp = st ? st[2] : '0', expr = st ? st[3] : '', done = st && st[1] === '=';
  g.textAlign = 'right'; font(30 * s, 600); g.fillStyle = 'rgba(255,255,255,0.55)'; g.fillText(expr, x + W0 - 34 * s, y + 150 * s);
  let fs = 92 * s; font(fs, 700, 'pop'); while (g.measureText(disp).width > W0 - 60 * s) { fs *= 0.92; font(fs, 700, 'pop'); }
  g.fillStyle = done && e.rescolor ? e.rescolor : C.white; g.fillText(disp, x + W0 - 34 * s, y + 250 * s); g.textAlign = 'left';
  const kw = 74 * s, gp = 18 * s, kx0 = x + (W0 - 4 * kw - 3 * gp) / 2, ky0 = y + 300 * s;
  KEYS.forEach((row, r) => { let cx = kx0; row.forEach((k, c) => {
    const wide = k === '0', w = wide ? kw * 2 + gp : kw, cy = ky0 + r * (kw + gp);
    const hit = e.seq.some(q => q[1] === k && t >= q[0] && t < q[0] + 0.2);
    const op = '÷×−+='.includes(k), fn = 'C±%'.includes(k);
    rr(cx, cy, w, kw, kw / 2); g.fillStyle = hit ? (op ? '#FFFFFF' : '#8a8a8f') : (k === '=' ? C.green : op ? '#2e2e32' : fn ? '#a5a5aa' : '#26262a'); g.fill();
    font(34 * s, 600); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = hit && op ? C.black : fn && !hit ? C.black : C.white;
    g.fillText(k, cx + w / 2, cy + kw / 2 + 2); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    cx += w + gp; }); });
  g.globalAlpha = 1;
}
// Recap stack: a small principle card (same design: black, white text, one yellow word) per framework
function drawMini(e, t) {
  const p = ease(prog(t, e.at, 0.35)); if (p <= 0) return; const x = e.x - e.w / 2, y = e.y - e.h / 2 + (1 - p) * 30;
  g.globalAlpha = p; g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 30; g.shadowOffsetY = 8;
  rr(x, y, e.w, e.h, 24); g.fillStyle = 'rgba(10,10,10,0.92)'; g.fill(); shadowOff(); g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.16)'; g.stroke();
  g.fillStyle = C.yellow; rr(x + 34, y + e.h / 2 - 22, 8, 44, 4); g.fill();
  font(30, 700); g.fillStyle = 'rgba(255,255,255,0.55)'; g.fillText(String(e.n), x + 66, y + e.h / 2 + 11);
  drawPara({ str: e.str, at: e.at, x: x + 110, y: e.y + (1 - p) * 30, size: 48, maxw: 2000, fam: 'pop', weight: 700, left: true, alpha: p }, t);
  g.globalAlpha = 1;
}
// Comment bubble (close): still, white, above his shoulder
function drawBubble(e, t) {
  const p = ease(prog(t, e.at, 0.35)); if (p <= 0) return; g.globalAlpha = p * fadeOut(e, t);
  font(34, 700); const words = e.str.split(' '); const lines = [[]]; let lw = 0; const sp = g.measureText(' ').width, mw = e.w - 150;
  for (const w of words) { const ww = g.measureText(w).width; if (lw + ww > mw && lines[lines.length - 1].length) { lines.push([]); lw = 0; } lines[lines.length - 1].push(w); lw += ww + sp; }
  const h = 70 + lines.length * 44, x = e.x, y = e.y + (1 - p) * 16;
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 28; g.shadowOffsetY = 8;
  rr(x, y, e.w, h, 26); g.fillStyle = '#FFFFFF'; g.fill();
  g.beginPath(); g.moveTo(x + 70, y + h - 2); g.lineTo(x + 40, y + h + 34); g.lineTo(x + 120, y + h - 2); g.closePath(); g.fill(); shadowOff();
  g.beginPath(); g.arc(x + 62, y + 58, 28, 0, 7); g.fillStyle = C.red; g.fill();
  font(24, 800); g.fillStyle = C.white; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('AS', x + 62, y + 59); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  font(34, 700); g.fillStyle = '#111111'; lines.forEach((ln, k) => g.fillText(ln.join(' '), x + 110, y + 70 + k * 44));
  g.globalAlpha = 1;
}
// Receipt: the real page scrolls to the highlighted line, then eases onto the close crop
function receipt(e, t) {
  const im = IMG[e.src], iz = IMG[e.zsrc]; if (t < e.at) return; const d = e.dur || 3;
  const u = prog(t, e.at, d), q = ease(prog(t, e.at + d * 0.45, 0.6));
  if (im) { const sc = e.w / im.width, dh = im.height * sc, travel = Math.max(0, Math.min(dh - e.h, dh * 0.55 - e.h / 2));
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, e.w, e.h); g.drawImage(im, 0, -travel * easeIO(clamp(u / 0.45)), e.w, dh); }
  if (iz && q > 0) { g.globalAlpha = q; const z = 1 + 0.04 * u, sc = Math.max(e.w / iz.width, e.h / iz.height) * z;
    g.drawImage(iz, (e.w - iz.width * sc) / 2, (e.h - iz.height * sc) / 2, iz.width * sc, iz.height * sc); g.globalAlpha = 1; }
  const gb = g.createLinearGradient(0, e.h - 160, 0, e.h); gb.addColorStop(0, 'rgba(10,10,10,0)'); gb.addColorStop(1, 'rgba(10,10,10,0.75)'); g.fillStyle = gb; g.fillRect(0, e.h - 160, e.w, 160);
}
// Side view words (Monk 1 motion): each word appears full size a little below the line, faint, then rises slowly and
// settles onto the line as it brightens to full white (ease-out, ~0.45 s). Bigger type on the avatar scenes only.
const SP = { size: 86, maxw: 1840, lh: 104, rise: 0.6, dur: 0.45 };
function drawThought(th, t) {
  if (t < th.t0 || t >= th.t1) return;
  const out = 1 - ease(prog(t, th.t1 - 0.14, 0.14)); font(SP.size, 800); const sp = g.measureText(' ').width;
  const maxw = th.maxw || (SP.maxw - th.x0); let x = th.x0, line = 0; const pos = [];
  for (const w of th.words) { const ww = g.measureText(w.w).width; if (x > th.x0 && x + ww > th.x0 + maxw) { line++; x = th.x0; } pos.push({ x, line, ww }); x += ww + sp; }
  const nl = line + 1, ybase = th.y0 + SP.size * 0.36 - (nl - 1) * SP.lh / 2;
  th.words.forEach((w, i) => {
    if (t < w.t) return; const u = clamp((t - w.t) / SP.dur), q = 1 - Math.pow(1 - u, 3);
    const ly = ybase + pos[i].line * SP.lh + (1 - q) * SP.size * SP.rise;
    g.globalAlpha = (0.35 + 0.65 * q) * out; g.fillStyle = w.key ? C.yellow : C.white;
    shadowOn(); g.fillText(w.w, pos[i].x, ly); shadowOff();
  });
  g.globalAlpha = 1;
}
// Growth chart: series = [{ys:[...per year], color, label, labelAt}] ; draws as the year sweeps
function drawChart(e, t) {
  if (t < e.at) return;
  const p = easeIO(prog(t, e.at, e.dur ?? 3)); const N = e.years;
  const max = e.max; const X = yr => e.x + e.w * yr / N, Y = v => e.y + e.h - e.h * v / max;
  g.globalAlpha = ease(prog(t, e.at, 0.4)) * fadeOut(e, t);
  // grid + axis labels
  font(26, 500, F.body); g.fillStyle = C.dim; g.strokeStyle = C.faint; g.lineWidth = 2;
  for (const gv of e.grid || []) { g.beginPath(); g.moveTo(e.x, Y(gv)); g.lineTo(e.x + e.w, Y(gv)); g.stroke();
    g.textAlign = 'right'; g.fillText(fmtNum(gv, { fmt: e.yfmt || 'k' }), e.x - 18, Y(gv) + 9); }
  g.textAlign = 'center';
  for (const tk of e.xticks || []) { const [yr, lab] = Array.isArray(tk) ? tk : [tk, `Yr ${tk}`]; g.fillText(lab, X(yr), e.y + e.h + 46); }
  g.textAlign = 'left';
  g.beginPath(); g.moveTo(e.x, e.y + e.h); g.lineTo(e.x + e.w, e.y + e.h); g.strokeStyle = 'rgba(255,255,255,0.35)'; g.stroke();
  const yrNow = N * p;
  for (const s of e.series) {
    const pts = []; for (let k = 0; k <= 200; k++) { const yr = N * k / 200; if (yr > yrNow + 1e-6) break; pts.push([yr, interp(s.ys, yr)]); }
    if (pts.length < 2) continue;
    // area
    g.beginPath(); g.moveTo(X(pts[0][0]), Y(0)); for (const [a, b] of pts) g.lineTo(X(a), Y(b)); g.lineTo(X(pts[pts.length - 1][0]), Y(0)); g.closePath();
    g.fillStyle = s.fill || hexA(s.color, 0.16); g.fill();
    g.beginPath(); pts.forEach(([a, b], i) => i ? g.lineTo(X(a), Y(b)) : g.moveTo(X(a), Y(b)));
    g.strokeStyle = s.color; g.lineWidth = 7; g.lineJoin = 'round'; g.stroke();
    const [la, lb] = pts[pts.length - 1];
    g.fillStyle = s.color; g.beginPath(); g.arc(X(la), Y(lb), 13, 0, 7); g.fill();
    if (s.label !== false) { font(s.lsize || 54, 700); g.fillStyle = s.lcolor || s.color; g.textAlign = s.lalign || 'left';
      g.fillText(fmtNum(lb, { fmt: s.fmt || 'money' }), X(la) + (s.lalign === 'right' ? -28 : 28), Y(lb) + (s.ldy ?? 18)); g.textAlign = 'left'; }
  }
  g.globalAlpha = 1;
}
function interp(ys, yr) { const i = Math.floor(yr), f = yr - i; if (i >= ys.length - 1) return ys[ys.length - 1]; return ys[i] + (ys[i + 1] - ys[i]) * f; }
function hexA(h, a) { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }

// Horizontal bars: rows [{label, value, color, at, valueStr}] scaled to e.max
function drawBars(e, t) {
  e.rows.forEach((r, i) => {
    const p = easeIO(prog(t, r.at, r.dur ?? 1.1)); if (t < r.at) return;
    const y = e.y + i * e.gap; g.globalAlpha = ease(prog(t, r.at, 0.3)) * fadeOut(e, t);
    font(38, 600, F.body); g.fillStyle = C.white; g.fillText(r.label, e.x, y - 22);
    rr(e.x, y, e.w, e.h, e.h / 2); g.fillStyle = C.faint; g.fill();
    let x = e.x; for (const s of r.segs) { const w = e.w * s.v / e.max * p; if (w > 1) { rr(x, y, w, e.h, Math.min(e.h / 2, w / 2)); g.fillStyle = s.color; g.fill(); } x += w; }
    font(46, 700); g.fillStyle = r.vcolor || C.white; g.textAlign = 'right';
    g.fillText(r.valueStr, e.x + e.w, y - 22); g.textAlign = 'left'; g.globalAlpha = 1;
  });
}
// Tide: a slowly rising red waterline with a gentle swell
function drawWave(e, t) {
  if (t < e.at) return; const p = easeIO(prog(t, e.at, e.dur ?? 6));
  const base = e.y0 + (e.y1 - e.y0) * p;
  g.globalAlpha = ease(prog(t, e.at, 0.6)) * fadeOut(e, t);
  for (let L = 0; L < 3; L++) {
    g.beginPath(); g.moveTo(0, H);
    for (let x = 0; x <= W; x += 16) g.lineTo(x, base + L * 34 + Math.sin(x / 210 + t * 1.3 + L) * 14 + Math.sin(x / 90 - t * 0.9) * 5);
    g.lineTo(W, H); g.closePath(); g.fillStyle = hexA(C.red, 0.22 + L * 0.18); g.fill();
  }
  g.globalAlpha = 1;
}
// Tree that grows by itself (head-start card)
function drawTree(e, t) {
  if (t < e.at) return; const p = easeIO(prog(t, e.at, e.dur ?? 4)); g.globalAlpha = fadeOut(e, t);
  g.strokeStyle = C.white; g.lineCap = 'round';
  const br = (x, y, a, len, d) => {
    if (d > 7) return; const k = clamp(p * 8 - d); if (k <= 0) return;
    const x2 = x + Math.cos(a) * len * k, y2 = y - Math.sin(a) * len * k;
    g.lineWidth = Math.max(2, 18 - d * 2.4); g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke();
    if (k >= 1) { br(x2, y2, a + 0.42, len * 0.74, d + 1); br(x2, y2, a - 0.38, len * 0.72, d + 1); }
    else if (d >= 5) { g.fillStyle = C.green; g.beginPath(); g.arc(x2, y2, 9 * k, 0, 7); g.fill(); }
    if (d === 7 - 1 && k >= 1) { g.fillStyle = C.green; g.beginPath(); g.arc(x2, y2, 10, 0, 7); g.fill(); }
  };
  br(e.x, e.y, Math.PI / 2, e.len || 150, 0); g.globalAlpha = 1;
}
// 5-rule map: five pills, active one red; titles revealed for done/active rules
const RULES = ['Time is the multiplier', 'Know when you double', "Interest isn't loyal", 'Guard your percentage', 'Patience pays'];
const SHORT = [['Time is the', 'multiplier'], ['Know when', 'you double'], ['Interest', "isn't loyal"], ['Guard your', 'percentage'], ['Patience', 'pays']];
function drawMap(e, t) {
  const p0 = ease(prog(t, e.at, 0.5)); if (p0 <= 0) return;
  const cx = W / 2, cy = 590, R0 = 330, rad = 118;
  g.globalAlpha = p0 * fadeOut(e, t); font(46, 700); g.fillStyle = C.red; g.textAlign = 'center';
  g.fillText('5 RULES OF MONEY', cx, 130); g.textAlign = 'left';
  g.setLineDash([14, 14]); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.45)';
  g.beginPath(); g.arc(cx, cy, R0, 0, Math.PI * 2 * p0); g.stroke(); g.setLineDash([]);
  RULES.forEach((name, i) => {
    const pi = ease(prog(t, e.at + 0.1 * i, 0.5)); if (pi <= 0) return;
    const ang = -Math.PI / 2 + i * 2 * Math.PI / 5, x = cx + R0 * Math.cos(ang), y = cy + R0 * Math.sin(ang);
    const active = i + 1 === e.active, done = i + 1 < e.active, show = done || active || e.reveal;
    const r = rad * (active ? 1.12 : 1) * (0.7 + 0.3 * pi);
    g.globalAlpha = pi * fadeOut(e, t) * (active ? 1 : done ? 0.8 : 0.6);
    const gr = g.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r);
    if (active) { gr.addColorStop(0, 'rgba(255,120,110,0.95)'); gr.addColorStop(1, hexA(C.red, 0.95)); }
    else { gr.addColorStop(0, 'rgba(255,255,255,0.30)'); gr.addColorStop(1, 'rgba(255,255,255,0.08)'); }
    g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = gr; g.fill(); g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.6)'; g.stroke();
    g.textAlign = 'center'; g.fillStyle = C.white;
    font(30, 700); g.fillText(`RULE ${i + 1}`, x, y - (show ? 30 : -10));
    if (show) { font(31, 600); g.fillText(SHORT[i][0], x, y + 14); g.fillText(SHORT[i][1], x, y + 50); }
    g.textAlign = 'left'; g.globalAlpha = 1;
  });
}

// ---------- persistent overlays on presenter footage
function drawPill(label, t, a0, compact) {   // template chapter pill: frosted glass, top-left
  const p = ease(prog(t, a0, 0.45)); if (p <= 0) return;
  font(36, 800); const tw = g.measureText(label).width; SHADOW = true;
  const x = compact ? 36 : 60, y = (compact ? 40 : 96) - (1 - p) * 14, w = compact ? tw + 56 : Math.max(350, tw + 72), h = 62; g.globalAlpha = p;
  glass(x, y, w, h, h / 2, null);
  g.fillStyle = C.white; g.textBaseline = 'middle'; shadowOn(0.9); g.fillText(label, x + (w - tw) / 2, y + h / 2 + 2); shadowOff();
  g.textBaseline = 'alphabetic'; g.globalAlpha = 1;
}
// Caption (reference style): UPPERCASE heavy Inter, centred in the lower-middle; short phrases; words rise in as spoken
function drawCaption(cap, t) {
  if (t < cap.t0 - 0.05 || t > cap.t1 + 0.35) return;
  const out = 1 - ease(prog(t, cap.t1, 0.3)); SHADOW = true;
  const R = cap.side === 'r';   // side-angle presenter: text on the right, the ABAKA SIKA side
  const size = cap.impact ? (R ? 84 : 92) : (R ? 66 : (cap.size || 74)); font(size, cap.impact ? 900 : 800);
  const up = w => w.toUpperCase(); const sp = g.measureText(' ').width; const maxw = R ? 640 : 1450;
  const lines = [[]]; let lw = 0, prevEnd = false;
  for (const w of cap.words) { const ww = g.measureText(up(w.w)).width; const L = lines[lines.length - 1];
    if (L.length && (lw + ww > maxw || (prevEnd && lw > maxw * 0.25))) { lines.push([]); lw = 0; }
    lines[lines.length - 1].push({ ...w, ww }); lw += ww + sp; prevEnd = /[.?!,]$/.test(w.w); }
  let cur = 0; lines.forEach((ln, i) => { if (t >= ln[0].t - 0.06) cur = i; });
  const ln = lines[cur]; const tot = ln.reduce((a, w) => a + w.ww, 0) + sp * (ln.length - 1);
  let x = (R ? 1560 : W / 2) - tot / 2; const y = R ? 640 : cap.broll ? 930 : 730;   // presenter: centred across the chest (reference); b-roll: lower third
  for (const w of ln) {
    if (t >= w.t - 0.08) { const wi = wordIn(prog(t, w.t - 0.08, RISE.dur));
      g.globalAlpha = wi.a * out; g.fillStyle = w.key ? C.yellow : w.gkey ? C.green : '#FFFFFF';
      g.save(); g.translate(x, y + wi.dy * size); g.scale(wi.sc, wi.sc); shadowOn(); g.fillText(up(w.w), 0, 0); shadowOff(); g.restore(); }
    x += w.ww + sp;
  }
  g.globalAlpha = 1;
}
// Definition layout (reference 2): avatar pushed right (done in the base cut); heading + explanation on the left
function wrapWords(words, maxw) { const lines = [[]]; let lw = 0; const sp = g.measureText(' ').width;
  for (const w of words) { const ww = g.measureText(w.w).width; if (lw + ww > maxw && lines[lines.length - 1].length) { lines.push([]); lw = 0; }
    lines[lines.length - 1].push({ ...w, ww }); lw += ww + sp; } return { lines, sp }; }
function drawSide(sd, t) {
  if (t < sd.t0 || t >= sd.t1) return;   // gone before the framing cuts back (never over his face)
  const out = 1 - ease(prog(t, sd.t1 - 0.3, 0.3)), inn = ease(prog(t, sd.t0, 0.3));
  const gr = g.createLinearGradient(W, 0, 980, 0); gr.addColorStop(0, 'rgba(10,10,10,0.55)'); gr.addColorStop(1, 'rgba(10,10,10,0)');
  g.globalAlpha = inn * out; g.fillStyle = gr; g.fillRect(980, 0, W - 980, H); g.globalAlpha = 1; SHADOW = true;
  const X = 1130; let y = 300;
  // heading: uppercase, words rise in one after another
  let hs = 64; font(hs, 800, 'inter'); const hwid = g.measureText(sd.heading.toUpperCase()).width;
  if (hwid > 730) { hs = 64 * 730 / hwid; font(hs, 800, 'inter'); }
  const hw = sd.heading.toUpperCase().split(' ').map((w, i) => ({ w, t: sd.t0 + 0.12 * i }));
  let x = X; const sp = g.measureText(' ').width;
  for (const w of hw) { const ww = g.measureText(w.w).width;
    if (t >= w.t) { const wi = wordIn(prog(t, w.t, RISE.dur)); g.globalAlpha = wi.a * out; g.fillStyle = '#FFFFFF';
      g.save(); g.translate(x, y + wi.dy * hs); g.scale(wi.sc, wi.sc); shadowOn(); g.fillText(w.w, 0, 0); shadowOff(); g.restore(); }
    x += ww + sp; }
  // body: bold lowercase lines, each word rises in at its cue
  y += 130; font(62, 800, 'inter');
  for (const blk of sd.body) {
    const words = blk.str.split(' ').map((w, i, arr) => ({ w: w.replace(/[*\[\]]/g, ''), c: /^\*/.test(w) ? C.yellow : /^\[/.test(w) ? C.green : null,
      t: blk.at + (blk.span ?? Math.min(1.4, 0.2 * arr.length)) * i / Math.max(1, arr.length - 1) }));
    const { lines, sp: sp2 } = wrapWords(words, 700);
    for (const ln of lines) { let x2 = X;
      for (const w of ln) { if (t >= w.t) { const wi = wordIn(prog(t, w.t, RISE.dur)); g.globalAlpha = wi.a * out; g.fillStyle = w.c || '#FFFFFF';
          g.save(); g.translate(x2, y + wi.dy * 62); g.scale(wi.sc, wi.sc); shadowOn(); g.fillText(w.w, 0, 0); shadowOff(); g.restore(); }
        x2 += w.ww + sp2; }
      y += 74; }
    y += 26;
  }
  g.globalAlpha = 1;
}
// Channel furniture (reference): Subscribe button top-right, ABAKA SIKA wordmark bottom-right
function drawBrand(a) {
  g.globalAlpha = a; SHADOW = true;
  // subscribe + bell prompt (S.bell = start time): hand cursor taps Subscribe, then the bell, ~4.4 s, then back to normal
  const u = S && S.bell != null ? (typeof T_NOW === 'number' ? T_NOW : 0) - S.bell : -1, on = u >= 0 && u < 4.6;
  const grow = on ? ease(prog(u, 0, 0.45)) * (1 - ease(prog(u, 4.0, 0.5))) : 0, k = 1 + 0.4 * grow, subd = on && u >= 1.05 && u < 4.25;
  const bx0 = 1640, by0 = 40, bw = 244, bh = 62;
  g.save(); g.translate(bx0 + bw, by0); g.scale(k, k); g.translate(-(bx0 + bw), -by0);
  const tap1 = on ? Math.max(0, 1 - Math.abs(u - 1.05) / 0.12) : 0; const pk = 1 - 0.07 * tap1;
  g.save(); g.translate(bx0 + bw / 2, by0 + bh / 2); g.scale(pk, pk); g.translate(-(bx0 + bw / 2), -(by0 + bh / 2));
  const bx = bx0, by = by0; rr(bx, by, bw, bh, bh / 2); g.fillStyle = subd ? '#3A3A3E' : C.red; g.fill();
  if (subd) { font(32, 700, 'inter'); g.fillStyle = 'rgba(255,255,255,0.9)'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText('Subscribed', bx + bw / 2, by + bh / 2 + 1); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; }
  else { rr(bx + 20, by + 16, 42, 30, 9); g.fillStyle = '#FFFFFF'; g.fill();
    g.beginPath(); g.moveTo(bx + 36, by + 23); g.lineTo(bx + 36, by + 39); g.lineTo(bx + 50, by + 31); g.closePath(); g.fillStyle = C.red; g.fill();
    font(34, 700, 'inter'); g.fillStyle = '#FFFFFF'; g.textBaseline = 'middle'; g.fillText('Subscribe', bx + 74, by + bh / 2 + 1); g.textBaseline = 'alphabetic'; }
  g.restore();
  if (on) {   // bell button left of Subscribe
    const bp = ease(prog(u, 1.3, 0.3)) * (1 - ease(prog(u, 4.0, 0.35))), cx = bx0 - 48, cy = by0 + bh / 2;
    if (bp > 0) { const ring = u >= 2.35, tap2 = Math.max(0, 1 - Math.abs(u - 2.35) / 0.12);
      g.save(); g.globalAlpha = a * bp; g.translate(cx, cy); g.scale(bp * (1 - 0.08 * tap2), bp * (1 - 0.08 * tap2));
      g.beginPath(); g.arc(0, 0, 31, 0, 7); g.fillStyle = ring ? C.white : '#3A3A3E'; g.fill();
      const wig = ring ? Math.sin((u - 2.35) * 34) * 0.42 * Math.max(0, 1 - (u - 2.35) / 1.1) : 0; g.rotate(wig);
      g.fillStyle = ring ? C.black : C.white; g.beginPath();
      g.moveTo(-14, 9); g.quadraticCurveTo(-12, 4, -12, -2); g.arc(0, -3, 12, Math.PI, 0); g.lineTo(12, -2); g.quadraticCurveTo(12, 4, 14, 9); g.closePath(); g.fill();
      g.beginPath(); g.arc(0, 12, 4.2, 0, 7); g.fill(); g.beginPath(); g.arc(0, -16, 3, 0, 7); g.fill(); g.rotate(-wig);
      if (ring && u < 3.6) { const r = (u - 2.35) / 1.25; g.globalAlpha = a * bp * (1 - r); g.strokeStyle = C.yellow; g.lineWidth = 4; g.lineCap = 'round';
        for (const sd of [-1, 1]) for (const ang of [-0.5, 0, 0.5]) { const c = Math.cos(ang) * sd, s2 = Math.sin(ang); const r0 = 40 + 14 * r;
          g.beginPath(); g.moveTo(c * r0, s2 * r0); g.lineTo(c * (r0 + 12), s2 * (r0 + 12)); g.stroke(); } }
      g.restore(); }
    // hand cursor: glides in, taps Subscribe (1.05 s), moves to the bell, taps it (2.35 s), leaves
    const P = (t0, d) => ease(prog(u, t0, d));
    let x = 1500 + (bx0 + 150 - 1500) * P(0.35, 0.6), y = 330 + (by0 + 44 - 330) * P(0.35, 0.6);
    x += (cx + 6 - (bx0 + 150)) * P(1.55, 0.6); y += (cy + 12 - (by0 + 44)) * P(1.55, 0.6);
    x += 260 * P(3.1, 0.6); y += 380 * P(3.1, 0.6);
    const ca = Math.min(ease(prog(u, 0.3, 0.25)), 1 - ease(prog(u, 3.2, 0.45)));
    if (ca > 0) { const press = Math.max(tap1, Math.max(0, 1 - Math.abs(u - 2.35) / 0.12));
      if (press > 0) { g.globalAlpha = a * 0.5 * press; g.beginPath(); g.arc(x, y, 34 * (1.6 - press), 0, 7); g.fillStyle = C.white; g.fill(); }
      g.save(); g.globalAlpha = a * ca; g.translate(x, y); g.scale(1.5 * (1 - 0.12 * press), 1.5 * (1 - 0.12 * press)); g.rotate(-0.18);
      g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 12; g.shadowOffsetY = 4;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 34); g.lineTo(8, 26); g.lineTo(14, 39); g.lineTo(20, 36); g.lineTo(14, 24); g.lineTo(25, 24); g.closePath();
      g.fillStyle = C.white; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 2.4; g.strokeStyle = C.black; g.lineJoin = 'round'; g.stroke(); g.restore(); }
  }
  g.restore(); g.globalAlpha = a;
  font(46, 800, 'inter'); g.fillStyle = '#FFFFFF'; g.textAlign = 'right'; shadowOn(0.8); g.fillText('ABAKA', 1872, 990); g.fillText('SIKA', 1872, 1036); shadowOff(); g.textAlign = 'left';
  // disclaimer (S.disclaimer = {t0, t1, str}): small frosted bar bottom-left, clear of the wordmark
  const D = S && S.disclaimer, tn = typeof T_NOW === 'number' ? T_NOW : 0;
  if (D && tn >= D.t0 - 0.1 && tn < D.t1 + 0.5) { const q = ease(prog(tn, D.t0, 0.4)) * (1 - ease(prog(tn, D.t1, 0.4)));
    font(25, 600, 'inter'); const words = D.str.split(' '), lines = []; let ln = '';
    for (const w of words) { const tr = ln ? ln + ' ' + w : w; if (g.measureText(tr).width > 1180 && ln) { lines.push(ln); ln = w; } else ln = tr; } lines.push(ln);
    const h = 30 + 34 * lines.length, x = 60, y = 1040 - h + (1 - q) * 20;
    g.globalAlpha = a * q; rr(x, y, 1240, h, 18); g.fillStyle = 'rgba(10,10,10,0.62)'; g.fill(); g.lineWidth = 1.5; g.strokeStyle = 'rgba(255,255,255,0.22)'; g.stroke();
    g.fillStyle = 'rgba(255,255,255,0.92)'; lines.forEach((l, i) => g.fillText(l, x + 30, y + 40 + 34 * i)); }
  g.globalAlpha = 1;
}
let T_NOW = 0;
// ---------- scene runner
let S = null; const IMG = {}; let CLEAR = false; let SC = 1;
// render scale: layout stays in 1920x1080 units, pixels are drawn at SC x (SC=2 -> native 3840x2160)
function setScale(k) { SC = k; cv.width = W * k; cv.height = H * k; oc.width = W * k; oc.height = H * k; return [cv.width, cv.height]; }
window.setScale = setScale;
async function loadImages(list) { await Promise.all(list.map(src => new Promise(res => { const im = new Image(); im.onload = () => { IMG[src] = im; res(); }; im.onerror = () => res(); im.src = src; }))); return Object.keys(IMG).length; }
window.loadImages = loadImages;
function setup(scenes) { S = scenes; return { cards: scenes.cards.length, overlays: scenes.overlays.length, captions: scenes.captions.length }; }
function cardAt(t) { return S.cards.find(c => t >= c.t0 && t < c.t1); }
// card entrance (never the same twice in a row; chosen in scenes.py): slide | zoom | wipe | flip | rise | fade
function composite(card, t) {
  const full = card.side !== 'r'; const p = full ? 1 : ease(prog(t, card.t0, 0.38)), q = full ? 1 : 1 - ease(prog(t, card.t1 - 0.2, 0.2)); const cx = card.side === 'r' ? 1430 : W / 2;
  g.save(); g.globalAlpha = q;
  switch (card.enter) {
    case 'slide': g.globalAlpha *= Math.min(1, p * 1.6); g.translate((1 - p) * 420, 0); break;
    case 'zoom': { g.globalAlpha *= Math.min(1, p * 1.6); const z = 0.82 + 0.18 * p; g.translate(cx, H / 2); g.scale(z, z); g.translate(-cx, -H / 2); break; }
    case 'wipe': { const x0 = card.side === 'r' ? 900 : 0; g.beginPath(); g.rect(x0, 0, (W - x0) * p, H); g.clip(); break; }
    case 'flip': { const k = Math.max(0.001, p); g.globalAlpha *= Math.min(1, p * 2); g.translate(cx, H / 2); g.scale(k, 1); g.translate(-cx, -H / 2); break; }
    case 'rise': g.globalAlpha *= Math.min(1, p * 1.6); g.translate(0, (1 - p) * 140); break;
    case 'tear': { const pt = ease(prog(t, card.t0, 0.5)), xe = -120 + (W + 240) * pt; g.beginPath(); g.moveTo(0, 0); g.lineTo(xe, 0);
      for (let k = 0; k <= 24; k++) g.lineTo(xe + (k % 2 ? 34 : -22) + Math.sin(k * 2.3) * 18, k * H / 24); g.lineTo(0, H); g.closePath(); g.clip(); break; }
    default: g.globalAlpha *= p;
  }
  g.drawImage(oc, 0, 0, W, H); g.restore();
}
// End card (owner's "Subscribe or Follow / @Abakasika" card, 16:9): full screen after the last line, S.endcard = {t0, dur}
function drawEndcard(t) {
  const E = S.endcard, u = t - E.t0, p = ease(prog(u, 0, 0.6)), z = 1.0 + 0.035 * Math.min(1, u / E.dur);
  const rg = g.createRadialGradient(W / 2, H * 0.48, 80, W / 2, H * 0.5, 1150); rg.addColorStop(0, '#FA1208'); rg.addColorStop(0.6, '#E00C06'); rg.addColorStop(1, '#8E0603');
  g.fillStyle = rg; g.fillRect(0, 0, W, H);
  g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  const sh = (b, y) => { g.shadowColor = 'rgba(60,0,0,0.75)'; g.shadowBlur = b; g.shadowOffsetX = y * 0.6; g.shadowOffsetY = y; };
  const off = () => { g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetX = 0; g.shadowOffsetY = 0; };
  g.letterSpacing = '0px'; g.textBaseline = 'alphabetic';
  // line 1 rises in
  g.globalAlpha = p; g.font = 'italic 700 96px "Poppins", sans-serif'; g.fillStyle = '#FFFFFF'; g.textAlign = 'center';
  sh(14, 7); g.fillText('Subscribe or Follow', W / 2, 470 + (1 - p) * 40); off();
  // line 2: YouTube logo + handle, a beat later
  const q = ease(prog(u, 0.35, 0.6)); g.globalAlpha = q;
  g.font = '800 128px "Poppins", sans-serif'; const hw = g.measureText('@Abakasika').width, lw = 172, lh = 120, gap = 34, x0 = (W - (lw + gap + hw)) / 2, ly = 520 + (1 - q) * 40;
  sh(22, 9); rr(x0, ly, lw, lh, 30); g.fillStyle = '#E80C07'; g.fill(); off();
  g.lineWidth = 4; g.strokeStyle = 'rgba(120,0,0,0.6)'; g.stroke();
  const pp = 1 + 0.06 * Math.max(0, Math.sin((u - 1.2) * 4)) * (u > 1.2 && u < 2.0 ? 1 : 0);
  g.save(); g.translate(x0 + lw / 2, ly + lh / 2); g.scale(pp, pp);
  g.beginPath(); g.moveTo(-18, -30); g.lineTo(-18, 30); g.lineTo(34, 0); g.closePath(); g.fillStyle = '#FFFFFF'; g.fill(); g.restore();
  g.textAlign = 'left'; g.fillStyle = '#FFFFFF'; sh(18, 9); g.fillText('@Abakasika', x0 + lw + gap, ly + 104); off();
  g.restore(); g.globalAlpha = 1; g.textAlign = 'left';
  if (u < 0.5) { g.globalAlpha = 1 - ease(prog(u, 0, 0.5)); g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
}
function drawAt(t) {
  T_NOW = t;
  if (S.endcard && t >= S.endcard.t0) { G0.setTransform(SC, 0, 0, SC, 0, 0); g = G0; g.clearRect(0, 0, W, H); drawEndcard(t); return; }
  G0.setTransform(SC, 0, 0, SC, 0, 0); OG.setTransform(SC, 0, 0, SC, 0, 0);
  g.clearRect(0, 0, W, H);
  const card = cardAt(t);
  if (card) {
    g = OG; SHADOW = card.side === 'r'; CLEAR = false; g.clearRect(0, 0, W, H);
    if (card.side === 'r') {   // beside the presenter: soft dark field on the right, he stays clear on the left
      const gr = g.createLinearGradient(W, 0, 900, 0); gr.addColorStop(0, 'rgba(10,10,10,0.78)'); gr.addColorStop(0.75, 'rgba(10,10,10,0.55)'); gr.addColorStop(1, 'rgba(10,10,10,0)');
      g.fillStyle = gr; g.fillRect(900, 0, W - 900, H);
    } else if (card.kind === 'clear') {   // quote over b-roll: dark gradient, footage stays visible
      g.fillStyle = 'rgba(10,10,10,0.55)'; g.fillRect(0, 0, W, H);
    } else if (card.kind === 'chapter') { g.fillStyle = C.black; g.fillRect(0, 0, W, H);   // Monk 2 aurora mapped to brand: black with a deep red / green glow
      const gc = card.glow === 'green' ? 'rgba(11,122,59,0.55)' : card.glow === 'gold' ? 'rgba(255,210,31,0.28)' : 'rgba(211,22,28,0.5)';
      const rg = g.createRadialGradient(W * 0.3, H * 0.2, 50, W * 0.4, H * 0.4, 1300); rg.addColorStop(0, gc); rg.addColorStop(1, 'rgba(10,10,10,0)'); g.fillStyle = rg; g.fillRect(0, 0, W, H);
    } else if (card.kind !== 'receipt') { g.fillStyle = C.black; g.fillRect(0, 0, W, H);
      const rg = g.createRadialGradient(W / 2, H * 0.45, 100, W / 2, H * 0.45, 1250); rg.addColorStop(0, 'rgba(40,40,44,0.55)'); rg.addColorStop(1, 'rgba(10,10,10,0)');
      g.fillStyle = rg; g.fillRect(0, 0, W, H); }
    for (const e of card.els) { g.save(); EL[e.type](e, t); g.restore(); }
    g = G0; composite(card, t);
    if (card.kind === 'clear') for (const b of S.badges || []) if (t >= b.t0 && t < b.t1) drawBadge(b, t);
  } else {
    SHADOW = true;
    for (const o of S.overlays) if (t >= o.t0 - 0.3 && t < o.t1 + 0.4) {
      if (o.panel) { const [x, y, w, h] = o.panel; const a = ease(prog(t, o.t0 - 0.25, 0.3)) * (1 - ease(prog(t, o.t1 + 0.05, 0.3)));
        g.globalAlpha = a; rr(x, y, w, h, h / 2); const gr = g.createLinearGradient(0, y, 0, y + h);
        gr.addColorStop(0, 'rgba(200,200,205,0.42)'); gr.addColorStop(1, 'rgba(150,150,155,0.38)'); g.fillStyle = gr; g.fill();
        g.lineWidth = 2.5; g.strokeStyle = 'rgba(255,255,255,0.75)'; g.stroke(); g.globalAlpha = 1; }
      for (const e of o.els) { g.save(); EL[e.type]({ ...e, until: e.until ?? o.t1 }, t); g.restore(); } }
    for (const th of S.thoughts || []) drawThought(th, t);
    for (const b of S.badges || []) if (t >= b.t0 && t < b.t1) drawBadge(b, t);
  }
  SHADOW = false;
  drawBrand(1);
  if (S.fadeout && t > S.fadeout) { g.globalAlpha = ease(prog(t, S.fadeout, 0.8)); g.fillStyle = C.black; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
}
window.setup = setup; window.drawAt = drawAt;

// ================= MAIN MONK additions (Suit) =================
// Character card: frosted black glass, coloured edge (Simon red, Solomon green), name + lines that land on cue
EL.charcard = function (e, t) {
  const p = ease(prog(t, e.at, 0.45)); if (p <= 0) return; const x = e.x - e.w / 2, y = e.y - e.h / 2 + (1 - p) * 40;
  g.globalAlpha = p * fadeOut(e, t); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 40; g.shadowOffsetY = 12;
  rr(x, y, e.w, e.h, 34); g.fillStyle = 'rgba(16,16,18,0.94)'; g.fill(); shadowOff();
  g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.14)'; g.stroke();
  g.save(); rr(x, y, e.w, e.h, 34); g.clip(); g.fillStyle = e.color; g.fillRect(x, y, e.w, 14); g.restore();
  g.beginPath(); g.arc(x + 70, y + 92, 26, 0, 7); g.fillStyle = e.color; g.fill();
  font(30, 800); g.fillStyle = C.white; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(e.name[0], x + 70, y + 93); g.textBaseline = 'alphabetic';
  font(54, 900); g.textAlign = 'left'; g.fillText(e.name.toUpperCase(), x + 116, y + 112);
  g.globalAlpha = 1;
  for (const l of e.lines || []) { const q = ease(prog(t, l.at, 0.4)); if (q <= 0) continue;
    g.globalAlpha = q * p * fadeOut(e, t); const sz = l.size || 46; font(sz, l.weight || 800, l.fam);
    g.fillStyle = l.color || C.white; g.fillText(l.s, x + 56, y + l.dy + (1 - q) * 18); if (l.strike != null) { const k = ease(prog(t, l.strike, 0.35)); g.fillStyle = C.red; g.fillRect(x + 50, y + l.dy - sz * 0.33, (g.measureText(l.s).width + 12) * k, Math.max(5, sz * 0.09)); } }
  g.globalAlpha = 1;
};
// Name pill on real people / places (glass, two lines)
EL.namepill = function (e, t) {
  const p = ease(prog(t, e.at, 0.4)); if (p <= 0) return; SHADOW = true;
  font(44, 800); const w1 = g.measureText(e.name).width; font(28, 600); const w2 = g.measureText(e.role || '').width;
  const w = Math.max(w1, w2) + 120, h = e.role ? 122 : 84, x = e.x - (1 - p) * 30, y = e.y - h;
  g.globalAlpha = p * fadeOut(e, t); glass(x, y, w, h, h / 2, null);
  g.beginPath(); g.arc(x + 46, y + h / 2, 12, 0, 7); g.fillStyle = e.color || C.yellow; g.fill();
  font(44, 800); g.fillStyle = C.white; shadowOn(0.8); g.fillText(e.name, x + 76, y + (e.role ? 58 : 58));
  if (e.role) { font(28, 600); g.fillStyle = 'rgba(255,255,255,0.85)'; g.fillText(e.role, x + 76, y + 98); }
  shadowOff(); g.globalAlpha = 1;
};
// Grid of small squares filling in (1,300 Saturdays)
EL.squares = function (e, t) {
  if (t < e.at) return; const k = Math.floor((e.upto ?? e.n) * easeIO(prog(t, e.at, e.dur || 2))); g.globalAlpha = fadeOut(e, t);
  for (let i = 0; i < e.n; i++) { const c = i % e.cols, r = Math.floor(i / e.cols);
    g.fillStyle = i < k ? (e.color || C.yellow) : 'rgba(255,255,255,0.10)'; g.fillRect(e.x + c * (e.size + e.gap), e.y + r * (e.size + e.gap), e.size, e.size); }
  g.globalAlpha = 1;
};
// Age span: axis from a0 to a1, bars [{from,to,color,at,dur,label,lcolor,dash}] grow left to right
EL.span = function (e, t) {
  const p0 = ease(prog(t, e.at, 0.4)); if (p0 <= 0) return; const X = a => e.x + e.w * (a - e.a0) / (e.a1 - e.a0);
  g.globalAlpha = p0 * fadeOut(e, t);
  g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 3; g.beginPath(); g.moveTo(e.x, e.y + e.h + 18); g.lineTo(e.x + e.w, e.y + e.h + 18); g.stroke();
  font(30, 700); g.textAlign = 'center';
  for (const a of e.ticks || []) { g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillRect(X(a) - 1.5, e.y + e.h + 8, 3, 20); g.fillText(String(a), X(a), e.y + e.h + 64); }
  g.textAlign = 'left';
  for (const b of e.bars) { const q = easeIO(prog(t, b.at, b.dur || 1.2)); if (t < b.at) continue; const x0 = X(b.from), x1 = X(b.from + (b.to - b.from) * q);
    g.globalAlpha = fadeOut(e, t) * ease(prog(t, b.at, 0.2));
    if (b.dash) { g.setLineDash([16, 14]); g.strokeStyle = b.color; g.lineWidth = 6; g.beginPath(); g.moveTo(x0, e.y + e.h / 2); g.lineTo(x1, e.y + e.h / 2); g.stroke(); g.setLineDash([]); }
    else { rr(x0, e.y, Math.max(2, x1 - x0), e.h, 12); g.fillStyle = b.color; g.fill(); }
    if (b.label && q > 0.6) { font(b.lsize || 40, 800); g.fillStyle = b.lcolor || C.white; g.globalAlpha *= ease((q - 0.6) / 0.4);
      const lx = b.lalign === 'in' ? x0 + 24 : x1 + 22; g.fillText(b.label, lx, e.y + e.h / 2 + 14); } }
  g.globalAlpha = 1;
};
// Stacked life bar: segs [{v,label,color,at,tcolor}] appear in turn, label inside, years under
EL.lifebar = function (e, t) {
  if (t < e.at) return; let x = e.x; const tot = e.segs.reduce((a, s) => a + s.v, 0); g.globalAlpha = fadeOut(e, t);
  for (const s of e.segs) { const w = e.w * s.v / tot, q = easeIO(prog(t, s.at, 0.6)); if (t >= s.at) {
      rr(x + 3, e.y, Math.max(2, (w - 6) * q), e.h, 14); g.fillStyle = s.color; g.fill();
      if (q > 0.7) { g.globalAlpha = fadeOut(e, t) * ease((q - 0.7) / 0.3); font(e.fs || 40, 800); g.textAlign = 'center'; g.fillStyle = s.tcolor || C.white;
        g.fillText(s.label, x + w / 2, e.y + e.h / 2 + 14); font(30, 700); g.fillStyle = 'rgba(255,255,255,0.75)'; g.fillText(s.sub || `${s.v} yrs`, x + w / 2, e.y + e.h + 50); g.textAlign = 'left'; g.globalAlpha = fadeOut(e, t); } }
    x += w; }
  g.globalAlpha = 1;
};
// Notebook / list rows: [{s,at,color,check}] with a ruled line under each
EL.rows = function (e, t) {
  e.rows.forEach((r, i) => { const q = ease(prog(t, r.at, 0.4)); if (q <= 0) return; const y = e.y + i * e.gap;
    g.globalAlpha = q * fadeOut(e, t) * (r.dim && t > r.dim ? 0.35 : 1);
    if (e.num) { g.beginPath(); g.arc(e.x + 30, y - 16, 30, 0, 7); g.fillStyle = r.color || C.red; g.fill(); font(32, 900); g.fillStyle = r.ncolor || C.white; g.textAlign = 'center'; g.fillText(String(i + 1), e.x + 30, y - 4); g.textAlign = 'left'; }
    font(e.size || 58, 800); g.fillStyle = r.tcolor || C.white; g.fillText(r.s, e.x + (e.num ? 90 : 0) + (1 - q) * 30, y);
    if (e.rule) { g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(e.x, y + 28, e.w, 3); }
    if (r.v) { font(e.size || 58, 900); g.fillStyle = r.vcolor || C.yellow; g.textAlign = 'right'; g.fillText(r.v, e.x + e.w, y); g.textAlign = 'left'; } });
  g.globalAlpha = 1;
};
// Gold box with black text (black on gold, never white on gold)
EL.goldtag = function (e, t) {
  const p = ease(prog(t, e.at, 0.3)); if (p <= 0) return; font(e.size || 44, 900); const tw = g.measureText(e.str).width, h = (e.size || 44) * 1.7, w = tw + 60;
  const x = e.align === 'left' ? e.x : e.x - w / 2, y = e.y - h / 2; g.globalAlpha = p * fadeOut(e, t);
  g.save(); g.translate(x + w / 2, y + h / 2); g.scale(0.85 + 0.15 * p, 0.85 + 0.15 * p); g.translate(-(x + w / 2), -(y + h / 2));
  rr(x, y, w, h, 14); g.fillStyle = e.bg || C.yellow; g.fill(); g.fillStyle = e.color || C.black; g.textBaseline = 'middle'; g.fillText(e.str, x + 30, y + h / 2 + 2); g.textBaseline = 'alphabetic'; g.restore(); g.globalAlpha = 1;
};
// Price line keyed to speech: pts [{t, v, label, lcolor, color}] — the line reaches each point when it's said
EL.tline = function (e, t) {
  const p0 = ease(prog(t, e.at, 0.4)); if (p0 <= 0) return; const n = e.pts.length;
  const X = i => e.x + e.w * i / (n - 1), Y = v => e.y + e.h - e.h * (v - (e.min || 0)) / (e.max - (e.min || 0));
  g.globalAlpha = p0 * fadeOut(e, t);
  g.strokeStyle = C.faint; g.lineWidth = 2; font(26, 600); g.fillStyle = C.dim; g.textAlign = 'right';
  for (const gv of e.grid || []) { g.beginPath(); g.moveTo(e.x, Y(gv)); g.lineTo(e.x + e.w, Y(gv)); g.stroke(); g.fillText('$' + gv, e.x - 18, Y(gv) + 9); }
  g.textAlign = 'left';
  let last = null;
  for (let i = 1; i < n; i++) { const a = e.pts[i - 1], b = e.pts[i]; if (t < a.t) break;
    const q = easeIO(prog(t, a.t, Math.max(0.05, b.t - a.t))); const x1 = X(i - 1) + (X(i) - X(i - 1)) * q, y1 = Y(a.v) + (Y(b.v) - Y(a.v)) * q;
    if (b.fill) { g.beginPath(); g.moveTo(X(i - 1), Y(e.min || 0)); g.lineTo(X(i - 1), Y(a.v)); g.lineTo(x1, y1); g.lineTo(x1, Y(e.min || 0)); g.closePath(); g.fillStyle = hexA(b.fill, 0.22); g.fill(); }
    g.beginPath(); g.moveTo(X(i - 1), Y(a.v)); g.lineTo(x1, y1); g.strokeStyle = b.color || C.white; g.lineWidth = 7; g.lineCap = 'round'; g.stroke(); last = [x1, y1, b.color || C.white]; }
  if (t >= e.pts[0].t && !last) last = [X(0), Y(e.pts[0].v), C.white];
  if (last) { g.beginPath(); g.arc(last[0], last[1], 13, 0, 7); g.fillStyle = last[2]; g.fill(); }
  e.pts.forEach((pt, i) => { if (!pt.label || t < pt.t) return; const q = ease(prog(t, pt.t, 0.3)); g.globalAlpha = q * p0 * fadeOut(e, t);
    font(pt.lsize || 50, 800, 'pop'); g.fillStyle = pt.lcolor || C.white; g.textAlign = 'center'; g.fillText(pt.label, X(i), Y(pt.v) + (pt.below ? 70 : -34)); g.textAlign = 'left'; });
  g.globalAlpha = 1;
};
// Simple person silhouette (head + body), optional outline and tag
EL.figure = function (e, t) {
  const p = ease(prog(t, e.at, 0.4)); if (p <= 0) return; g.globalAlpha = p * fadeOut(e, t);
  const h = e.h, w = h * 0.36, x = e.x - w / 2, y = e.y - h, hr = h * 0.09;
  g.beginPath(); g.arc(e.x, y + hr, hr, 0, 7); rr(x, y + hr * 2.4, w, h - hr * 2.4, w * 0.3);
  if (e.outline) { g.lineWidth = 6; g.strokeStyle = e.color; g.stroke(); } else { g.fillStyle = e.color; g.fill(); }
  if (e.tag) { font(40, 800, 'pop'); g.fillStyle = e.tcolor || C.white; g.textAlign = 'center'; g.fillText(e.tag, e.x, e.y + 64); g.textAlign = 'left'; }
  g.globalAlpha = 1;
};

// ================= MONK 1 graphic systems (re-skinned black / red / gold) =================
// Bubble map: three glowing spheres on a dashed orbit; the active one lights red and the camera eases toward it.
function sphere(x, y, r, on, a) {
  g.save(); g.globalAlpha = a;
  if (on) { g.shadowColor = 'rgba(211,22,28,0.75)'; g.shadowBlur = 90; }
  const gr = g.createRadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r);
  if (on) { gr.addColorStop(0, '#FF6A6E'); gr.addColorStop(0.45, '#D3161C'); gr.addColorStop(1, '#5A0508'); }
  else { gr.addColorStop(0, 'rgba(255,255,255,0.30)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.10)'); gr.addColorStop(1, 'rgba(255,255,255,0.05)'); }
  g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = gr; g.fill(); shadowOff();
  g.lineWidth = 2; g.strokeStyle = on ? 'rgba(255,200,200,0.7)' : 'rgba(255,255,255,0.45)'; g.stroke();
  const sh = g.createRadialGradient(x - r * 0.4, y - r * 0.55, 2, x - r * 0.4, y - r * 0.55, r * 0.55);   // specular sheen
  sh.addColorStop(0, 'rgba(255,255,255,0.45)'); sh.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = sh; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  g.restore();
}
EL.orbit = function (e, t) {
  const p0 = ease(prog(t, e.at, 0.5)); if (p0 <= 0) return;
  let act = -1; e.cues.forEach((c, k) => { if (t >= c) act = k; });
  const cx = e.x ?? 960, cy = e.y ?? 560, R = e.R ?? 330, angs = [-90, 150, 30];
  const P = angs.map(a => [cx + R * Math.cos(a * Math.PI / 180), cy + R * 0.82 * Math.sin(a * Math.PI / 180)]);
  // camera push toward the active bubble
  const ca = act >= 0 ? easeIO(prog(t, e.cues[act], 0.6)) : 0; const tgt = act >= 0 ? P[act] : [cx, cy];
  const z = 1 + 0.10 * ca; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-(W / 2 + (tgt[0] - W / 2) * 0.25 * ca), -(H / 2 + (tgt[1] - H / 2) * 0.25 * ca));
  g.globalAlpha = p0 * fadeOut(e, t); g.setLineDash([10, 14]); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.28)';
  g.beginPath(); g.ellipse(cx, cy, R, R * 0.82, 0, 0, 7); g.stroke(); g.setLineDash([]);
  e.labels.forEach((lab, k) => {
    const pk = ease(prog(t, e.at + 0.12 * k, 0.45)); if (pk <= 0) return; const on = k === act, done = act > k;
    const r = (e.r ?? 175) * (0.6 + 0.4 * pk) * (on ? 1 + 0.12 * ease(prog(t, e.cues[k], 0.35)) : 1);
    sphere(P[k][0], P[k][1], r, on, pk * fadeOut(e, t));
    g.globalAlpha = pk * fadeOut(e, t); font(on ? 50 : 44, 800); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = on ? C.white : done ? 'rgba(255,255,255,0.85)' : 'rgba(255,255,255,0.7)'; g.fillText(lab, P[k][0], P[k][1] + 2);
    g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  });
  g.restore(); g.globalAlpha = 1;
};
// Round 3D icon with a white glyph (scissors / count / moon / ...)
function glyph(kind, x, y, s) {
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = C.white; g.fillStyle = C.white; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round';
  if (kind === 'scissors') { g.beginPath(); g.arc(-26, 30, 16, 0, 7); g.stroke(); g.beginPath(); g.arc(26, 30, 16, 0, 7); g.stroke();
    g.beginPath(); g.moveTo(-16, 18); g.lineTo(22, -40); g.moveTo(16, 18); g.lineTo(-22, -40); g.stroke(); }
  else if (kind === 'count') { rr(-34, -44, 68, 88, 12); g.stroke(); g.fillRect(-22, -32, 44, 18);
    for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { g.beginPath(); g.arc(-18 + c * 18, 4 + r * 20, 5, 0, 7); g.fill(); } }
  else if (kind === 'moon') { g.beginPath(); g.arc(0, 0, 40, 0.35 * Math.PI, 1.65 * Math.PI, false); g.arc(18, -6, 32, 1.5 * Math.PI, 0.45 * Math.PI, true); g.closePath(); g.fill();
    g.beginPath(); g.arc(34, -34, 4, 0, 7); g.fill(); }
  else if (kind === 'in') { g.beginPath(); g.moveTo(0, -40); g.lineTo(0, 30); g.moveTo(-26, 6); g.lineTo(0, 32); g.lineTo(26, 6); g.stroke(); g.fillRect(-36, 38, 72, 7); }
  else if (kind === 'out') { g.beginPath(); g.moveTo(0, 34); g.lineTo(0, -34); g.moveTo(-26, -10); g.lineTo(0, -36); g.lineTo(26, -10); g.stroke(); g.fillRect(-36, 38, 72, 7); }
  else if (kind === 'heart') { g.beginPath(); g.moveTo(0, 36); g.bezierCurveTo(-60, -6, -30, -50, 0, -20); g.bezierCurveTo(30, -50, 60, -6, 0, 36); g.fill(); }
  g.restore();
}
function icon3d(kind, x, y, r, tint, a) {
  g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 50; g.shadowOffsetY = 18;
  const gr = g.createRadialGradient(x - r * 0.35, y - r * 0.45, r * 0.1, x, y, r);
  if (tint === 'gold') { gr.addColorStop(0, '#FFF0A0'); gr.addColorStop(0.5, '#FFD21F'); gr.addColorStop(1, '#8A6A00'); }
  else { gr.addColorStop(0, '#FF7478'); gr.addColorStop(0.5, '#D3161C'); gr.addColorStop(1, '#5A0508'); }
  g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = gr; g.fill(); shadowOff();
  g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.55)'; g.stroke();
  const sh = g.createRadialGradient(x - r * 0.35, y - r * 0.5, 2, x - r * 0.35, y - r * 0.5, r * 0.6); sh.addColorStop(0, 'rgba(255,255,255,0.55)'); sh.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = sh; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  glyph(kind, x, y, r / 85); g.restore();
}
// Icon carousel: the active icon big in the centre with its label; the others smaller and dim at the sides (slides in).
EL.icons = function (e, t) {
  if (t < e.at || (e.until != null && t >= e.until)) return; const k = e.active, n = e.items.length; const sl = easeIO(prog(t, e.at, 0.55));
  const off = (1 - sl) * 520;   // slide from the right as the new item takes focus
  for (let j = 0; j < n; j++) {
    const d = j - k; if (Math.abs(d) > 1 && !(e.showAll)) continue;
    const x = 960 + d * 560 + off, big = d === 0, r = big ? 170 : 105;
    icon3d(e.items[j].icon, x, 470, r, big ? e.items[j].tint : 'red', (big ? 1 : 0.35) * fadeOut(e, t));
    g.globalAlpha = (big ? 1 : 0.4) * fadeOut(e, t); font(big ? 64 : 40, 800); g.textAlign = 'center';
    g.fillStyle = big ? (e.items[j].tint === 'gold' ? C.yellow : C.white) : 'rgba(255,255,255,0.7)'; g.fillText(e.items[j].label, x, 470 + r + (big ? 100 : 70));
    g.textAlign = 'left'; g.globalAlpha = 1;
  }
};
// Clipboard: black board, metal clip, white sheet; lines type on as they are spoken.
EL.clipboard = function (e, t) {
  const p = ease(prog(t, e.at, 0.45)); if (p <= 0) return; const x = e.x ?? 560, y = (e.y ?? 120) + (1 - p) * 60, w = e.w ?? 800, h = e.h ?? 880;
  g.save(); g.globalAlpha = p * fadeOut(e, t); g.translate(x + w / 2, y + h / 2); g.rotate(-0.025); g.translate(-(x + w / 2), -(y + h / 2));
  g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 60; g.shadowOffsetY = 24; rr(x, y, w, h, 34); g.fillStyle = '#1B1B1E'; g.fill(); shadowOff();
  g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.12)'; g.stroke();
  rr(x + 40, y + 70, w - 80, h - 110, 10); g.fillStyle = '#F7F5F0'; g.fill();
  const cg = g.createLinearGradient(0, y - 30, 0, y + 70); cg.addColorStop(0, '#E8E8EC'); cg.addColorStop(1, '#8D8D94');   // clip
  rr(x + w / 2 - 130, y - 26, 260, 96, 22); g.fillStyle = cg; g.fill(); rr(x + w / 2 - 50, y - 6, 100, 30, 14); g.fillStyle = '#1B1B1E'; g.fill();
  font(46, 800); g.fillStyle = '#111111'; g.fillText(e.title, x + 90, y + 190);
  g.fillStyle = C.red; g.fillRect(x + 90, y + 214, 120, 7);
  e.lines.forEach((l, k) => { if (t < l.at) return; const ly = y + 330 + k * 170, n = Math.floor(clamp((t - l.at) / 0.6) * l.s.length);
    font(44, 700); g.fillStyle = l.color || '#111111'; g.fillText(l.s.slice(0, n), x + 90, ly);
    g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x + 90, ly + 56, w - 180, 3);
    if (l.strike != null && t >= l.strike) { const k = ease(prog(t, l.strike, 0.35)); g.fillStyle = C.red; g.fillRect(x + 84, ly - 16, (g.measureText(l.s).width + 12) * k, 7); }
    if (n >= l.s.length && l.blank) { const q = ease(prog(t, l.at + 0.6, 0.3)); g.globalAlpha = q * p * fadeOut(e, t); font(44, 600); g.fillStyle = C.red; g.fillText('$ ______', x + 90, ly + 48 + 0); g.globalAlpha = p * fadeOut(e, t); } });
  g.restore(); g.globalAlpha = 1;
};
// Glass prompt bars: frosted rounded bars stack up, text types on, a round send button on the right.
EL.prompts = function (e, t) {
  e.rows.forEach((r, k) => { const p = ease(prog(t, r.at, 0.4)); if (p <= 0) return; const w = e.w ?? 1200, h = 118, x = 960 - w / 2, y = (e.y ?? 330) + k * 170 + (1 - p) * 40;
    g.globalAlpha = p * fadeOut(e, t); glass(x, y, w, h, h / 2, r.gold ? C.yellow : null);
    const n = Math.floor(clamp((t - r.at) / 0.55) * r.s.length); font(46, 700); g.fillStyle = r.gold ? '#111111' : C.white; g.fillText(r.s.slice(0, n), x + 60, y + h / 2 + 16);
    g.beginPath(); g.arc(x + w - h / 2, y + h / 2, 38, 0, 7); g.fillStyle = r.gold ? '#111111' : C.red; g.fill();
    g.strokeStyle = r.gold ? C.yellow : C.white; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); const bx = x + w - h / 2, by = y + h / 2;
    g.moveTo(bx, by + 16); g.lineTo(bx, by - 16); g.moveTo(bx - 13, by - 4); g.lineTo(bx, by - 17); g.lineTo(bx + 13, by - 4); g.stroke(); g.globalAlpha = 1; });
};

// ================= CAR (Rich vs Freedom) additions =================
// Chapter map: the car's 4 pieces on a dashed orbit, the active one glows red (Monk 1 bubble map, 4 stops)
EL.map4 = function (e, t) {
  const p0 = ease(prog(t, e.at, 0.5)); if (p0 <= 0) return; const cx = 960, cy = 580, R = 340, rad = 128;
  g.globalAlpha = p0 * fadeOut(e, t); g.setLineDash([12, 14]); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.35)';
  g.beginPath(); g.ellipse(cx, cy, R * 1.25, R * 0.85, 0, 0, Math.PI * 2 * p0); g.stroke(); g.setLineDash([]);
  font(42, 800); g.fillStyle = C.yellow; g.textAlign = 'center'; g.fillText(e.title || 'THE REAL COST', cx, cy + 14); g.textAlign = 'left';
  const A = [-90, 0, 90, 180];
  e.labels.forEach((lab, k) => {
    const pk = ease(prog(t, e.at + 0.15 * k, 0.45)); if (pk <= 0) return;
    const a = A[k] * Math.PI / 180, x = cx + R * 1.25 * Math.cos(a), y = cy + R * 0.85 * Math.sin(a), on = k + 1 === e.active;
    sphere(x, y, rad * (0.6 + 0.4 * pk) * (on ? 1.12 : 1), on, pk * fadeOut(e, t) * (on || !e.active ? 1 : 0.7));
    g.globalAlpha = pk * fadeOut(e, t); g.textAlign = 'center'; g.fillStyle = C.white;
    font(28, 700); g.fillText(String(k + 1), x, y - 22); font(on ? 40 : 34, 800); g.fillText(lab, x, y + 26); g.textAlign = 'left';
  });
  g.globalAlpha = 1;
};
// Stamp: big rotated outline word that thumps in
EL.stamp = function (e, t) {
  const p = prog(t, e.at, 0.25); if (p <= 0) return; const k = 1.6 - 0.6 * ease(p);
  g.save(); g.globalAlpha = Math.min(1, p * 2) * fadeOut(e, t); g.translate(e.x, e.y); g.rotate(-0.14); g.scale(k, k);
  font(e.size || 130, 900); const tw = g.measureText(e.str).width, h = (e.size || 130) * 1.3;
  g.lineWidth = 12; g.strokeStyle = e.color || C.green; rr(-tw / 2 - 40, -h / 2, tw + 80, h, 22); g.stroke();
  g.fillStyle = e.color || C.green; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(e.str, 0, 6); g.restore();
};
// Investing app (generic, no brand): recurring deposit row + small rising line
EL.app = function (e, t) {
  const p = ease(prog(t, e.at, 0.45)); if (p <= 0) return; const w = 520, h = 980, x = e.x - w / 2, y = 50 + (1 - p) * 60;
  g.globalAlpha = p * fadeOut(e, t); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50; rr(x, y, w, h, 60); g.fillStyle = '#0E0F12'; g.fill(); shadowOff();
  g.lineWidth = 5; g.strokeStyle = '#34353a'; g.stroke();
  font(30, 600); g.fillStyle = C.dim; g.fillText(e.title || 'Recurring investment', x + 50, y + 130);
  font(84, 800, 'pop'); g.fillStyle = C.white; g.fillText(e.amt || '$415', x + 50, y + 230); font(34, 600); g.fillStyle = C.dim; g.fillText(e.sub || 'every month', x + 50, y + 280);
  const rows = e.rows || [['Into', e.fund || 'S&P 500 index fund'], ['Starts', 'This month'], ['Lasts', '6 years']];
  rows.forEach((r, i) => { const q = ease(prog(t, e.at + 0.5 + 0.35 * i, 0.35)); if (q <= 0) return; const yy = y + 380 + i * 110; g.globalAlpha = q * p * fadeOut(e, t);
    rr(x + 40, yy - 60, w - 80, 90, 22); g.fillStyle = '#1A1B20'; g.fill(); font(30, 600); g.fillStyle = C.dim; g.fillText(r[0], x + 70, yy - 5);
    font(32, 800); g.fillStyle = i === 0 ? C.yellow : C.white; g.textAlign = 'right'; g.fillText(r[1], x + w - 70, yy - 5); g.textAlign = 'left'; });
  const q = ease(prog(t, e.at + 1.6, 0.4)); g.globalAlpha = q * p * fadeOut(e, t);
  rr(x + 40, y + h - 170, w - 80, 100, 50); g.fillStyle = e.btnColor || C.green; g.fill(); font(38, 800); g.fillStyle = C.white; g.textAlign = 'center'; g.fillText(e.btn || 'Confirm', x + w / 2, y + h - 107); g.textAlign = 'left';
  g.globalAlpha = 1;
};
// Car icon (side view), red or white
EL.cars = function (e, t) {
  for (let i = 0; i < e.n; i++) { const q = ease(prog(t, e.at + (e.stagger ?? 0.06) * i, 0.3)); if (q <= 0) continue;
    const c = i % e.cols, r = Math.floor(i / e.cols), x = e.x + c * e.gap, y = e.y + r * e.gapy, s = e.s || 1;
    const red = e.red && i >= e.n - e.red && t >= (e.redAt ?? 0); g.globalAlpha = q * fadeOut(e, t); g.fillStyle = red ? C.red : 'rgba(255,255,255,0.85)';
    g.save(); g.translate(x, y); g.scale(s, s); g.beginPath(); g.moveTo(-60, 10); g.lineTo(-56, -14); g.lineTo(-30, -18); g.lineTo(-14, -40); g.lineTo(26, -40); g.lineTo(44, -18); g.lineTo(60, -12); g.lineTo(62, 10); g.closePath(); g.fill();
    g.fillStyle = '#0A0A0A'; g.beginPath(); g.arc(-34, 12, 14, 0, 7); g.arc(34, 12, 14, 0, 7); g.fill(); g.fillStyle = red ? C.red : 'rgba(255,255,255,0.85)'; g.beginPath(); g.arc(-34, 12, 7, 0, 7); g.fill(); g.beginPath(); g.arc(34, 12, 7, 0, 7); g.fill(); g.restore(); }
  g.globalAlpha = 1;
};

// figure: head and body as separate paths (rr() starts a new path)
EL.figure = function (e, t) {
  const p = ease(prog(t, e.at, 0.4)); if (p <= 0) return; g.globalAlpha = p * fadeOut(e, t);
  const h = e.h, w = h * 0.4, x = e.x - w / 2, y = e.y - h, hr = h * 0.12;
  g.fillStyle = e.color; g.beginPath(); g.arc(e.x, y + hr, hr, 0, 7); g.fill(); rr(x, y + hr * 2.35, w, h - hr * 2.35, w * 0.32); g.fill();
  g.globalAlpha = 1;
};
// glyphs for the car's running costs (later declaration wins)
function glyph(kind, x, y, s) {
  g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = C.white; g.fillStyle = C.white; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round';
  if (kind === 'fuel') { rr(-34, -40, 46, 80, 8); g.stroke(); g.fillRect(-26, -30, 30, 22); g.beginPath(); g.moveTo(12, -20); g.lineTo(30, -6); g.lineTo(30, 26); g.arc(36, 26, 6, Math.PI, 0, true); g.lineTo(42, -16); g.stroke(); }
  else if (kind === 'tire') { g.beginPath(); g.arc(0, 0, 42, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, 18, 0, 7); g.stroke();
    for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; g.beginPath(); g.moveTo(18 * Math.cos(a), 18 * Math.sin(a)); g.lineTo(42 * Math.cos(a), 42 * Math.sin(a)); g.stroke(); } }
  else if (kind === 'down') { g.beginPath(); g.moveTo(-40, -30); g.lineTo(-8, 4); g.lineTo(10, -14); g.lineTo(40, 22); g.stroke(); g.beginPath(); g.moveTo(16, 24); g.lineTo(42, 24); g.lineTo(42, -2); g.stroke(); }
  else if (kind === 'wrench') { g.rotate(-Math.PI / 4); g.lineWidth = 14; g.beginPath(); g.moveTo(0, -18); g.lineTo(0, 40); g.stroke(); g.lineWidth = 7;
    g.beginPath(); g.arc(0, -34, 22, -0.2 * Math.PI, 1.2 * Math.PI); g.stroke(); }
  g.restore();
}

// side view: soft dark edge on the left behind the words (legibility), fades with the thought
const _drawThought = drawThought;
drawThought = function (th, t) {
  if (t < th.t0 || t >= th.t1) return; const a = ease(prog(t, th.t0, 0.25)) * (1 - ease(prog(t, th.t1 - 0.14, 0.14)));
  const gr = g.createLinearGradient(0, 0, 900, 0); gr.addColorStop(0, 'rgba(10,10,10,0.55)'); gr.addColorStop(1, 'rgba(10,10,10,0)');
  g.globalAlpha = a; g.fillStyle = gr; g.fillRect(0, 0, 900, H); g.globalAlpha = 1; _drawThought(th, t);
};

// Balance screen of an investing app: balance, then a growth line that lands on its word
EL.appbal = function (e, t) {
  const p = ease(prog(t, e.at, 0.45)); if (p <= 0) return; const w = 520, h = 980, x = e.x - w / 2, y = 50 + (1 - p) * 60;
  g.globalAlpha = p * fadeOut(e, t); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50; rr(x, y, w, h, 60); g.fillStyle = '#0E0F12'; g.fill(); shadowOff();
  g.lineWidth = 5; g.strokeStyle = '#34353a'; g.stroke();
  font(30, 600); g.fillStyle = C.dim; g.fillText(e.title || 'Your account', x + 50, y + 130);
  font(80, 800, 'pop'); g.fillStyle = C.white; g.fillText(e.bal, x + 50, y + 230);
  font(30, 600); g.fillStyle = C.dim; g.fillText(e.balSub || '', x + 50, y + 280);
  (e.rows || []).forEach((r, i) => { const q = ease(prog(t, r.at ?? e.at + 0.4 + 0.3 * i, 0.35)); if (q <= 0) return; const yy = y + 380 + i * 110; g.globalAlpha = q * p * fadeOut(e, t);
    rr(x + 40, yy - 60, w - 80, 90, 22); g.fillStyle = r.hi ? 'rgba(255,210,31,0.16)' : '#1A1B20'; g.fill(); font(30, 600); g.fillStyle = C.dim; g.fillText(r.k, x + 70, yy - 5);
    font(r.hi ? 40 : 32, 800, r.hi ? 'pop' : undefined); g.fillStyle = r.color || C.white; g.textAlign = 'right'; g.fillText(r.v, x + w - 70, yy - 5); g.textAlign = 'left'; });
  if (e.big) { const q = ease(prog(t, e.big.at, 0.35)); if (q > 0) { g.globalAlpha = q * p * fadeOut(e, t); const k = 0.8 + 0.2 * q;
      g.save(); g.translate(x + w / 2, y + h - 150); g.scale(k, k); font(e.big.size || 96, 900, 'pop'); g.fillStyle = e.big.color || C.yellow; g.textAlign = 'center'; g.fillText(e.big.s, 0, 0); g.restore();
      font(30, 600); g.fillStyle = C.dim; g.textAlign = 'center'; g.fillText(e.big.sub || '', x + w / 2, y + h - 90); g.textAlign = 'left'; } }
  g.globalAlpha = 1;
};
// Vertical bars per year with an optional reference line (e.g. the $6,000 deposit): bars [{label, v, at, color, vlabel}]
EL.vbars = function (e, t) {
  if (t < e.at) return; const n = e.bars.length, bw = e.w / n * 0.62, Y = v => e.y + e.h - e.h * v / e.max;
  g.globalAlpha = ease(prog(t, e.at, 0.4)) * fadeOut(e, t);
  g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(e.x, e.y + e.h, e.w, 3);
  if (e.ref && t >= (e.ref.at ?? e.at)) { const q = ease(prog(t, e.ref.at ?? e.at, 0.6)); g.strokeStyle = e.ref.color || C.red; g.lineWidth = 6; g.setLineDash([22, 14]);
    g.beginPath(); g.moveTo(e.x, Y(e.ref.v)); g.lineTo(e.x + e.w * q, Y(e.ref.v)); g.stroke(); g.setLineDash([]);
    font(34, 800); g.fillStyle = e.ref.color || C.red; g.textAlign = 'right'; g.fillText(e.ref.label, e.x + e.w, Y(e.ref.v) - 22); g.textAlign = 'left'; }
  e.bars.forEach((b, i) => { if (t < b.at) return; const q = easeIO(prog(t, b.at, 0.6)); const cx = e.x + e.w * (i + 0.5) / n, bh = (e.y + e.h - Y(b.v)) * q;
    rr(cx - bw / 2, e.y + e.h - bh, bw, Math.max(bh, 2), Math.min(16, bw / 4)); g.fillStyle = b.color || C.green; g.fill();
    font(30, 600); g.fillStyle = C.dim; g.textAlign = 'center'; g.fillText(b.label, cx, e.y + e.h + 46);
    if (q > 0.6) { font(b.vsize || 40, 800, 'pop'); g.fillStyle = b.vcolor || C.white; g.fillText(b.vlabel, cx, e.y + e.h - bh - 20); }
    g.textAlign = 'left'; });
  g.globalAlpha = 1;
};
// Calendar pages: years flip by quickly, the last one stops (gold)
EL.calflip = function (e, t) {
  const p = ease(prog(t, e.at, 0.35)); if (p <= 0) return; const w = 520, h = 560, x = e.x - w / 2, y = e.y - h / 2;
  const k = Math.min(e.labels.length - 1, Math.floor(Math.max(0, t - e.at) / (e.step || 0.22))); const last = k === e.labels.length - 1;
  g.globalAlpha = p * fadeOut(e, t); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50; rr(x, y, w, h, 34); g.fillStyle = '#F7F5F0'; g.fill(); shadowOff();
  rr(x, y, w, 150, 34); g.fillStyle = last ? C.yellow : C.red; g.fill(); g.fillRect(x, y + 110, w, 40);
  g.fillStyle = '#1B1B1E'; for (const dx of [130, w - 130]) { rr(x + dx - 14, y - 34, 28, 80, 14); g.fill(); }
  font(48, 800); g.fillStyle = last ? C.black : C.white; g.textAlign = 'center'; g.fillText('YEAR', x + w / 2, y + 96);
  font(250, 900, 'pop'); g.fillStyle = last ? C.black : '#111111'; g.fillText(e.labels[k], x + w / 2, y + 430); g.textAlign = 'left'; g.globalAlpha = 1;
};
// One horizontal bar split into two parts that grow on their words: segs [{v, color, label, sub, at}]
EL.split = function (e, t) {
  if (t < e.at) return; const tot = e.total || e.segs.reduce((a, s) => a + s.v, 0); let x = e.x; g.globalAlpha = ease(prog(t, e.at, 0.4)) * fadeOut(e, t);
  rr(e.x, e.y, e.w, e.h, 20); g.fillStyle = C.faint; g.fill();
  for (const s of e.segs) { const w = e.w * s.v / tot, q = easeIO(prog(t, s.at, 0.7)); if (t >= s.at) { rr(x + 3, e.y, Math.max(2, (w - 6) * q), e.h, 18); g.fillStyle = s.color; g.fill();
      if (q > 0.6) { font(e.fs || 64, 900, 'pop'); g.textAlign = 'center'; g.fillStyle = s.tcolor || C.white; g.fillText(s.label, x + w / 2, e.y + e.h / 2 + 22);
        font(34, 700); g.fillStyle = 'rgba(255,255,255,0.8)'; g.fillText(s.sub || '', x + w / 2, e.y + e.h + 56); g.textAlign = 'left'; } }
    x += w; }
  g.globalAlpha = 1;
};

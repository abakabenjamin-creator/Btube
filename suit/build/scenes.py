"""All graphics + the stock / camera timeline for 'Suit' (MAIN MONK DNA, Monk 1 visual model).
-> build/scenes.json (engine), build/broll.json (base cut), build/sound.json (mix).
Every element is anchored to the spoken word (edl.json word times).
- Voiceover: literal stock (~2 s a clip), real people on photo cards with glass name pills, numbers as animated cards,
  sums on the phone calculator, quoted studies as real source scrolls. Framework MEASURE / STITCH / WEAR, 1-3 / 3.
- Front: clean; punch-ins on short punch lines; two data callouts beside him; close = one long take.
- Side: words fly from his mouth (he faces left, so the words sit in front of him on the left)."""
import json, re, bisect
ROOT = '/home/user/Btube/suit'
E = json.load(open(f'{ROOT}/build/edl.json')); P = {p['n']: p for p in E['pieces']}
PLAN = json.load(open(f'{ROOT}/build/vo_plan.json'))
V = [p['n'] for p in E['pieces'] if p['view'] == 'V']; assert len(V) == len(PLAN) == 74
for i, n in enumerate(V): assert PLAN[i]['text'][:20] == P[n]['text'][:20], (i, n)
POP = 'pop'; DIM = 'rgba(255,255,255,0.62)'; RED, GOLD, GREEN, WHITE = '#D3161C', '#FFD21F', '#0B7A3B', '#FFFFFF'
GREENL = '#19A55A'   # green text on black (brand green is too dark to read as text; bars keep #0B7A3B)
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def a0(n): return P[n]['start']
def lend(n): return P[n]['end']
def nxt(n): return P[n + 1]['start'] if n + 1 in P else lend(n) + 1.5
def wt(n, word, nth=1, end=False):
    k = 0
    for w in P[n]['words']:
        if norm(w['w']) == norm(word) or norm(w['w']).startswith(norm(word)) and len(norm(word)) >= 4:
            k += 1
            if k == nth: return w['e'] if end else w['t']
    raise KeyError((n, word, nth))

cards, broll, overlays, sfx, SLIDES = [], [], [], [], []
def T(s, at, x, y, size=58, align='center', weight=700, **k): return dict(type='text', str=s, at=round(at, 2), x=x, y=y, size=size, align=align, weight=weight, **k)
def PARA(s, at, x, y, size=80, maxw=1400, **k): return dict(type='para', str=s, at=round(at, 2), x=x, y=y, size=size, maxw=maxw, fam=POP, weight=700, **k)
def NUM(at, to, x, y, size=150, **k): return dict(type='num', at=round(at, 2), to=to, x=x, y=y, size=size, fam=POP, **k)
def SRC(s, at): return T(s, at, 960, 1030, 26, weight=500, color='rgba(255,255,255,0.6)')
def card(els, a, b, kind='full', side=None, slide=False):
    c = dict(t0=round(a, 2), t1=round(b, 2), els=els, kind=kind)
    if side: c['side'] = side
    if slide: SLIDES.append((round(a - 0.45, 2), round(a, 2), round(b, 2)))
    cards.append(c); return c
def vcard(i, els, j=None, kind='full'):   # card over voiceover line(s) i..j; leaves exactly as the next speaker starts
    n0, n1 = V[i], V[j if j is not None else i]
    return card(els, a0(n0) - 0.1, nxt(n1), kind)
def roll(a, b, cid, over=False): broll.append(dict(t0=round(a, 2), t1=round(b, 2), id=cid, **({'over': True} if over else {})))
def rolls(i, ids, cuts=()):   # stock over voiceover line i, split at word cues (or evenly)
    n = V[i]; a, b = a0(n) - 0.1, nxt(n)
    pts = [a] + [wt(n, *c) if isinstance(c, tuple) else wt(n, c) for c in cuts] if cuts else [a + (b - a) * k / len(ids) for k in range(len(ids))]
    pts = list(pts) + [b]
    for k, cid in enumerate(ids): roll(pts[k] - (0.08 if k else 0), pts[k + 1], cid)
def calc(x, y, steps, at, scale=1.0, res_color=None):
    seq, cur, expr, acc, op = [], '', '', None, None
    ev = lambda a, o, b: a * b if o == '×' else a / b if o == '÷' else a + b if o == '+' else a - b
    fmt = lambda v: f'{v:,.2f}'.rstrip('0').rstrip('.')
    for t, k in steps:
        if k.isdigit(): cur += k; disp = f'{int(cur):,}'
        elif k in '×÷+−':
            v = float(cur) if cur else acc; acc = ev(acc, op, v) if (acc is not None and op and cur) else v
            op = k; expr = f'{fmt(acc)} {k}'; cur = ''; disp = fmt(acc)
        elif k == '=':
            v = float(cur) if cur else acc; expr += f' {fmt(v)} ='; acc = ev(acc, op, v); disp = fmt(acc); cur = ''; op = None
        seq.append([round(t, 2), k, disp, expr])
    return dict(type='calc', at=round(at, 2), x=x, y=y, sc=scale, seq=seq, rescolor=res_color)
def typed(s, a, b): n = len(s); return [(a + (b - a) * k / max(1, n - 1), c) for k, c in enumerate(s)]
def namepill(a, b, name, role=None, color=GOLD, x=90, y=980):
    overlays.append(dict(t0=round(a, 2), t1=round(b, 2), els=[dict(type='namepill', at=round(a + 0.25, 2), x=x, y=y, name=name, role=role, color=color)]))

# ================= HOOK =================
rolls(0, [608, 18305], ['million'])
n = V[0]; a = wt(n, 'stop')
overlays.append(dict(t0=round(a0(n) - 0.1, 2), t1=round(nxt(n), 2), els=[
    dict(type='rect', at=a0(n) - 0.1, x=0, y=0, w=1920, h=1080, color='rgba(8,8,8,0.42)', r=0, dur=0.3),
    T('Stop chasing the *$1,000,000* goal', a, 960, 560, 70, weight=800, words=True, span=1.6)]))
rolls(1, [12524]); rolls(2, [11812])
# 3: two suits — somebody else's size vs yours
n = V[3]; vcard(3, [dict(type='figure', at=a0(n), x=760, y=780, h=600, color='rgba(255,255,255,0.22)'),
                   dict(type='text', str='6′4″', at=wt(n, 'six'), x=760, y=860, size=52, weight=800, color=RED, fam=POP),
                   dict(type='figure', at=a0(n) + 0.3, x=1180, y=780, h=430, color=GOLD, outline=True),
                   T('Your size', a0(n) + 0.5, 1180, 860, 52, weight=800, color=GOLD)])
rolls(4, [151]); rolls(5, [45977])
# 6/7: the number
n = V[6]; vcard(6, [T('The most important number in your goal', a0(n), 960, 330, 48, weight=600, color=DIM),
                   T('$1,000,000', a0(n) + 0.2, 960, 600, 190, weight=800, fam=POP, strike=wt(n, 'not'))])
sfx.append(('thud', wt(n, 'not')))
n = V[7]; vcard(7, [T('What $1,000,000 buys in 25 years', a0(n), 960, 330, 50, weight=700, color=DIM),
                   NUM(wt(n, 'four'), 478000, 960, 610, 200, **{'from': 1000000}, fmt='money', color=GOLD, dur=1.5),
                   T('if prices rise about 3% a year', a0(n) + 0.6, 960, 760, 44, weight=600, color=DIM)])
sfx.append(('tick', wt(n, 'four'))); REVEALS = [wt(n, 'four')]
rolls(8, [31969, 34180], ['three']); rolls(9, [4801, 50771], ['million'])
# 10: the real source
RC = f'file://{ROOT}/assets/receipts/'
def receipt(i, name, label, dur):
    n = V[i]; vcard(i, [dict(type='photo', scroll=True, src=RC + name + '.png', zsrc=RC + name + '_z.png', at=round(a0(n), 2), dur=dur, w=1920, h=1080),
                        T(label, a0(n) + 0.2, 960, 1032, 30, weight=700)], kind='receipt')
receipt(10, 'scf', 'Federal Reserve · Survey of Consumer Finances 2022', lend(V[10]) - a0(V[10]))
# 11: half have less than $45,000
n = V[11]; vcard(11, [dict(type='squares', at=a0(n), n=100, cols=10, size=44, gap=14, x=230, y=250, upto=50, color=RED, dur=1.2),
                     T('Half of families aged 55–64', a0(n) + 0.2, 960, 380, 50, align='left', weight=700),
                     T('have less than', wt(n, 'less'), 960, 480, 50, align='left', weight=600, color=DIM),
                     NUM(wt(n, 'forty'), 45000, 960, 640, 150, fmt='money', color=GOLD, align='left', dur=1.0),
                     T('in retirement accounts', wt(n, 'retirement'), 960, 730, 50, align='left', weight=700),
                     SRC('Source: Federal Reserve, Survey of Consumer Finances 2022 (families 55–64)', a0(n) + 0.4)])
rolls(12, [23124, 45953, 26253], ['shift', 'go'])
# ================= SIMON & SOLOMON =================
def cc(name, color, x, at, lines=()): return dict(type='charcard', at=round(at, 2), name=name, color=color, x=x, y=520, w=620, h=500, lines=list(lines))
n = V[13]; vcard(13, [cc('Simon', RED, 600, wt(n, 'Simon')), cc('Solomon', GREEN, 1320, wt(n, 'Solomon'))])
sfx += [('whoosh', wt(n, 'Simon')), ('whoosh', wt(n, 'Solomon'))]
rolls(14, [45848, 4705], [('both', 2)])
n = V[15]; L = lambda: [dict(s='Age 33', at=a0(n), dy=230, size=46), dict(s='Starts from $0', at=a0(n) + 0.3, dy=310, size=46, color=DIM)]
vcard(15, [cc('Simon', RED, 600, a0(n) - 0.1, L()), cc('Solomon', GREEN, 1320, a0(n) - 0.1, L()),
           dict(type='goldtag', at=wt(n, 'twelve'), str='$1,200 a month', x=960, y=880, size=56)])
rolls(16, [24063]); namepill(a0(V[16]) - 0.1, nxt(V[16]), 'Simon', 'takes overtime', RED)
rolls(17, [47585]); namepill(a0(V[17]) - 0.1, nxt(V[17]), 'Solomon', 'cleans cars', GREEN)
n = V[18]; k = [(wt(n, 'Three'), '3'), (wt(n, 'cars') + 0.1, '×')] + typed('100', wt(n, 'hundred'), wt(n, 'dollars')) + \
            [(wt(n, 'car'), '×'), (wt(n, 'so'), '4'), (wt(n, 'twelve'), '=')]
vcard(18, [calc(1240, 540, k, a0(n) - 0.05, 0.95, GOLD),
           T('3 cars', wt(n, 'Three'), 300, 380, 64, align='left', weight=800),
           T('× $100 a car', wt(n, 'hundred'), 300, 480, 64, align='left', weight=800),
           T('× 4 Saturdays', wt(n, 'so'), 300, 580, 64, align='left', weight=800),
           T('a month', wt(n, 'twelve'), 300, 700, 48, align='left', weight=600, color=DIM)])
sfx += [('tap', s[0]) for s in k]
n = V[19]; vcard(19, [T('Solomon', a0(n), 960, 300, 56, weight=800, color=GREENL),
                     dict(type='bars', x=360, y=500, w=1200, h=70, gap=200, max=1200, rows=[dict(label='Car money each month', at=a0(n), valueStr='',
                          segs=[dict(v=900, color=GREEN), dict(v=300, color=RED)])]),
                     T('soap · gas · taxes', a0(n) + 0.4, 1460, 640, 38, weight=700, color=RED),
                     dict(type='goldtag', at=wt(n, 'nine'), str='$900 kept', x=960, y=760, size=56)])
rolls(20, [15146, 4915], ['cancels'])
n = V[21]; vcard(21, [T('Simon', a0(n), 960, 260, 56, weight=800, color=RED),
                     dict(type='span', at=a0(n), x=260, y=420, w=1400, h=90, a0=33, a1=67, ticks=[33, 40, 58, 67],
                          bars=[dict(**{'from': 33}, to=58, color=RED, at=wt(n, 'twenty'), dur=1.6, label='25 years of overtime', lalign='in')]),
                     NUM(wt(n, 'gets'), 1000000, 960, 780, 120, fmt='money', color=GOLD, dur=0.6)])
n = V[22]; vcard(22, [T('Solomon', a0(n), 960, 260, 56, weight=800, color=GREENL),
                     dict(type='span', at=a0(n), x=260, y=420, w=1400, h=90, a0=33, a1=67, ticks=[33, 40, 58, 67],
                          bars=[dict(**{'from': 33}, to=40, color=GREEN, at=wt(n, 'seven'), dur=0.9, label='7 years'),
                                dict(**{'from': 40}, to=67, color='rgba(255,255,255,0.45)', at=wt(n, 'stops'), dur=1.0, dash=True)]),
                     T('then he stops', wt(n, 'stops'), 960, 760, 64, weight=800)])
# 23: Solomon's money keeps growing by itself to 67 (illustration: $1,200/mo for 7 yrs, then ~4.5% a year after inflation)
ys, v = [], 0.0
for yr in range(35):
    ys.append(v); v = v * 1.045 + (14400 if yr < 7 else 0)
ys = [y * 375000 / ys[-1] for y in ys]
n = V[23]; vcard(23, [T("Solomon's money, left alone", a0(n), 960, 150, 50, weight=700, color=DIM),
                     dict(type='chart', at=a0(n) + 0.1, dur=max(2.5, wt(n, 'three') - a0(n)), x=300, y=230, w=1320, h=620, years=34, max=420000,
                          grid=[100000, 200000, 300000, 400000], xticks=[[0, 'Age 33'], [7, '40'], [34, '67']],
                          series=[dict(ys=ys, color=GREEN, lcolor=GOLD, lsize=60, label=True, lalign='right', ldy=-30)]),
                     SRC("In today's money. Illustration: about 4.5% a year after inflation. Not a promise.", a0(n) + 0.5)])
rolls(24, [39841, 39854], ['twenty'])
rolls(25, [11699])
n = V[26]; vcard(26, [T('Your cloth', a0(n), 300, 280, 60, align='left', weight=800, color=DIM),
                     dict(type='rows', x=300, y=440, w=1320, gap=150, size=62, rule=True, rows=[
                         dict(s="What you've saved", at=wt(n, 'saved')), dict(s='What you add every month', at=wt(n, 'add')),
                         dict(s='What you owe', at=wt(n, 'owe'), tcolor=RED)])])
# ================= FRAMEWORK =================
WORDS3 = ['MEASURE', 'STITCH', 'WEAR']
def three(i, cues, lit_last=True):
    n = V[i]; els = []
    for k, w in enumerate(WORDS3):
        x = 560 + 400 * k
        els.append(dict(type='pill', at=round(a0(n), 2), str=w, x=x, y=540, size=50, weight=800, w=340, tint=None, font=None))
        if k < len(cues):
            t = cues[k]; un = cues[k + 1] if k + 1 < len(cues) else None
            els.append(dict(type='pill', at=round(t, 2), str=w, x=x, y=540, size=50, weight=800, w=340, tint=RED, **({'until': round(un, 2)} if un else {})))
            sfx.append(('tick', t))
    vcard(i, els)
three(27, [wt(V[27], 'measure'), wt(V[27], 'stitch'), wt(V[27], 'wear')])
SUB = ['How much you *really* need', 'The hard work', 'The life you live the *whole* time']
OBJ = f'file://{ROOT}/assets/objects/'
OBJS = [('measure.jpg', 0), ('stitch.jpg', 0), ('wear.jpg', 0)]   # Monk 1: one soft-3D object per framework part, slow push-in
def objbg(src, at, x0=0, dur=6):
    return dict(type='photo', src=OBJ + src, at=round(at, 2), x=x0, y=0, w=1920 - x0, h=1080, fx=0.5, fy=0.5, dur=dur, **({'fade': 'left'} if x0 else {}))
def framework(i, k):
    n = V[i]; a = a0(n); src, x0 = OBJS[k]
    vcard(i, [objbg(src, a - 0.1, x0), T(f'{k + 1} / 3', a, 200, 330, 40, align='left', weight=600, color=DIM),
              dict(type='marks', at=round(a, 2), x=270, y=410, n=3, active=k + 1),
              T(WORDS3[k], a + 0.05, 190, 620, 170, align='left', weight=800, fam=POP),
              PARA(SUB[k], a + 0.05, 200, 760, 52, 760, color=DIM, left=True)])
    sfx.append(('whoosh', a))
framework(28, 0)
rolls(29, [4764, 18297], ['costs'])
n = V[30]; vcard(30, [T('One year, when you’re older', a0(n), 360, 400, 50, align='left', weight=700),
                     dict(type='bars', x=360, y=500, w=1200, h=90, gap=200, max=100, rows=[dict(label='', at=a0(n), valueStr='', dur=0.6,
                          segs=[dict(v=62, color=GREEN), dict(v=38, color=RED)])]),
                     T('Social Security', wt(n, 'Social'), 360 + 372, 660, 44, weight=800, color=GREENL),
                     T('the gap', wt(n, 'cover'), 360 + 1200 - 228, 660, 48, weight=800, color=RED)])
n = V[31]; vcard(31, [objbg('hourglass.jpg', a0(n) - 0.1), T('the gap', a0(n), 330, 600, 110, weight=800, color=RED, fam=POP),
                     T('× 25', wt(n, 'multiply'), 740, 600, 130, weight=800, color=GOLD, fam=POP)])
n = V[32]; k = typed('15000', a0(n) - 0.05, a0(n) + 0.55) + [(a0(n) + 0.7, '×')] + typed('25', a0(n) + 0.85, a0(n) + 1.05) + [(wt(n, 'three'), '=')]
vcard(32, [calc(1260, 540, k, a0(n) - 0.15, 0.95, GOLD), T('Short $15,000 a year', a0(n), 300, 470, 60, align='left', weight=800),
           T('× 25', a0(n) + 0.7, 300, 570, 60, align='left', weight=800), T('= your number', wt(n, 'three'), 300, 680, 60, align='left', weight=800, color=DIM)])
sfx += [('tap', s[0]) for s in k]; REVEALS.append(wt(n, 'three'))
n0 = V[33]; rows, bars = [], []
for k, (i, age, frac, lab) in enumerate([(33, 'thirty', 0.25, '¼'), (34, 'forty', 1 / 3, '⅓+'), (35, 'fifty', 0.5, '½')]):
    t = wt(V[i], age); y = 450 + 150 * k
    rows.append(dict(s=f'Age {age.capitalize() and {"thirty": 30, "forty": 40, "fifty": 50}[age]}', at=t, v=lab, vcolor=GOLD if k == 2 else WHITE))
    bars.append(dict(type='rect', at=round(t + 0.1, 2), x=760, y=y - 46, w=620 * frac, h=56, color=GREEN, grow='x', dur=0.6, r=10))
    bars.append(dict(type='rect', at=round(t, 2), x=760, y=y - 46, w=620, h=56, color='rgba(255,255,255,0.12)', r=10, dur=0.2))
vcard(33, [T("Of your number, you need today", a0(n0), 960, 290, 52, weight=700, color=DIM),
           dict(type='rows', x=360, y=450, w=1200, gap=150, size=62, rows=rows)] + bars, j=35)
framework(36, 1)
# ================= STITCH: Ronald Read, Buffett =================
PH = f'file://{ROOT}/assets/people/'
# real people named on screen: their photo covers the FULL screen (slow push-in), name + facts bottom-left over a soft shade
def person(src, fy, credit, at, dur=8): return [dict(type='photo', fit='full', cx=1320, src=PH + src, at=round(at, 2), x=0, y=0, w=1920, h=1080, dur=dur, credit=credit),
                                              dict(type='shade', at=round(at, 2))]
def fact(s, at, y, size=50, color=None, weight=800): return T(s, at, 110, y, size, align='left', weight=weight, shadow=True, **({'color': color} if color else {}))
RRC = 'Photo: estate of Ronald Read / AP'
n = V[37]; ta, tb = a0(n) - 0.1, wt(n, 'pumped') - 0.08      # the real man, full screen, as his name is said
card(person('ronald_read_4x.jpg', 0.40, RRC, ta) +
     [dict(type='namepill', at=round(wt(n, 'Ronald') - 0.1, 2), x=90, y=900, name='Ronald Read', role='Brattleboro, Vermont', color=GOLD)], ta, tb)
roll(tb, wt(n, 'fixed') - 0.08, 31961); roll(wt(n, 'fixed') - 0.08, nxt(n), 4716)
n = V[38]; card(person('ronald_read_4x.jpg', 0.40, RRC, a0(n) - 0.1) +
     [fact('Gas station attendant', a0(n), 650, 48, 'rgba(255,255,255,0.75)', 700),
      fact('Part-time janitor, JCPenney', wt(n, 'janitor') - 0.1, 740, 56, GOLD),
      dict(type='namepill', at=round(a0(n), 2), x=90, y=900, name='Ronald Read', role='Brattleboro, Vermont', color=GOLD)], a0(n) - 0.1, nxt(n))
n = V[39]; vcard(39, person('buffett_2015.jpg', 0.2, 'Photo: U.S. International Trade Administration (public domain)', a0(n)) +
                    [fact('First stock at 11', wt(n, 'eleven'), 650, 60),
                     fact('Most famous investor in the world', wt(V[40], 'famous'), 740, 46, 'rgba(255,255,255,0.8)', 700),
                     dict(type='namepill', at=round(a0(n) + 0.3, 2), x=90, y=900, name='Warren Buffett', role='Investor', color=GOLD)], j=40)
n = V[41]; vcard(41, [dict(type='bars', x=360, y=430, w=1200, h=80, gap=230, max=12, rows=[
                         dict(label='$1,200 a month', at=a0(n) - 0.1, valueStr='7 years', segs=[dict(v=7, color=GREEN)]),
                         dict(label='$600 a month', at=wt(n, 'six'), valueStr='12 years', vcolor=GOLD, segs=[dict(v=12, color=GOLD)], dur=1.4)]),
                     T('Slower, but it still ends.', wt(n, 'twelve'), 960, 900, 48, weight=700, color=DIM)])
rolls(42, [14776, 28723], ['earn']); rolls(43, [45755, 47555, 34239], ['cooking', 'sewing'])
iy = [0, .03, .02, .06, .05, .09, .08, .12, .14, .13, .17, .2, .19, .23, .26, .25, .3, .33, .32, .36, .4]
n = V[44]; vcard(44, [T('Index fund', a0(n), 960, 250, 110, weight=800, fam=POP),
                     dict(type='chart', at=a0(n) + 0.1, dur=2.5, x=360, y=340, w=1200, h=420, years=20, max=0.45, grid=[], xticks=[],
                          series=[dict(ys=iy, color=GREEN, label=False)]),
                     T('Something *boring*', wt(n, 'boring'), 960, 880, 64, weight=800)])
n0, n1, n2 = V[45], V[46], V[47]
vcard(45, [T('His first stock · age 11', a0(n0), 960, 140, 48, weight=700, color=DIM),
           dict(type='tline', at=round(a0(n0), 2), x=300, y=230, w=1320, h=640, min=0, max=215, grid=[100, 150, 200], pts=[
               dict(t=wt(n0, 'thirty'), v=38, label='$38'), dict(t=wt(n1, 'dropped'), v=27, color=RED, label='$27', lcolor=RED, below=True),
               dict(t=wt(n1, 'forty'), v=40, label='SOLD $40', lsize=40), dict(t=wt(n2, 'two'), v=200, color=GREENL, fill=RED, label='$200', lcolor=GOLD)]),
           T('+$2', wt(n1, 'two'), 900, 520, 44, weight=800, color=GREENL)], j=47)
sfx += [('thud', wt(n1, 'dropped')), ('tick', wt(n2, 'two'))]
rolls(48, [45707, 14669], ['every'])
receipt(49, 'bo', 'Barber & Odean, “Trading Is Hazardous to Your Wealth,” Journal of Finance (2000)', lend(V[49]) - a0(V[49]))
n = V[50]; vcard(50, [dict(type='bars', x=360, y=430, w=1200, h=90, gap=240, max=20, rows=[
                         dict(label='Traded the most', at=wt(n, 'traded'), valueStr='11.4% a year', vcolor=RED, segs=[dict(v=11.4, color=RED)]),
                         dict(label='The market', at=wt(n, 'market'), valueStr='17.9% a year', vcolor=GOLD, segs=[dict(v=17.9, color=GREEN)])]),
                     SRC('Source: Barber & Odean (2000), 66,465 households, 1991–1996, net returns', a0(n) + 0.3)])
rolls(51, [13945]); rolls(52, [9607, 47016], ['some']); rolls(53, [11810, 11446], ['measured'])
framework(54, 2)
# ================= WEAR: Sagmeister =================
n = V[55]; vcard(55, person('sagmeister_2025.jpg', 0.22, 'Photo: Cmichel67 / Wikimedia Commons, CC BY-SA 4.0', a0(n)) +
                    [dict(type='namepill', at=round(a0(n) + 0.3, 2), x=90, y=900, name='Stefan Sagmeister', role='Designer, New York', color=GOLD)])
n = V[56]; yrs = [(6, 7), (13, 14), (20, 21), (27, 28)]
vcard(56, [T('Every 7 years, a year off', a0(n), 960, 300, 60, weight=800),
           dict(type='span', at=round(a0(n), 2), x=260, y=480, w=1400, h=90, a0=0, a1=28, ticks=[0, 7, 14, 21, 28],
                bars=[dict(**{'from': a}, to=a + 6, color='rgba(255,255,255,0.22)', at=round(wt(n, 'seven') + 0.2 * k, 2), dur=0.5) for k, a in enumerate([0, 7, 14, 21])] +
                     [dict(**{'from': a}, to=b, color=GOLD, at=round(wt(n, 'closes') + 0.25 * k, 2), dur=0.4) for k, (a, b) in enumerate(yrs)]),
           T('studio closed for a year', wt(n, 'whole'), 960, 740, 48, weight=700, color=GOLD)])
n = V[57]; vcard(57, [T('How most of us live', a0(n), 960, 330, 52, weight=700, color=DIM),
                     dict(type='lifebar', at=round(a0(n), 2), x=210, y=470, w=1500, h=120, segs=[
                         dict(v=25, label='Learning', color='rgba(255,255,255,0.25)', at=wt(n, 'learning') - 0.3),
                         dict(v=40, label='Working', color=RED, at=wt(n, 'working') - 0.3),
                         dict(v=15, label='Retired', color=GREEN, at=wt(n, 'retired') - 0.3)])])
rolls(58, [13326, 29983], ['fed']); rolls(59, [26121]); rolls(60, [23050])
n = V[61]; vcard(61, [cc('Solomon', GREEN, 960, a0(n) - 0.1, [dict(s='Stopped saving at 40', at=wt(n, 'stopped'), dy=230, size=48),
                     dict(s='$1,200 a month', at=wt(n, 'twelve'), dy=320, size=60, color=GOLD, fam=POP),
                     dict(s='back in his pocket', at=wt(n, 'came'), dy=400, size=46, color=DIM)])])
rolls(62, [23524, 18302], ['keep']); rolls(63, [47899, 22738], [('couple', 2)])
three(64, [wt(V[64], 'measuring'), wt(V[64], 'stitching')])
rolls(65, [46977, 31410], ['goes']); rolls(66, [13270, 24970, 23075], ['field', 'light'])
# ================= WHEN YOU JUST HAVE BILLS: three things =================
ITEMS = ['Cut one', 'Count once', 'Put it down for the night']
def listcard(i, k):
    n = V[i]; rows = []
    for j in range(k + 1):
        cur = j == k
        rows.append(dict(s=ITEMS[j], at=round(a0(n) + (0.1 if cur else -0.2), 2), tcolor=GOLD if cur else 'rgba(255,255,255,0.5)', color=RED if cur else 'rgba(255,255,255,0.2)',
                         ncolor=WHITE))
    vcard(i, [T('When you just have bills', a0(n), 300, 300, 52, align='left', weight=700, color=DIM),
              dict(type='rows', x=300, y=470, w=1300, gap=150, size=66, num=True, rows=rows)])
    sfx.append(('tick', a0(n) + 0.1))
listcard(67, 0); rolls(68, [52079]); listcard(69, 1)
n = V[70]; vcard(70, [dict(type='pill', at=round(wt(n, 'came'), 2), str='Came in', x=520, y=540, size=52, weight=800, w=420, tint=None),
                     dict(type='pill', at=round(wt(n, 'went'), 2), str='Went out', x=960, y=540, size=52, weight=800, w=420, tint=None),
                     dict(type='goldtag', at=wt(n, 'enjoy'), str='Enjoyed', x=1400, y=540, size=56)])
listcard(71, 2); rolls(72, [48151])
# ================= CLOSE =================
n = V[73]; vcard(73, [T('25 years × 52 Saturdays', a0(n), 960, 260, 56, weight=700, color=DIM),
                     dict(type='squares', at=round(a0(n) + 0.2, 2), n=1300, cols=65, size=11, gap=3, x=505, y=330, color=WHITE, dur=max(1.5, wt(V[73], 'thirteen') - a0(n))),
                     NUM(wt(n, 'thirteen'), 1300, 960, 800, 140, color=GOLD, dur=0.8), T('Saturdays', wt(n, 'Saturdays'), 960, 890, 56, weight=800)])

# ================= FRONT: data callouts beside him (he slides left) =================
n = 94; card([T('Ronald Read, when he died', a0(n), 1430, 420, 44, weight=700, color=DIM),
              NUM(wt(n, 'eight') - 0.1, 8000000, 1430, 560, 120, fmt='money', color=GOLD, dur=0.55),
              T('pumped gas · janitor', wt(n, 'dollars'), 1430, 650, 40, weight=700)], a0(n) + 0.05, lend(n) + 0.2, side='r', slide=True)
n = 80; card([T('Short every year', a0(n), 1430, 440, 46, weight=700, color=DIM),
              NUM(wt(n, 'fifteen'), 15000, 1430, 580, 130, fmt='money', color=RED, dur=0.6)], a0(n) + 0.05, lend(n) + 0.1, side='r', slide=True)
# disclaimer tag (still, high) while he says it
n = 184; D0 = a0(n)
overlays.append(dict(t0=round(D0, 2), t1=round(lend(n), 2), panel=[90, 120, 640, 74], els=[T('Education only, not financial advice', D0 + 0.1, 120, 168, 32, align='left', weight=700)]))
# comment bubble beside his head at the close
n = 193; a = wt(n, 'tell')
overlays.append(dict(t0=round(a, 2), t1=round(lend(194) - 0.2, 2), els=[dict(type='bubble', at=round(a, 2), x=1240, y=280, w=580, str='What would you do with six months?')]))

# ================= card entrances: never the same twice in a row =================
ENT = ['zoom', 'slide', 'rise', 'wipe', 'flip', 'fade']; k = 0
cards.sort(key=lambda c: c['t0'])
for c in cards:
    if c['kind'] == 'receipt': c['enter'] = 'fade'; continue
    c['enter'] = ENT[k % len(ENT)]; k += 1
CARDW = [(c['t0'], c['t1']) for c in cards]

# ================= stock: clean up =================
ids = [x['id'] for x in broll]; dup = {i for i in ids if ids.count(i) > 1}; assert not dup, dup
broll.sort(key=lambda x: x['t0'])
for x, y in zip(broll, broll[1:]):
    if y['t0'] < x['t1']: x['t1'] = y['t0']
broll = [x for x in broll if x['t1'] - x['t0'] > 0.3]

# ================= side view: pushed in a touch, words fly from his mouth into the space in front of him (left) =================
MOUTH = json.load(open(f'{ROOT}/build/mouth.json')); MT = [m[0] for m in MOUTH]
PUSH = dict(s=1.18, cx=80, cy=300, dur=0.5); PUSH['ox'] = round((PUSH['s'] - 1) * PUSH['cx']); PUSH['oy'] = round((PUSH['s'] - 1) * PUSH['cy'])
def mouth(src_t):
    m = MOUTH[min(len(MOUTH) - 1, max(0, bisect.bisect_left(MT, src_t)))]
    return m[1] * PUSH['s'] - PUSH['ox'], m[2] * PUSH['s'] - PUSH['oy'], m[3] * PUSH['s'] - PUSH['ox']
KEY = {norm(w) for w in 'million measured size enough number chasing everybody start stop overtime cars nothing forgive research busy sleeve size waist plastic retirement quit season bills shoes perfect three same number six'.split()}
STOP = set('thats whats were youre theyre hes shes its theres ive youve weve youll ill dont doesnt didnt cant wont isnt arent im id lets heres maybe because thought there where would could about really then a an the and or but so to of in on at for is it its i im you your me my we he she they this that be was are do did not no if with just like'.split())
def keyword(ws):
    c = [w for w in ws if norm(w['w']) in KEY] or [w for w in ws if re.search(r'\d|hundred|thousand|million|dollar', w['w'], re.I)] or \
        sorted([w for w in ws if norm(w['w']) not in STOP], key=lambda w: -len(norm(w['w'])))[:1]
    return c[0] if c else None
def thoughts_of(words):
    out, cur = [], []
    for k, w in enumerate(words):
        cur.append(w); nx = words[k + 1] if k + 1 < len(words) else None
        end = re.search(r'[.?!]$', w['w']) or (re.search(r'[,;:]$', w['w']) and len(cur) >= 3) or len(cur) >= 6
        if nx and nx['t'] - w['e'] > 0.6: end = True
        if end or not nx: out.append(cur); cur = []
    res = []
    for th in out:
        if res and len(res[-1]) < 3 and th[0]['t'] - res[-1][-1]['e'] < 0.35 and len(res[-1]) + len(th) <= 6 and not re.search(r'[.?!]$', res[-1][-1]['w']): res[-1] += th
        else: res.append(th)
    return res
thoughts = []; PUSHES = []
for n, p in P.items():
    if p['view'] != 'S': continue
    off = p['src_in'] - p['start']; words = p['words']; PUSHES.append(dict(t0=round(p['start'], 2), t1=round(p['end'], 2)))
    fxmin = min(mouth(w['t'] + off)[2] for w in words); ry0 = sorted(mouth(w['t'] + off)[1] for w in words)[len(words) // 2]
    ths = thoughts_of(words)
    for k, th in enumerate(ths):
        nt = ths[k + 1][0]['t'] if k + 1 < len(ths) else None
        end = min(th[-1]['e'] + 1.2, nt - 0.06 if nt else 1e9, p['end'] + 0.3)
        kw = keyword(th)
        thoughts.append(dict(t0=round(th[0]['t'], 2), t1=round(end, 2), x0=110, maxw=round(max(500, fxmin - 170)), y0=round(ry0 - 40),
            words=[dict(w=w['w'], t=round(w['t'], 2), e=round(max(w['e'], w['t'] + 0.12), 2), key=(w is kw),
                        mx=round(mouth(w['t'] + off)[0]), my=round(mouth(w['t'] + off)[1])) for w in th]))
thoughts = [th for th in thoughts if not any(c0 <= th['t0'] < c1 for c0, c1 in CARDW)]

# ================= front: punch-ins on short punch lines; close = one long take =================
PUNCH = [(round(a0(n) - 0.04, 2), round(lend(n) + 0.12, 2)) for n in (10, 53, 57, 82, 105, 112, 131, 152, 164, 167, 186)]
PUNCH = [p for p in PUNCH if not any(c0 < p[1] and p[0] < c1 for c0, c1 in CARDW)]
for c in cards:
    if c['kind'] == 'framework' or any(e['type'] == 'marks' for e in c['els']): c['kind'] = 'framework'
for c in cards:
    for e in c['els']:
        if e['type'] == 'num': sfx.append(('tick', e['at']))
END = round(E['duration'] + 1.2, 2)
IM = sorted({e[k] for c in cards for e in c['els'] for k in ('src', 'zsrc') if e.get(k)})
S = dict(duration=END, images=IM, cards=cards, overlays=overlays, captions=[], thoughts=thoughts, fadeout=END - 0.8)
json.dump(S, open(f'{ROOT}/build/scenes.json', 'w'), indent=0)
json.dump(dict(broll=broll, slide=SLIDES, push=PUSHES, pushp=PUSH, punch=PUNCH, close=[round(a0(190), 2), END]), open(f'{ROOT}/build/broll.json', 'w'), indent=0)
json.dump(dict(sfx=sorted(set(map(tuple, sfx)), key=lambda x: x[1]), reveals=REVEALS, cold_end=a0(13), end=END), open(f'{ROOT}/build/sound.json', 'w'), indent=0)
vo = sum(lend(n) - a0(n) for n in V)
print(f"cards {len(cards)} ({sum(c['t1'] - c['t0'] for c in cards):.0f}s) | broll {len(broll)} clips ({sum(b['t1'] - b['t0'] for b in broll):.0f}s, max {max(b['t1'] - b['t0'] for b in broll):.1f}s)"
      f" | thoughts {len(thoughts)} | punches {len(PUNCH)} | slides {len(SLIDES)} | overlays {len(overlays)} | duration {END}")

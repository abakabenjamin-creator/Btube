"""Graphic cards for 'Rich vs Freedom (the car)' — MAIN MONK DNA, Monk 1 visual model.
Every element is anchored to the spoken word (Whisper word times inside each shot).  -> build/scenes.json
Red = money lost / Rich's costs, gold = the key number (black text on gold), green = Freedom's money growing."""
import json, re
ROOT = '/home/user/Btube/car'
S = {o['n']: o for o in json.load(open(f'{ROOT}/build/shots_timed.json'))}
WD = json.load(open(f'{ROOT}/build/words.json'))
RED, GOLD, GREEN, WHITE, GREENL = '#D3161C', '#FFD21F', '#0B7A3B', '#FFFFFF', '#19A55A'
DIM = 'rgba(255,255,255,0.62)'; POP = 'pop'
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def ws(n): o = S[n]; return [w for w in WD if w['s'] >= o['c0'] - 0.05 and w['s'] < o['c1']]
def wt(n, word, nth=1):
    k = 0
    for w in ws(n):
        if norm(w['w']).startswith(norm(word)):
            k += 1
            if k == nth: return w['s']
    if word in NUMW:   # Whisper writes spoken numbers as digits: take the nth token that starts with a digit or $
        d = [w for w in ws(n) if re.match(r'\s*[$]?\d', w['w'])]
        if len(d) >= nth: return d[nth - 1]['s']
    raise KeyError((n, word, nth, ' '.join(x['w'] for x in ws(n))))
NUMW = {'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eleven', 'fifteen', 'sixteen', 'twenty', 'thirty', 'forty', 'sixty', 'seventy', 'zero'}
def wi(n, i): return ws(n)[i]['s']            # start of the i-th word in the shot
a0 = lambda n: S[n]['c0']; a1 = lambda n: S[n]['c1']
cards, overlays, images = [], [], []
ENT = ['zoom', 'slide', 'rise', 'flip', 'wipe']
def card(els, a, b, kind='full'):
    c = dict(t0=round(a, 2), t1=round(b, 2), els=els, kind=kind, enter=ENT[len(cards) % len(ENT)] if kind == 'full' else 'fade'); cards.append(c); return c
def vc(n, els, m=None, kind='full'): return card(els, a0(n), a1(m or n), kind)
def ov(a, b, els): overlays.append(dict(t0=round(a, 2), t1=round(b, 2), els=els))
def T(s, at, x, y, size=64, align='center', weight=800, **k): return dict(type='text', str=s, at=round(at, 2), x=x, y=y, size=size, align=align, weight=weight, **k)
def BIG(s, at, y=600, size=200, color=WHITE, **k): return T(s, at, 960, y, size, weight=800, fam=POP, color=color, **k)
def NUM(at, to, y=600, size=200, frm=0, color=WHITE, dur=1.2, **k): return dict(type='num', at=round(at, 2), to=to, **{'from': frm}, x=960, y=y, size=size, fam=POP, color=color, dur=dur, **{'fmt': 'money', **k})
def SRC(s, at): return T(s, at, 960, 1040, 26, weight=600, color='rgba(255,255,255,0.65)')
def GT(s, at, x=960, y=800, size=56): return dict(type='goldtag', str=s, at=round(at, 2), x=x, y=y, size=size)
def receipt(n, name, a, b, credit):
    src = f'file://{ROOT}/assets/receipts/{name}.png'; images.append(src)
    return card([dict(type='photo', src=src, at=a, dur=b - a, x=0, y=0, w=1920, h=1080, fy=0.5),
                 dict(type='rect', at=a, x=0, y=1000, w=1920, h=80, color='rgba(10,10,10,0.8)', r=0, dur=0.01),
                 SRC(credit, a + 0.2)], a, b, kind='receipt')
LABELS = ['PAYMENT', 'INTEREST', 'INSURANCE', 'VALUE']
def listcard(n, k, a, b, extra=()):
    rows = [dict(s=L, at=a + 0.08 * i, color=RED if i + 1 == k else 'rgba(255,255,255,0.25)', tcolor=WHITE if i + 1 == k else 'rgba(255,255,255,0.4)') for i, L in enumerate(LABELS)]
    return card([dict(type='rows', rows=rows, x=640, y=330, gap=150, w=700, size=78, num=True), *extra], a, b)
def calc(x, y, steps, at, scale=1.0, res_color=None):
    seq, cur, expr, acc, op = [], '', '', None, None
    ev = lambda a, o, b: a * b if o == '×' else a / b if o == '÷' else a + b if o == '+' else a - b
    fmt = lambda v: f'{v:,.2f}'.rstrip('0').rstrip('.')
    for t, k in steps:
        if k.isdigit() or k == '.': cur += k; disp = cur
        elif k in '×÷+−':
            v = float(cur) if cur else acc; acc = ev(acc, op, v) if (acc is not None and op and cur) else v
            op = k; expr = f'{fmt(acc)} {k}'; cur = ''; disp = fmt(acc)
        elif k == '=':
            v = float(cur) if cur else acc; expr += f' {fmt(v)} ='; acc = ev(acc, op, v); disp = fmt(acc); cur = ''; op = None
        seq.append([round(t, 2), k, disp, expr])
    return dict(type='calc', at=round(at, 2), x=x, y=y, sc=scale, seq=seq, rescolor=res_color)
def typed(s, a, b): n = len(s); return [(a + (b - a) * k / max(1, n - 1), c) for k, c in enumerate(s)]

# ---------- HOOK
vc(1, [T('NEW CAR · WINDOW STICKER', a0(1) + 0.1, 960, 380, 40, color=DIM), NUM(a0(1) + 0.1, 45000, color=GOLD, size=230, dur=1.0)])
vc(3, [T('THE SECOND NUMBER', a0(3), 960, 400, 44, color=DIM), BIG('$ ? ? ?', a0(3) + 0.15, 640, 220, GOLD)])
vc(6, [T('TWO FRIENDS', a0(6) + 0.05, 960, 250, 56, color=WHITE),
       dict(type='rect', at=a0(6) + 0.1, x=200, y=340, w=720, h=400, color='rgba(255,255,255,0.05)', r=34), dict(type='rect', at=a0(6) + 0.25, x=1000, y=340, w=720, h=400, color='rgba(255,255,255,0.05)', r=34),
       dict(type='charcard', at=wt(6, 'rich') - 0.1, x=560, y=540, w=720, h=400, color=RED, name='Rich', lines=[dict(s='The new car', at=wt(6, 'rich') + 0.3, dy=260, size=60, color=DIM)]),
       dict(type='charcard', at=wt(6, 'freedom') - 0.1, x=1360, y=540, w=720, h=400, color=GREEN, name='Freedom', lines=[dict(s='The used car', at=wt(6, 'freedom') - 0.1, dy=260, size=60, color=DIM)])])
# ---------- STORY
ov(wt(11, 'forty'), a1(11), [GT('$45,000', wt(11, 'forty'), 960, 900, 70)])
ov(wt(12, 'sixteen'), a1(12), [GT('$16,000', wt(12, 'sixteen'), 960, 900, 70)])
receipt(18, 'loan', a0(18), a1(18), 'Edmunds Q3 2026 via Repairer Driven News · avg amount financed $44,664')
# ---------- MAP + 1 PAYMENT
vc(21, [dict(type='map4', at=a0(21), labels=LABELS)])
listcard(22, 1, a0(22), a1(22))
ov(wt(25, 'seven'), a1(25), [GT('$767 / month  ×  6 years', wt(25, 'seven'), 960, 900, 60)])
vc(32, [T('$767', a0(32), 700, 600, 150, fam=POP, color=DIM, strike=a0(32) + 0.4), T('→', a0(32) + 0.5, 960, 590, 120, color=WHITE),
        T('$679', a0(32) + 0.7, 1240, 600, 170, fam=POP, color=WHITE), T('/ month', a0(32) + 0.9, 1240, 700, 50, color=DIM)])
vc(34, [BIG('+ $2,000', wt(34, 'interest'), 580, 200, RED), T('MORE INTEREST', wt(34, 'interest') + 0.3, 960, 720, 60, color=WHITE)])
receipt(35, 'term84', a0(35), wt(35, 'one') - 0.05, 'Edmunds Q3 2026 via Repairer Driven News · 25.5% of new-car loans are 84 months or longer')
card([*[dict(type='figure', at=wt(35, 'one') + 0.1 * i, x=600 + i * 240, y=720, h=360, color=RED if i == 3 else 'rgba(255,255,255,0.8)') for i in range(4)],
      T('1 in 4  →  7+ years', wt(35, 'seven'), 960, 880, 80, fam=POP, color=WHITE)], wt(35, 'one') - 0.05, a1(35))
c = wt(38, 'seven'); e = wt(38, 'thirty')
vc(38, [calc(620, 540, typed('767', c, c + 0.5) + [(c + 0.7, '÷')] + typed('25', c + 0.9, c + 1.2) + [(e - 0.2, '=')], a0(38), 0.95, GOLD),
        T('$25 / hour', a0(38) + 0.3, 1320, 420, 60, color=DIM), BIG('31 hours', e, 620, 140, GOLD).__or__({'x': 1320}), T('of work, every month', e + 0.3, 1320, 720, 46, color=WHITE)])
# ---------- 2 INTEREST
listcard(42, 2, a0(42), wt(42, 'average') - 0.05)
receipt(42, 'usedapr', wt(42, 'average') - 0.05, a1(42), 'Edmunds Q3 2026 via KPRC Click2Houston · new-car APR 7%')
vc(44, [T('RICH PAYS BACK', a0(44), 960, 330, 48, color=DIM), NUM(a0(44) + 0.1, 55000, frm=45000, y=620, size=220, dur=1.6),
        T('+ $10,000 interest', a0(44) + 1.4, 960, 780, 70, fam=POP, color=RED)])
card([BIG('11%', a0(48), 560, 260, RED), T('USED-CAR LOANS', a0(48) + 0.2, 960, 700, 56)], a0(48), a0(48) + 1.0)
receipt(48, 'usedapr', a0(48) + 1.0, a1(48), 'Edmunds Q3 2026 via KPRC Click2Houston · used-car APR 10.6%')
vc(50, [dict(type='bars', x=360, y=420, w=1200, h=70, gap=230, max=10000, rows=[
            dict(label='Rich · $45,000 at 7%', at=a0(50), segs=[dict(v=10000, color=RED)], valueStr='$10,000'),
            dict(label='Freedom · $16,000 at 11%', at=a0(50) + 1.2, segs=[dict(v=6000, color=GREEN)], valueStr='≈ $6,000')]),
        T('INTEREST OVER 6 YEARS', a0(50), 960, 250, 48, color=DIM)])
vc(55, [dict(type='rect', at=a0(55), x=160, y=300, w=740, h=480, color='rgba(255,255,255,0.08)', r=34), dict(type='rect', at=a0(55) + 0.3, x=1020, y=300, w=740, h=480, color='rgba(255,255,255,0.08)', r=34),
        T('0% APR', wt(55, 'zero'), 530, 570, 110, fam=POP, color=GOLD), T('or', a0(55) + 0.6, 960, 560, 56, color=DIM),
        T('$ cash back', wt(55, 'cash'), 1390, 570, 100, fam=POP, color=GOLD), T('Pick one. Not both.', wt(55, 'cash') + 0.4, 960, 900, 54, color=WHITE)])
# ---------- 3 INSURANCE
listcard(58, 3, a0(58), wt(58, 'full') - 0.05)
vc(58, [T('FULL COVERAGE · AVERAGE', wt(58, 'full'), 960, 400, 46, color=DIM), NUM(wt(58, 'twenty'), 2100, y=620, size=220, color=GOLD, dur=0.9), T('/ year', wt(58, 'year') if True else 0, 960, 720, 56, color=WHITE)]).update(t0=round(wt(58, 'full') - 0.05, 2))
vc(61, [dict(type='lifebar', at=a0(61), x=210, y=470, w=1500, h=120, fs=44, segs=[dict(v=55, label='$55,000', color=RED, at=a0(61), sub='loan + interest'),
                                                                               dict(v=21, label='$21,000', color='#8E0E12', at=wt(61, 'twenty'), sub='insurance · 10 yrs')]),
        BIG('$76,000', wt(61, 'seventy'), 830, 160, RED)])
icons = [dict(icon='fuel', label='Gas', tint='red'), dict(icon='tire', label='Tires', tint='red'), dict(icon='wrench', label='Repairs', tint='red'), dict(icon='down', label='Value lost', tint='red')]
cue = [a0(65), wt(65, 'tires') - 0.1, wt(65, 'repairs') - 0.1, wt(65, 'loses') - 0.3, wt(65, 'average') - 0.05]
card([dict(type='icons', at=round(cue[k], 2), until=round(cue[k + 1], 2), items=icons, active=k) for k in range(4)], a0(65), cue[4])
receipt(65, 'aaa', wt(65, 'average') - 0.05, a1(65), "AAA Your Driving Costs 2026 · $12,863 a year to own and drive a new car")
# ---------- 4 VALUE
listcard(68, 4, a0(68), wt(68, 'new') - 0.05)
yrs = [wt(68, 'new') + 0.9 * k for k in range(6)] + [wt(69, 'twenty')]
vc(68, [T('WHAT THE CAR IS WORTH', wt(68, 'new') - 0.05, 960, 150, 46, color=WHITE), dict(type='tline', at=wt(68, 'new') - 0.05, x=330, y=280, w=1150, h=520, min=20000, max=46000, grid=[],
             pts=[dict(t=round(yrs[0], 2), v=45000, label='$45,000')] + [dict(t=round(yrs[k], 2), v=45000 - 4400 * k, color=RED, fill=RED) for k in range(1, 5)] +
                 [dict(t=round(yrs[6], 2), v=23000, color=RED, fill=RED, label='−$22,000', lcolor=RED, lsize=80, below=True)]),
        T('− $4,400 / year', wt(68, 'forty'), 1500, 220, 54, color=RED, align='right'), SRC('AAA Your Driving Costs 2026 · depreciation $4,422 a year', wt(68, 'forty'))], 69).update(t0=round(wt(68, 'new') - 0.05, 2))
vc(74, [dict(type='rect', at=a0(74), x=360, y=360, w=1200, h=300, color='rgba(255,255,255,0.06)', r=24),
        T('MY CAR', a0(74) + 0.2, 430, 545, 90, align='left', fam=POP), T('▼ 48%', wt(74, 'half') if True else a0(74) + 1, 1500, 545, 110, align='right', fam=POP, color=RED),
        T('in 5 years', wt(74, 'five'), 960, 760, 50, color=DIM)])
receipt(77, 'negeq', a0(77), wt(77, 'three') - 0.05, 'Edmunds Q3 2026 via CarPro · 29.1% of trade-ins carried negative equity')
card([dict(type='cars', at=wt(77, 'three'), n=10, cols=5, x=480, y=430, gap=240, gapy=230, s=1.4, red=3, redAt=wt(77, 'owe')),
      T('3 out of 10 owe more than the car is worth', wt(77, 'owe'), 960, 900, 56, color=WHITE)], wt(77, 'three') - 0.05, a1(77))
d = wt(79, 'inside')
vc(79, [dict(type='rect', at=a0(79), x=1000, y=280, w=620, h=520, color='rgba(255,255,255,0.10)', r=30), T('NEW LOAN', a0(79), 1310, 250, 46, color=WHITE),
        dict(type='rect', at=a0(79) + 0.2, x=300, y=430, w=300, h=220, color=RED, r=20, until=d), T('OLD DEBT', a0(79) + 0.2, 450, 555, 40, until=d),
        dict(type='rect', at=d, x=1160, y=560, w=300, h=200, color=RED, r=20), T('OLD DEBT', d, 1310, 675, 40)])
# ---------- MATH
vc(89, [BIG('$400', a0(89), 600, 260, RED), T('REPAIR', a0(89) + 0.1, 960, 720, 56, color=WHITE)])
vc(92, [T('RICH', a0(92), 600, 380, 50, color=RED), T('$767', wt(92, 'seven'), 600, 560, 160, fam=POP),
        T('FREEDOM', wt(92, 'freedom'), 1320, 380, 50, color=GREENL), T('≈ $306', wt(92, 'less'), 1320, 560, 160, fam=POP, color=GREENL), T('/ month', a0(92) + 0.3, 960, 740, 50, color=DIM)])
vc(94, [T('LEFT OVER EVERY MONTH', a0(94), 960, 400, 46, color=DIM), GT('$415 / month', wt(94, 'four'), 960, 600, 110)])
vc(97, [dict(type='app', at=a0(97), x=960)])
vc(99, [T('Rich · car loan', a0(99), 560, 360, 60), T('Freedom · car loan', a0(99), 1360, 360, 60),
        dict(type='stamp', at=wt(99, 'paid'), x=960, y=640, str='PAID OFF', size=150, color=GREENL)])
vc(101, [T('FREEDOM PUT IN', a0(101), 960, 380, 46, color=DIM), NUM(a0(101) + 0.1, 29880, y=620, size=220, dur=2.2), T('$415 × 72 months', a0(101) + 1.8, 960, 740, 50, color=DIM)])
gy = [0, 4500, 9800, 15500, 21600, 28300, 35800, 38300, 41000, 43900, 49000]
vc(102, [dict(type='chart', at=a0(102), dur=a1(102) - a0(102) - 0.6, years=10, max=55000, x=330, y=250, w=1300, h=560, grid=[10000, 30000, 50000],
              xticks=[0, 5, [10, 'Yr 10']], series=[dict(ys=gy, color=GREEN, lcolor=GREENL, label=True)])])
# ---------- HOUSEHOLD
vc(112, [T('$767', a0(112), 430, 560, 130, fam=POP, color=RED), T('+', a0(112) + 0.3, 660, 555, 100), T('$767', a0(112) + 0.5, 890, 560, 130, fam=POP, color=RED),
         T('=', a0(112) + 0.8, 1120, 555, 100), T('$1,534', wt(112, 'fifteen'), 1440, 560, 150, fam=POP, color=RED), T('every month · just car payments', wt(112, 'month'), 960, 760, 54, color=WHITE)])
ov(wt(131, 'when'), a1(131), [GT('Loan paid off  ✓', wt(131, 'last'), 960, 900, 60)])
receipt(159, 'sp500', a0(159), a1(159), 'The Motley Fool · S&P 500 average real return 1928–2025: 6.64% a year')
# ---------- WHAT TO DO: Monk 1 clipboard checklist
vc(138, [dict(type='clipboard', at=a0(138), x=560, y=110, w=800, h=880, title='BEFORE YOU SIGN',
              lines=[dict(s='1. Your own mechanic', at=a0(138) + 0.1), dict(s='2. Insurance price', at=wt(138, 'insurance'), color='#D3161C'),
                     dict(s='3. Total, not monthly', at=wt(138, 'not'))])])
# ---------- REVEAL
ov(a0(152), a1(152), [T('AGE', a0(152) + 0.2, 960, 760, 44, color=WHITE, shadow=True), dict(type='num', at=round(a0(152) + 0.2, 2), **{'from': 30}, to=65, x=960, y=930, size=170, fam=POP, color=GOLD, dur=round(wt(152, 'sixty') - a0(152), 2), fmt='plain')])
gy2 = [36000 * 1.07 ** k for k in range(0, 38, 3)]; gy2 = [g / gy2[-1] * 280000 for g in gy2]
vc(155, [dict(type='chart', at=a0(155), dur=a1(155) - a0(155) - 0.5, years=len(gy2) - 1, max=300000, x=330, y=250, w=1300, h=560, grid=[100000, 200000, 300000],
              xticks=[[0, 'Yr 6'], [len(gy2) - 1, 'Age 65']], series=[dict(ys=gy2, color=GREEN, lcolor=GOLD, label=True, lsize=72, lalign='right', ldy=-40)])])
vc(157, [T('THE STICKER', a0(157), 560, 400, 44, color=DIM), T('$45,000', a0(157) + 0.1, 560, 580, 140, fam=POP, color=WHITE),
         T('WHAT RICH NEVER SEES', wt(157, 'two'), 1360, 400, 44, color=DIM), GT('$280,000', wt(157, 'two'), 1360, 550, 110)])
vc(163, [T('KEEP THE GAP UNTIL 65', a0(163), 960, 380, 46, color=DIM), NUM(a0(163) + 0.3, 700000, y=640, size=230, color=GOLD, dur=1.6, fmt='plain', prefix='$', suffix='+')])

# ---------- SIDE view: his words rise into place beside him (Monk 1 motion); he sits right, so text sits left
thoughts = []
for n, o in S.items():
    if o['ang'] != 'S': continue
    wl = [w for w in ws(n) if w['s'] < o['c1'] - 0.1]
    if not wl: continue
    words = [dict(w=w['w'].strip(), t=round(w['s'], 2), key=bool(re.match(r'[$]?\d', w['w'].strip()))) for w in wl]
    if len(words) > 9:   # long lines: show the last phrase only, so it stays in the clear space
        words = words[-9:]
    thoughts.append(dict(t0=round(o['c0'], 2), t1=round(o['c1'], 2), x0=80, y0=540, maxw=640, words=words))
json.dump(dict(duration=S[max(S)]['c1'], images=images, cards=sorted(cards, key=lambda c: c['t0']), overlays=overlays, captions=[], thoughts=thoughts, fadeout=None),
          open(f'{ROOT}/build/scenes.json', 'w'))
print(len(cards), 'cards', len(overlays), 'overlays')

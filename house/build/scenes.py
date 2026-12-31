"""Graphic cards for 'It's Just a House' — MAIN MONK DNA, Monk 1 visual model.
Every element is anchored to the spoken word (Whisper word times inside each shot).  -> build/scenes.json
Red = money lost / Rich's costs, gold = the key number (black text on gold), green = Freedom's money growing."""
import json, re
ROOT = '/home/user/Btube/house'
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
NUMW = {'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'ten', 'eleven', 'fifteen', 'sixteen', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety', 'hundred', 'thousand', 'zero'}
def dg(n, k):   # start of the k-th number token (digits) in shot n
    d = [w for w in ws(n) if re.match(r'\s*[$]?\d', w['w'])]; return d[k - 1]['s']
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


YOU, GROW = RED, GREEN      # your own deposits = red, the growth = green
def app(x, title, amt, sub, rows, at, btn='Confirm'): return dict(type='app', at=round(at, 2), x=x, title=title, amt=amt, sub=sub, rows=rows, btn=btn)
def bal(x, at, bal, sub, rows, big=None): return dict(type='appbal', at=round(at, 2), x=x, bal=bal, balSub=sub, rows=rows, big=big)
def hbars(rows, mx, y=380, gap=200, title=None, at=None):
    els = [dict(type='bars', x=360, y=y, w=1200, h=70, gap=gap, max=mx, rows=rows)]
    if title: els.insert(0, T(title, at, 960, y - 150, 46, color=DIM))
    return els
def bal_at(m, yrs):   # balance after yrs of m/month at 7%/12 monthly
    r = 0.07 / 12; n = round(yrs * 12); return m * ((1 + r) ** n - 1) / r


MISS = []
def W(n, word, nth=1, f=0.3):   # word time, or a fraction into the shot if Whisper wrote it differently
    try: return wt(n, word, nth)
    except KeyError: MISS.append((n, word)); return a0(n) + f * (a1(n) - a0(n))
D = lambda n: a1(n) - a0(n)
P4 = ['PRICE', 'PLACE', 'PAYCHECK', 'PEOPLE']
def fourp(n, k, a, b, extra=(), times=None):   # Four P's list, item k active (0 = all lit in turn)
    rows = []
    for i, L in enumerate(P4):
        on = k == 0 or i + 1 == k
        rows.append(dict(s=L, at=round(times[i] if times else (a + 0.1 * i if k else a), 2), color=GOLD if on else 'rgba(255,255,255,0.25)', ncolor='#111111' if on else WHITE,
                         tcolor=WHITE if on else 'rgba(255,255,255,0.4)'))
    return card([T("THE FOUR P'S", a, 960, 210, 46, color=DIM), dict(type='rows', rows=rows, x=700, y=380, gap=150, w=600, size=80, num=True), *extra], a, b)
def house(x, y, s, at, color=WHITE): return dict(type='icons', at=round(at, 2), active=0, items=[dict(icon='house', label='', tint='red')], showAll=False) if False else \
    dict(type='text', str='⌂', at=round(at, 2), x=x, y=y, size=int(220 * s), weight=800, color=color, fam=POP, align='center')
def ICONS(items, k, at, until=None): return dict(type='icons', at=round(at, 2), active=k, items=items, **({'until': round(until, 2)} if until else {}))

P4I = [dict(icon='tag', label='PRICE', tint='gold'), dict(icon='pin', label='PLACE', tint='gold'), dict(icon='cash', label='PAYCHECK', tint='gold'), dict(icon='people', label='PEOPLE', tint='gold')]
def fourp_orbs(n):   # owner's style: active P big and gold in the centre, neighbours dim at the sides, each on its word
    ts = [W(n, w) - 0.1 for w in ('price', 'place', 'paycheck', 'people')]
    els = [T("THE FOUR P'S", a0(n), 960, 150, 46, color=DIM), dict(ICONS(P4I, 0, a0(n), ts[0]), overview=True)]
    for k in range(4): els.append(ICONS(P4I, k, ts[k], ts[k + 1] if k < 3 else None))
    return vc(n, els)

# ---------- HOOK
vc(1, [ICONS([dict(icon='house', label='RICH', tint='red'), dict(icon='house', label='FREEDOM', tint='gold')], 0, a0(1), W(1, 'same', 1)),
       T('SAME STREET', W(1, 'street'), 960, 300, 70, fam=POP), T('SAME SALARY', W(1, 'salary'), 960, 520, 70, fam=POP), T('SAME SAVINGS', W(1, 'savings'), 960, 740, 70, fam=POP, color=GOLD)])
vc(2, [dict(type='span', at=a0(2), x=300, y=420, w=1320, h=80, a0=45, a1=70, ticks=[],
            bars=[dict(**{'from': 45}, to=54, color=GOLD, at=round(W(2, '54') - 0.15, 2), dur=1.0, label='STOPS AT 54', lcolor=GOLD)]),
       dict(type='span', at=a0(2), x=300, y=580, w=1320, h=80, a0=45, a1=70, ticks=[45, 50, 55, 60, 65, 70],
            bars=[dict(**{'from': 45}, to=67, color=RED, at=round(W(2, 'other'), 2), dur=1.2, label='67', lcolor=WHITE)]),
       T('ONE STOPS WORKING AT…', a0(2), 960, 330, 46, color=DIM)])
# ---------- STORY
vc(16, [T('NO THEORY', a0(16), 960, 300, 46, color=DIM), T('REAL PRICES', W(16, 'real'), 960, 500, 110, fam=POP), T('+', W(16, 'simple') - 0.2, 960, 640, 90, color=DIM),
        T('SIMPLE MATH', W(16, 'simple'), 960, 800, 110, fam=POP, color=GOLD)])
fourp_orbs(17)
# ---------- PRICE
c19 = a0(19)
vc(19, [dict(type='charcard', at=W(19, 'two') - 0.1, x=560, y=520, w=720, h=440, color=RED, name='Rich', lines=[dict(s='45 · married', at=W(19, 'both'), dy=230), dict(s='outside Boston', at=W(19, 'boston'), dy=320, color=DIM)]),
        dict(type='charcard', at=W(19, 'men') - 0.1, x=1360, y=520, w=720, h=440, color=GOLD, name='Freedom', lines=[dict(s='45 · married', at=W(19, 'both'), dy=230), dict(s='outside Boston', at=W(19, 'boston'), dy=320, color=DIM)]),
        T('MEET THE TWO MEN', a0(19), 960, 220, 46, color=DIM), T('SAME STREET', W(19, 'street'), 960, 900, 50, color=WHITE)])
vc(20, [T('EACH OF THEM', a0(20), 960, 220, 46, color=DIM),
        dict(type='rows', x=400, y=470, gap=220, w=1120, size=72, rule=True, rows=[dict(s='Take-home pay', v='$8,000 / mo', at=W(20, 'brings')), dict(s='Invested', v='$400,000', at=W(20, 'invested', 1, 0.7), vcolor=GOLD)])])
vc(21, [T('TYPICAL HOME · BOSTON AREA', a0(21), 960, 330, 46, color=DIM), NUM(a0(21) + 0.2, 716000, y=600, size=210, color=GOLD, dur=1.4), T('the house each of them owns', W(21, 'typical'), 960, 780, 50)])
vc(23, [T('THE HOUSE TAKES EVERY MONTH', a0(23), 960, 260, 46, color=DIM), BIG('$3,000', W(23, 'three', 1, 0.15), 450, 170, RED),
        dict(type='split', at=W(23, 'mortgage', 1, 0.45), x=260, y=600, w=1400, h=150, fs=40, total=3000,
             segs=[dict(v=1900, color=RED, label='Mortgage', sub='', at=W(23, 'mortgage', 1, 0.45)), dict(v=600, color='#A31015', label='Taxes', sub='', at=W(23, 'taxes', 1, 0.6)),
                   dict(v=250, color='#7A0C10', label='Ins.', sub='', at=W(23, 'insurance', 1, 0.72)), dict(v=250, color='#5A0508', label='Fix', sub='', at=W(23, 'repairs', 1, 0.85))])])
vc(24, [T('$8,000 A MONTH', a0(24), 960, 300, 46, color=DIM),
        dict(type='split', at=a0(24), x=260, y=430, w=1400, h=190, fs=58, total=8000,
             segs=[dict(v=3000, color=RED, label='$3,000', sub='house', at=a0(24)), dict(v=4000, color='rgba(255,255,255,0.28)', label='$4,000', sub='rest of life', at=W(24, 'four', 1, 0.25)),
                   dict(v=1000, color=GOLD, tcolor='#111111', label='$1k', sub='left', at=W(24, 'thousand', 2, 0.8))]),
        GT('$1,000 left', W(24, 'left', 1, 0.9), 960, 820, 70)])
vc(36, [T('OWN', a0(36), 560, 330, 60, color=DIM), T('CAN USE', W(36, 'use'), 1360, 330, 60, color=DIM),
        T('$716,000', a0(36) + 0.2, 560, 560, 120, fam=POP), T('house', a0(36) + 0.3, 560, 650, 46, color=DIM),
        T('$1,000', W(36, 'use') + 0.2, 1360, 560, 120, fam=POP, color=GOLD), T('a month', W(36, 'use') + 0.3, 1360, 650, 46, color=DIM),
        dict(type='rect', at=a0(36) + 0.4, x=958, y=300, w=4, h=420, color='rgba(255,255,255,0.3)', r=2, grow='y', dur=0.4),
        T('two different things', W(36, 'different'), 960, 880, 56)])
# sale: one calculator over 38-41 (stays on screen between them, the side line 40 cuts away)
c = a0(38) + 0.3
vc(38, [T("FREEDOM SELLS", a0(38), 1320, 300, 50, color=DIM),
        calc(620, 540, typed('716000', c, c + 0.8) + [(W(38, 'pays') , '−')] + typed('216000', W(38, 'two', 1, 0.6), W(38, 'two', 1, 0.6) + 0.8) + [(a1(38) - 0.4, '=')], a0(38), 0.95, WHITE),
        T('house value', c, 1320, 480, 50), T('− still owed', W(38, 'pays'), 1320, 580, 60, color=RED), T('$500,000 equity', a1(38) - 0.4, 1320, 700, 60, color=WHITE)])
vc(39, [T('SELLING COSTS', a0(39), 960, 300, 46, color=DIM), BIG('6%', a0(39) + 0.1, 520, 220, RED), T('≈', W(39, 'roughly') - 0.1, 960, 700, 80, color=DIM),
        BIG('−$43,000', W(39, 'roughly'), 830, 150, RED)])
vc(41, [T('HE WALKS AWAY WITH', a0(41), 960, 330, 46, color=DIM), NUM(a0(41) + 0.1, 457000, y=600, size=230, color=GOLD, dur=1.2),
        dict(type='stamp', at=round(a1(41) - 0.5, 2), x=1500, y=820, str='CASH', size=90, color=GREENL)])
k42 = W(42, 'if', 1, 0.45) - 0.1
card([T('HOME SALE · TAX-FREE PROFIT', a0(42), 960, 300, 46, color=DIM), BIG('$500,000', W(42, '$500', 1, 0.3) - 0.1, 560, 200, GOLD), T('married couple', W(42, 'couple'), 960, 700, 60)], a0(42), k42)
receipt(42, 'irs701', k42, a1(42), 'IRS Topic 701 · Sale of your home · own and live in it 2 of the last 5 years')
vc(43, [dict(type='rows', x=400, y=400, gap=200, w=1120, size=72, rule=True, rows=[dict(s='Single', v='$250,000', at=a0(43), vcolor=WHITE), dict(s='Married', v='$500,000', at=a0(43) + 0.3, vcolor=WHITE)]),
        GT("Freedom keeps all of it", W(43, 'keeps'), 960, 820, 66)])
# ---------- PLACE
vc(49, [T('SAME $1', a0(49), 960, 220, 50, color=DIM), T('$1', W(49, 'money') - 0.1, 960, 640, 260, fam=POP, color=GOLD, until=W(49, 'weak') - 0.3),
        T('not the same power everywhere', W(49, 'power') - 0.1, 960, 820, 54, until=W(49, 'weak') - 0.3), T('Boston', W(49, 'weak'), 560, 820, 56, color=DIM), T('Somewhere else', W(49, 'strong'), 1360, 820, 56, color=WHITE),
        T('$', W(49, 'weak'), 560, 620, 160, fam=POP, color='rgba(255,255,255,0.5)'), T('WEAK', W(49, 'weak') + 0.2, 560, 700, 40, color=RED),
        T('$', W(49, 'strong'), 1360, 680, 380, fam=POP, color=GOLD), T('STRONG', W(49, 'strong') + 0.2, 1360, 760, 40, color=GREENL)])
vc(51, [T('OPTION 1 · STAY IN THE US', a0(51), 960, 260, 46, color=DIM),
        dict(type='span', at=a0(51) + 0.2, x=360, y=520, w=1200, h=30, a0=0, a1=10, ticks=[], bars=[dict(**{'from': 0}, to=10, color=GOLD, at=round(W(51, 'indianapolis') - 0.6, 2), dur=0.9, dash=True)]),
        T('Boston', a0(51) + 0.2, 360, 640, 60, align='left'), T('Indianapolis', W(51, 'indianapolis'), 1560, 640, 60, align='right', color=GOLD)])
vc(53, [T('TYPICAL HOME · INDIANAPOLIS', a0(53), 960, 330, 46, color=DIM), NUM(a0(53) + 0.2, 287000, y=600, size=210, color=WHITE, dur=1.2), GT('PAID IN CASH', W(53, 'cash'), 960, 800, 70)])
c = a0(54) + 0.2
vc(54, [calc(620, 540, typed('457000', c, c + 0.6) + [(c + 0.8, '−')] + typed('287000', c + 1.0, c + 1.5) + [(W(54, 'twenty', 1, 0.2) - 0.1, '−')] + typed('20000', W(54, 'twenty', 1, 0.2), W(54, 'twenty', 1, 0.2) + 0.5) + [(W(54, 'left', 1, 0.8) - 0.3, '=')], a0(54), 0.95, GOLD),
        T('from the sale', c, 1320, 380, 46, color=DIM), T('− new house', c + 0.8, 1320, 480, 56, color=RED), T('− the move', W(54, 'twenty', 1, 0.2), 1320, 580, 56, color=RED),
        T('$150,000 left', W(54, 'left', 1, 0.8), 1320, 720, 66, color=GOLD)])
vc(55, [T('$150,000', a0(55), 560, 520, 110, fam=POP), T('from the house', a0(55) + 0.1, 560, 610, 44, color=DIM), T('+', W(55, 'four', 1, 0.15), 960, 520, 100, color=DIM),
        T('$400,000', W(55, 'four', 1, 0.15), 1360, 520, 110, fam=POP), T('never touched', W(55, 'touched', 1, 0.5), 1360, 610, 44, color=DIM),
        GT('$550,000 invested', W(55, 'invested', 1, 0.85), 960, 830, 84)])
vc(56, [T('MONTHLY LIFE', a0(56), 960, 330, 46, color=DIM), T('$7,000', a0(56) + 0.1, 600, 600, 140, fam=POP, color=DIM, strike=W(56, 'down', 1, 0.6)), T('→', W(56, 'down', 1, 0.6), 960, 600, 110),
        T('$4,000', W(56, 'down', 1, 0.6) + 0.1, 1320, 600, 140, fam=POP, color=GOLD)])
vc(58, [T('THE $4,000 A MONTH', a0(58), 960, 300, 46, color=DIM),
        dict(type='split', at=a0(58), x=260, y=430, w=1400, h=190, fs=56, total=4000, segs=[dict(v=800, color=RED, label='$800', sub='taxes · insurance · repairs', at=W(58, 'eight', 1, 0.15)), dict(v=3200, color='rgba(255,255,255,0.28)', label='$3,200', sub='the rest of life', at=W(58, 'eight', 1, 0.15) + 0.5)]),
        T('Paid off is not free', a1(58) - 2.5, 960, 860, 56)])
vc(60, [T('SAVED EVERY MONTH', a0(60), 960, 300, 46, color=DIM),
        dict(type='split', at=a0(60), x=260, y=430, w=1400, h=190, fs=60, total=3000, segs=[dict(v=2200, color=GOLD, tcolor='#111111', label='$2,200', sub='the house', at=W(60, '$2') - 0.1), dict(v=800, color=GREEN, label='$800', sub='everything else', at=W(60, '$2') + 0.6)]), GT('$3,000 a month', W(60, '$3') - 0.1, 960, 830, 70)])
vc(64, [T('COST OF LIVING · PORTUGAL vs US', a0(64), 960, 260, 46, color=DIM), BIG('−31%', W(64, 'thirty', 1, 0.4), 600, 230, GREENL), T('including rent', W(64, 'including'), 960, 780, 56),
        SRC('Numbeo · Cost of living, Portugal vs United States', a0(64) + 0.3)])
vc(65, hbars([dict(label='US city', at=a0(65), segs=[dict(v=5000, color=RED)], valueStr='$5,000 / mo'),
              dict(label='Portugal', at=W(65, '$3450') - 0.15, segs=[dict(v=3450, color=GREEN)], valueStr='$3,450 / mo', vcolor=GOLD)], 5000, 430, 260, 'THE SAME LIFE', a0(65)))
c = a0(67) + 0.4
vc(67, [T('PORTUGAL · HE RENTS', a0(67), 1320, 300, 46, color=DIM),
        calc(620, 540, typed('457000', c, c + 0.6) + [(W(67, 'twenty', 1, 0.4) - 0.2, '−')] + typed('20000', W(67, 'twenty', 1, 0.4), W(67, 'twenty', 1, 0.4) + 0.5) + [(W(67, '$437') - 0.3, '=')], a0(67), 0.95, GOLD),
        T('− the move', W(67, 'twenty', 1, 0.4), 1320, 480, 56, color=RED), T('$437,000 invested', W(67, '$437') - 0.1, 1320, 640, 66, color=GOLD)])
vc(68, [T('$437,000', a0(68), 560, 500, 110, fam=POP), T('+', a0(68) + 0.3, 960, 500, 100, color=DIM), T('$400,000', a0(68) + 0.4, 1360, 500, 110, fam=POP),
        NUM(W(68, 'eight', 1, 0.6), 837000, y=800, size=170, color=GOLD, dur=0.9)])
vc(71, [dict(type='clipboard', at=a0(71), x=560, y=110, w=800, h=880, title='LIVE THERE 2–3 MONTHS', gap=140,
              lines=[dict(s='Rent something small', at=a0(71) + 0.1), dict(s='Buy groceries', at=W(71, 'groceries', 1, 0.35)), dict(s='Take the bus', at=W(71, 'bus', 1, 0.6)), dict(s='See a doctor', at=W(71, 'doctor', 1, 0.8))])])
# ---------- PAYCHECK
vc(75, [T('MORNINGSTAR RESEARCH', a0(75), 960, 330, 46, color=DIM), T('How much can a retiree', W(75, 'retiree') - 0.4, 960, 520, 80, fam=POP),
        T('safely take out?', W(75, 'safely'), 960, 640, 80, fam=POP, color=GOLD)])
vc(76, [T('MORNINGSTAR · 2026', a0(76), 960, 260, 46, color=DIM), T('safe starting withdrawal, money lasting 35 years', a0(76) + 0.3, 960, 360, 46),
        NUM(W(76, '.5') - 0.35, 3.5, y=650, size=260, color=GOLD, dur=0.7, fmt='plain', suffix='%', dec=1), T('a year', W(76, 'year', 2) - 0.05, 960, 790, 56),
        SRC("Morningstar · The State of Retirement Income, 2026", a0(76) + 0.3)])
vc(78, hbars([dict(label='3.5% of $837,000', at=W(78, '$2400') - 0.15, segs=[dict(v=2400, color=GREEN)], valueStr='$2,400 / mo'),
              dict(label='Life in Portugal', at=W(78, 'costs'), segs=[dict(v=3450, color=RED)], valueStr='$3,450 / mo')], 3450, 430, 260, 'FREEDOM IN PORTUGAL', a0(78)) + [T('3.5% × $837,000', W(78, '3') - 0.1, 960, 700, 90, fam=POP, color=GOLD, until=W(78, '$2400') - 0.2)])
vc(79, [T('SHORT EACH MONTH', a0(79), 960, 330, 46, color=DIM), BIG('−$1,000', a0(79) + 0.1, 600, 200, RED), T('not fully retired', W(79, 'retired', 1, 0.7), 960, 780, 60)])
vc(84, [T('LEFT OVER EVERY MONTH', a0(84), 960, 330, 46, color=DIM), T('$1,000', a0(84) + 0.1, 600, 600, 140, fam=POP, color=DIM, strike=W(84, 'today')), T('→', W(84, 'today'), 960, 600, 110),
        T('$4,000', W(84, 'today') + 0.1, 1320, 600, 140, fam=POP, color=GREENL), T('after taxes and insurance', W(84, 'after', 1, 0.7), 960, 800, 52, color=DIM)])
# Freedom's balance: $550k + $48k a year at 5% real -> years to reach ~ $1.8M (enough at 3.5% to cover $48k+)
yrs = 9; bal = [550000]
for k in range(yrs): bal.append(bal[-1] * 1.05 + 48000)
vc(85, [T('FREEDOM · INDIANAPOLIS', a0(85), 960, 170, 46, color=DIM),
        dict(type='chart', at=a0(85), dur=D(85) - 2.0, years=yrs, max=1600000, x=330, y=250, w=1300, h=560, grid=[], xticks=[0, 3, 6, 9],
             series=[dict(ys=bal, color=GREENL, label=False)]),
        T('$4,000 / month · 5% after inflation', a0(85) + 0.6, 960, 930, 44, color=WHITE), GT('STOPS AT ≈ 54', W(85, 'stop', 1, 0.85), 1380, 200, 60)])
vc(86, [dict(type='span', at=a0(86), x=300, y=430, w=1320, h=90, a0=45, a1=70, ticks=[45, 50, 55, 60, 65, 70],
             bars=[dict(**{'from': 45}, to=60, color=RED, at=round(W(86, 'pays', 1, 0.3), 2), dur=1.2, label='mortgage', lalign='in'),
                   dict(**{'from': 60}, to=67, color=GREEN, at=round(W(86, 'invests', 1, 0.8), 2), dur=1.0, label='invests')]),
        T('RICH STAYS', a0(86), 960, 300, 50, color=DIM)])
vc(88, [T('WHO STOPS WORKING WHEN', a0(88), 960, 280, 46, color=DIM),
        dict(type='span', at=a0(88), x=300, y=400, w=1320, h=80, a0=45, a1=70, ticks=[], bars=[dict(**{'from': 45}, to=54, color=GOLD, at=a0(88), dur=0.5, label='FREEDOM 54', lcolor=GOLD)]),
        dict(type='span', at=a0(88), x=300, y=560, w=1320, h=80, a0=45, a1=70, ticks=[45, 50, 55, 60, 65, 70], bars=[dict(**{'from': 45}, to=67, color=RED, at=round(a0(88) + 0.3, 2), dur=1.2, label='RICH 67')])])
vc(90, [T('SAME START', a0(90), 960, 330, 46, color=DIM), NUM(a0(90) + 0.1, 13, y=640, size=300, color=GOLD, dur=0.9, fmt='plain'), T('YEARS BETWEEN THEM', a0(90) + 0.5, 960, 790, 60)])
# ---------- RISKS
RK = [dict(icon='health', label='HEALTHCARE', tint='red'), dict(icon='doc', label='ACCESS', tint='red'), dict(icon='swap', label='THE WAY BACK', tint='red')]
vc(94, [T('RISK 1 OF 3', a0(94), 960, 150, 46, color=DIM), ICONS(RK, 0, a0(94)), T('Before 65: you pay your own coverage', W(94, 'stop'), 960, 960, 50, color=GOLD)])
vc(95, [T("FREEDOM'S $4,000 A MONTH", a0(95), 960, 300, 46, color=DIM),
        dict(type='split', at=a0(95), x=260, y=430, w=1400, h=190, fs=52, total=4000, segs=[dict(v=800, color='rgba(255,255,255,0.28)', label='$800', sub='house', at=a0(95)),
             dict(v=900, color=RED, label='health?', sub='coverage', at=W(95, 'fit', 1, 0.2)), dict(v=2300, color='rgba(255,255,255,0.18)', label='', sub='the rest', at=W(95, 'fit', 1, 0.2) + 0.3)]),
        T('Get a real quote first', W(95, 'longer', 1, 0.8), 960, 860, 56)])
vc(97, [T('RISK 2 OF 3', a0(97), 960, 150, 46, color=DIM), ICONS(RK, 1, a0(97)), T('Savings inside a retirement account', W(97, 'retirement') - 0.1, 960, 870, 50),
        T('Before 59½: usually a 10% penalty', W(97, 'before') - 0.1, 960, 960, 50, color=GOLD)])
r0, r1 = W(99, 'rule', 1, 0.4) - 0.3, W(99, 'roth', 1, 0.6) - 0.3
card([dict(type='clipboard', at=a0(99), x=560, y=110, w=800, h=880, title='LEGAL WAYS IN EARLY', lines=[dict(s='Some of it, early', at=a0(99) + 0.3)])], a0(99), r0)
receipt(99, 'irs72t', r0, r1, 'IRS · Exceptions to tax on early distributions · separation from service at 55')
card([dict(type='clipboard', at=r1, x=560, y=110, w=800, h=880, title='LEGAL WAYS IN EARLY',
           lines=[dict(s='Rule of 55', at=r1), dict(s='Your own Roth contributions', at=r1 + 0.2), dict(s='Each has its own rules', at=W(99, 'each', 1, 0.75) - 0.2, color=RED)])], r1, a1(99))
vc(100, [T('IF YOU GO ABROAD', a0(100), 960, 150, 46, color=DIM),
         ICONS([dict(icon='plane', label='VISAS', tint='red'), dict(icon='dollar', label='EXCHANGE RATES', tint='red'), dict(icon='doc', label='US TAX RETURN', tint='gold')], 0, W(100, 'visas'), W(100, 'exchange')),
         ICONS([dict(icon='plane', label='VISAS', tint='red'), dict(icon='dollar', label='EXCHANGE RATES', tint='red'), dict(icon='doc', label='US TAX RETURN', tint='gold')], 1, W(100, 'exchange'), W(100, 'tax', 1, 0.6)),
         ICONS([dict(icon='plane', label='VISAS', tint='red'), dict(icon='dollar', label='EXCHANGE RATES', tint='red'), dict(icon='doc', label='US TAX RETURN', tint='gold')], 2, W(100, 'tax', 1, 0.6))])
vc(102, [T('RISK 3 OF 3', a0(102), 960, 150, 46, color=DIM), ICONS(RK, 2, a0(102)), T('Prices keep climbing behind you', W(102, 'climbing', 1, 0.6), 960, 960, 50, color=RED)])
vc(103, [T('CASH CUSHION', a0(103), 960, 300, 60, fam=POP), dict(type='squares', at=W(103, 'six', 1, 0.4), n=6, cols=6, size=150, gap=30, x=330 + 60, y=470, color=GOLD, dur=1.0),
         T('6 months, at least', W(103, 'six', 1, 0.4) + 0.4, 960, 760, 60), T("so one bad year doesn't decide for you", W(103, 'bad', 1, 0.8), 960, 880, 46, color=DIM)])
# ---------- PEOPLE
TUE = 'Describe a normal Tuesday'
card([dict(type='clipboard', at=a0(118), x=560, y=110, w=800, h=880, title='BEFORE YOU MOVE', gap=116,
             lines=[dict(s='Sit down together', at=W(118, 'sit') - 0.1), dict(s=TUE, at=W(118, 'describe') - 0.1),
                    dict(s='Write it separately, compare', at=W(118, 'write') - 0.1), dict(s='Ask the kids what they\'d miss', at=W(119, 'ask') - 0.1),
                    dict(s='Flights home in the budget', at=W(120, 'flights') - 0.1)])], a0(118), a1(120))
vc(124, [dict(type='clipboard', at=a0(124), x=560, y=110, w=800, h=880, title='MY TUESDAY',
               lines=[dict(s='Write down your own Tuesday', at=W(124, 'write') - 0.1), dict(s='Dinner with: ______', at=W(124, 'who', 1) - 0.1), dict(s='Call when sick: ______', at=W(124, 'call') - 0.1)])])
# ---------- CLOSE
fourp_orbs(131)
c = a0(133) + 0.2
vc(133, [T('YOUR NUMBER, TONIGHT', a0(133), 960, 200, 46, color=DIM),
         dict(type='rows', x=460, y=380, gap=150, w=1000, size=66, rule=True, rows=[dict(s='What your home would sell for', at=a0(133) - 0.0, v=''), dict(s='− what you owe', at=W(133, 'owe', 1, 0.2), tcolor=RED),
              dict(s='− 6%', at=W(133, 'six', 1, 0.5), tcolor=RED), dict(s='= how much choice you have', at=W(133, 'left', 1, 0.9), tcolor=GOLD)])])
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
# subscribe + bell prompt (~2 min in, on a front presenter shot) and the disclaimer (early, over the opening)
BELL = round(a0(27) + 0.4, 2)
DISCLAIMER = dict(t0=round(a0(3) + 0.2, 2), t1=round(a0(3) + 7.2, 2), str='Disclaimer: this video is for education and entertainment only and is not financial advice. The numbers are examples, returns are not guaranteed, and past results do not predict future ones. Do your own research or talk to a licensed financial professional before you invest.')
ENDCARD = dict(t0=round(S[max(S)]['c1'], 2), dur=8.0)   # owner's Subscribe or Follow card, full screen, after the last line
json.dump(dict(duration=S[max(S)]['c1'], images=images, cards=sorted(cards, key=lambda c: c['t0']), overlays=overlays, captions=[], thoughts=thoughts, fadeout=None,
               bell=BELL, disclaimer=DISCLAIMER, endcard=ENDCARD),
          open(f'{ROOT}/build/scenes.json', 'w'))
print(len(cards), "cards", len(overlays), "overlays", "fallback words:", MISS)

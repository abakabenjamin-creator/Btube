"""Graphic cards for 'Six Truths About Compound Interest' — MAIN MONK DNA, Monk 1 visual model.
Every element is anchored to the spoken word (Whisper word times inside each shot).  -> build/scenes.json
Red = money lost / Rich's costs, gold = the key number (black text on gold), green = Freedom's money growing."""
import json, re
ROOT = '/home/user/Btube/penny'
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

# ======================= MONK 2 helpers
def wl(n, spec, f0=0.1):   # spec: list of (display, anchor word, nth, key) -> word objects timed to speech
    out = []
    for i, it in enumerate(spec):
        disp, anc = it[0], it[1]; nth = it[2] if len(it) > 2 else 1; key = it[3] if len(it) > 3 else False
        out.append(dict(s=disp, t=round(W(n, anc, nth, f0 + 0.08 * i), 2), key=key))
    return out
CHAP = {}   # n -> (number, colour, label) for badges
def chapter(n, num, color, line1, pill, label):
    a = a0(n); w = [dict(s=x, t=round(W(n, x.lower().strip(':'), 1, 0.3 + 0.08 * i), 2)) for i, x in enumerate(line1)]
    w += [dict(s=x, t=round(W(n, x.lower(), 1, 0.6 + 0.08 * i), 2), pill=True) for i, x in enumerate(pill)]
    c = card([dict(type='chapter', at=round(a + 0.05, 2), n=num, color=color, words=w)], a, a1(n), kind='chapter'); c['enter'] = 'tear'; c['glow'] = color
    CHAP[n] = (num, color, label)
def acro(n, m, title, letters, size=62):   # letters: (L, phrase, shot, anchor word[, nth])
    L = [dict(L=x[0], s=x[1], at=round(W(x[2], x[3], x[4] if len(x) > 4 else 1, 0.05) - 0.1, 2)) for x in letters]
    return vc(n, [dict(type='acro', at=a0(n), title=title, letters=L, size=size)], m)
def split2(n, at, lt, rt, lsub, rsub, rcol=GOLD):
    return [T(lt, at, 560, 560, 130, fam=POP), T(lsub, at + 0.1, 560, 660, 44, color=DIM), T('or', at + 0.2, 960, 560, 60, color=DIM),
            T(rt, at + 0.3, 1360, 560, 150, fam=POP, color=rcol), T(rsub, at + 0.4, 1360, 660, 44, color=DIM)]
def cap(n, s, at, until, y=930, size=64, color=WHITE): ov(at, until, [T(s, at, 960, y, size, fam=POP, color=color, shadow=True)])
def caps(n, items, y=930, size=64):   # b-roll captions, each on its word, until the next
    ts = [W(n, a, k if k else 1, 0.1 + 0.2 * i) for i, (s, a, k, c) in enumerate(items)]
    for i, (s, a, k, c) in enumerate(items):
        cap(n, s, ts[i] - 0.05, ts[i + 1] - 0.1 if i + 1 < len(items) else a1(n) - 0.05, y, size, c)

# ======================= HOOK
caps(1, [('DOOR TO DOOR', 'door', 1, WHITE), ('GHANA', 'ghana', 0, GOLD), ('"THE KEROSENE SELLER IS HERE"', 'kerosene', 0, WHITE)])
caps(2, [('AMERICA AT 27', 'america', 0, WHITE)])
caps(3, [('RENT DUE', 'rent', 0, WHITE), ('EVERY SINGLE MONTH', 'every', 0, GOLD)])
caps(4, [('ONE PAYCHECK JOB', 'paycheck', 0, WHITE), ('AFTER ANOTHER', 'after', 0, WHITE)])
vc(6, [dict(type='stmt', at=a0(6), size=110, fam=POP, lines=[wl(6, [('SIX', 'six', 1, True), ('TRUTHS', 'truths')]), wl(6, [('COMPOUND', 'compound'), ('INTEREST', 'interest')])]),
       T('what your money does while you sleep', W(6, 'sleep', 1, 0.8) - 0.6, 960, 860, 50, color=DIM)])
BEN = [('START WITH LESS', 'start'), ('STOP FEEDING THE BANK', 'stop'), ('WORRY LESS', 'worry'), ('A HEAD START', 'head')]
caps(7, [(s, a, 0, GOLD if i == 3 else WHITE) for i, (s, a) in enumerate(BEN)])
MAP = ['Doubling\nlooks boring', 'Early\nbeats more', 'Pick\nyour side', 'Leave it\nalone', 'Waiting has\na price', 'People\ncompound too']
vc(8, [dict(type='tiles', at=a0(8), title='SIX TRUTHS', items=[dict(label=l, at=round(a0(8) + 0.1 + 0.18 * i, 2)) for i, l in enumerate(MAP)])])
# ======================= BRIDGE
vc(12, [T('RENT IN GHANA', a0(12), 960, 300, 46, color=DIM), T('PAID UP FRONT', W(12, 'up'), 960, 520, 110, fam=POP),
        GT('2 YEARS', W(12, 'two', 1, 0.6), 960, 720, 90), T('sometimes', W(12, 'sometimes', 1, 0.85), 960, 850, 46, color=DIM)])
cap(13, 'ANOTHER BILL', W(13, 'another', 1, 0.6) - 0.05, a1(13) - 0.05, 930, 70, GOLD)
caps(19, [('CHECK THE COUCH', 'couch', 0, WHITE), ('CHECK THE CAR', 'car', 0, WHITE)])
caps(20, [('PAPER', 'paper', 0, WHITE), ('+ PEN', 'pen', 0, GOLD)])
vc(23, [T('WHICH ONE?', a0(23), 960, 260, 46, color=DIM)] + split2(23, W(23, 'million', 1, 0.3) - 0.2, '$1,000,000', '1¢', 'today', '') +
       [T('×2 every day · 30 days', W(23, 'doubles', 1, 0.7), 1360, 660, 46, color=GOLD)])
# ======================= 1 DOUBLING
chapter(25, 1, 'gold', ['DOUBLING', 'LOOKS'], ['BORING'], 'DOUBLING LOOKS BORING')
vc(29, [T('DAY 10', a0(29), 960, 330, 70, fam=POP, color=DIM), BIG('$5.12', W(29, 'five', 1, 0.35) - 0.1, 600, 220, WHITE), T('not even lunch', W(29, 'lunch', 1, 0.8) - 0.3, 960, 790, 60)])
vc(30, [T('DAY 20', a0(30), 960, 330, 70, fam=POP, color=DIM), NUM(W(30, 'five', 1, 0.3) - 0.1, 5243, y=600, size=220, frm=5, dur=0.9, fmt='money'),
        T('holding it a little tighter', W(30, 'tighter', 1, 0.8) - 0.6, 960, 790, 56)])
vc(31, [T('DAY 30', a0(31), 960, 330, 70, fam=POP, color=DIM), NUM(a0(31) + 0.3, 5368709, y=620, size=200, frm=5243, dur=1.6, fmt='money', color=GOLD)])
vc(41, [T('THE STUDY', a0(41), 960, 220, 46, color=DIM), T('Florida lottery winners', W(41, 'lottery') - 0.1, 960, 400, 90, fam=POP),
        GT('$50,000 – $150,000', W(41, 'fifty', 1, 0.6) - 0.1, 960, 580, 80),
        SRC('Hankins, Hoekstra & Skiba · "The Ticket to Easy Street?" · Review of Economics and Statistics, 2011', a0(41) + 0.3)])
# 42-43: pattern only (not exact data): big winners below small winners at first, above them a few years later
vc(42, [T('BANKRUPTCY · BIG WINS vs SMALL WINS', a0(42), 960, 200, 46, color=DIM),
        dict(type='chart', at=a0(42) + 0.2, dur=D(42) + D(43) - 1.0, years=5, max=10, x=330, y=280, w=1300, h=520, grid=[], xticks=[0, 1, 2, 3, 4, 5],
             series=[dict(ys=[2, 2.6, 3.2, 3.8, 4.3, 4.7], color='rgba(255,255,255,0.55)', label=False), dict(ys=[2, 1.2, 1.6, 4.4, 6.0, 6.8], color=GOLD, label=False)]),
        T('small wins', a0(42) + 0.6, 1660, 520, 40, align='left', color=DIM), T('big wins', W(42, 'fewer', 1, 0.3), 700, 760, 44, color=GOLD),
        T('a few years later', W(43, 'later', 1, 0.4), 1300, 330, 44, color=RED), T('pattern only, not exact data', a0(42) + 0.3, 960, 980, 30, color=DIM)], 43)
acro(47, 49, 'PAY YOURSELF', [('P', 'Put some away first', 47, 'p'), ('A', 'Allow it to grow', 48, 'a'), ('Y', 'Your growth is what you spend', 49, 'y')])
cap(52, 'DOUBLES EVERY DAY = HOLD YOUR WALLET', W(52, 'promises', 1, 0.6) - 0.4, a1(52) - 0.05, 930, 58, RED)
vc(53, [T('AT 8% A YEAR', a0(53), 960, 300, 60, fam=POP, color=DIM), T('×2', W(53, 'doubles', 1, 0.5) - 0.1, 960, 560, 220, fam=POP, color=GREENL),
        GT('ABOUT 9 YEARS', W(53, 'nine', 1, 0.8) - 0.1, 960, 760, 80), T('72 ÷ 8 = 9', W(53, 'nine', 1, 0.8) + 0.3, 960, 880, 44, color=DIM)])
# ======================= 2 EARLY
chapter(58, 2, 'green', ['EARLY', 'BEATS'], ['MORE'], 'EARLY BEATS MORE')
vc(59, [dict(type='charcard', at=W(59, 'rich') - 0.1, x=560, y=440, w=640, h=200, color=RED, name='Rich', lines=[]),
        dict(type='charcard', at=W(59, 'freedom') - 0.1, x=1360, y=440, w=640, h=200, color=GOLD, name='Freedom', lines=[]), T('TWO FRIENDS', a0(59), 960, 220, 46, color=DIM)])
AX = dict(x=300, w=1320, a0=25, a1=65)
fb = lambda at, stop=True: dict(type='span', at=round(a0(60), 2), x=AX['x'], y=430, w=AX['w'], h=80, a0=25, a1=65, ticks=[],
                               bars=[dict(**{'from': 25}, to=35, color=GOLD, at=round(at, 2), dur=0.9, label='FREEDOM', lcolor=GOLD)])
vc(60, [T('AGE', a0(60), 960, 300, 44, color=DIM), fb(W(60, 'twenty', 1, 0.2)), GT('$200 / month', W(60, 'two', 1, 0.45) - 0.1, 960, 760, 64), T('stops at 35', W(60, 'stops', 1, 0.85), 630, 590, 44, color=WHITE)])
vc(61, [fb(a0(60)), dict(type='span', at=a0(61), x=AX['x'] + 330, y=430, w=990, h=80, a0=35, a1=65, ticks=[], bars=[dict(**{'from': 35}, to=65, color='rgba(255,255,255,0.14)', at=a0(61), dur=0.8, label='$0 added', lcolor=WHITE, dash=True)]),
        T('not another dollar', a0(61) + 0.3, 960, 760, 60)])
caps(62, [('NICE CAR', 'car', 0, WHITE), ('NICE WATCH', 'watch', 0, WHITE)])
vc(64, [fb(a0(64) - 9), dict(type='span', at=a0(64), x=AX['x'], y=600, w=AX['w'], h=80, a0=25, a1=65, ticks=[25, 35, 45, 55, 65],
             bars=[dict(**{'from': 35}, to=65, color=RED, at=round(W(64, 'thirty', 1, 0.2), 2), dur=1.6, label='RICH · 30 years', lalign='in')])])
vc(65, hbars([dict(label='Rich', at=a0(65), segs=[dict(v=72000, color=RED)], valueStr='$72,000'), dict(label='Freedom', at=a0(65) + 0.3, segs=[dict(v=24000, color=GOLD)], valueStr='$24,000')],
             72000, 430, 240, 'MONEY PUT IN', a0(65)) + [GT('3× MORE', W(65, 'three', 1, 0.4), 960, 900, 70)])
vc(68, [T('BOTH EARN', a0(68), 960, 330, 46, color=DIM), BIG('8%', W(68, 'eight', 1, 0.5) - 0.1, 620, 260, GREENL), T('a year', W(68, 'year', 1, 0.8), 960, 780, 60)])
vc(70, hbars([dict(label='Rich', at=W(70, 'rich', 1, 0.3), segs=[dict(v=298000, color=RED)], valueStr='$298,000'),
              dict(label='Freedom', at=a0(71) + 0.2, segs=[dict(v=400000, color=GREEN)], valueStr='$400,000', vcolor=GOLD)], 400000, 430, 240, 'AT 65', a0(70)) +
     [T('stopped 30 years ago', W(71, 'stopped', 1, 0.4), 960, 900, 50, color=DIM)], 71)
NOW = [('N', 'Name your number', 76, 'n'), ('O', 'On autopilot', 77, 'o'), ('W', 'Wait', 79, 'w')]
acro(76, None, 'NOW', NOW); acro(77, None, 'NOW', NOW); acro(79, None, 'NOW', NOW)
# ======================= 3 SIDE
chapter(82, 3, 'red', ['PICK', 'YOUR'], ['SIDE'], 'PICK YOUR SIDE')
cap(85, '"GO AND GET A CREDIT CARD"', W(85, 'credit', 1, 0.5) - 0.3, a1(85) - 0.05, 930, 60)
cap(87, 'CREDIT HISTORY: NONE', W(87, 'history', 1, 0.8) - 0.4, a1(87) - 0.05, 930, 70, RED)
vc(92, [T('YOU OWE', a0(92), 960, 280, 46, color=DIM), BIG('$5,000', W(92, 'five', 1, 0.3) - 0.1, 500, 180), GT('21% INTEREST', W(92, 'twenty', 1, 0.75) - 0.1, 960, 680, 80)])
vc(93, [T('YOU PAY', a0(93), 960, 280, 46, color=DIM), BIG('$100 / month', W(93, 'hundred', 1, 0.3) - 0.1, 520, 150), T('and never use the card again', W(93, 'never', 1, 0.6), 960, 700, 56)])
vc(94, [T('IT TAKES', a0(94), 600, 330, 46, color=DIM), dict(NUM(W(94, 'ten', 1, 0.3) - 0.2, 10, y=560, size=200, frm=0, dur=0.8, fmt='plain'), x=600), T('years', W(94, 'years', 1, 0.45), 600, 660, 50),
        T('YOU PAY BACK', W(94, 'pay', 1, 0.6), 1320, 330, 46, color=DIM), dict(NUM(W(94, '$12', 1, 0.8) - 0.6, 12000, y=560, size=170, dur=0.8, fmt='money', color=RED), x=1320),
        T('for $5,000 borrowed', W(94, '$12', 1, 0.8), 1320, 660, 44, color=DIM)])
def paper(at, els): return [dict(type='rect', at=at, x=460, y=170, w=1000, h=760, color='#F4F1EA', r=18, dur=0.3)] + els
PL = lambda at: dict(type='rect', at=round(at, 2), x=958, y=230, w=5, h=640, color='#222222', r=2, grow='y', dur=0.6)
vc(98, paper(a0(98), [PL(W(98, 'line', 1, 0.4) - 0.1)]))
vc(99, paper(a0(99), [PL(a0(99)), T('C = COMPARE', W(99, 'compare', 1, 0.2), 960, 130, 50, fam=POP, color=GOLD),
        T('EARNING', W(99, 'earning', 1, 0.5), 710, 320, 56, fam=POP, color=GREEN), T('my money', W(99, 'earning', 1, 0.5) + 0.1, 710, 380, 36, color='#555555'),
        T('COSTING', W(99, 'costing', 1, 0.85), 1210, 320, 56, fam=POP, color=RED), T('my debt', W(99, 'costing', 1, 0.85) + 0.1, 1210, 380, 36, color='#555555')]))
vc(101, paper(a0(101), [PL(a0(101)), T('EARNING', a0(101), 710, 320, 56, fam=POP, color=GREEN), T('COSTING', a0(101), 1210, 320, 56, fam=POP, color=RED),
        T('4%', W(101, 'numbers', 1, 0.3), 710, 600, 150, fam=POP, color='#222222'), T('21%', W(101, 'numbers', 1, 0.3) + 0.3, 1210, 600, 150, fam=POP, color=RED),
        GT('START HERE', W(101, 'start', 1, 0.85) - 0.1, 1210, 800, 56)]))
CUT = [('C', 'Compare', 99, 'compare'), ('U', 'Unload', 102, 'unload'), ('T', 'Transfer', 103, 'transfer')]
vc(102, [dict(type='acro', at=a0(102), title='CUT IT', letters=[dict(L=x[0], s=x[1], at=round(W(x[2], x[3], 1, 0.05) - 0.1, 2)) for x in CUT], size=62, x=360),
         T('highest interest first', W(102, 'highest', 1, 0.5), 1300, 700, 46, color=RED), T('minimum on the rest', W(102, 'minimum', 1, 0.8), 1300, 790, 46, color=DIM)])
vc(103, [dict(type='acro', at=a0(103), title='CUT IT', letters=[dict(L=x[0], s=x[1], at=round(W(x[2], x[3], 1, 0.05) - 0.1, 2)) for x in CUT], size=62, x=360),
         T('same payment → to yourself', W(103, 'yourself', 1, 0.85) - 0.5, 1300, 790, 46, color=GREENL)])
# ======================= 4 ALONE
chapter(108, 4, 'gold', ['LEAVE', 'IT'], ['ALONE'], 'LEAVE IT ALONE')
PH = f'file://{ROOT}/assets/people/'; images.append(PH + 'ronald_read_face.jpg')
card([dict(type='photo', fit='full', cx=960, src=PH + 'ronald_read_face.jpg', at=a0(109), x=0, y=0, w=1920, h=1080, dur=D(109), credit='Photo: estate of Ronald Read / AP'),
      dict(type='shade', at=a0(109)), dict(type='namepill', at=round(W(109, 'ronald') - 0.1, 2), x=90, y=930, name='Ronald Read', role='Brattleboro, Vermont', color=GOLD)], a0(109), a1(109), kind='receipt')
caps(110, [('GAS STATION · 25 YEARS', 'gas', 0, WHITE), ('JANITOR · 17 MORE', 'janitor', 0, WHITE)])
caps(111, [('RONALD READ · DROVE A USED CAR', 'used', 0, WHITE), ('COAT HELD WITH SAFETY PINS', 'held', 0, GOLD)])
ov(a0(111), W(111, 'held') - 0.05, [T('Photo: Kristopher Radder / Brattleboro Reformer via AP, 2011', a0(111), 1880, 1060, 20, align='right', weight=600, color='rgba(255,255,255,0.7)')])
vc(114, [T('HE DIED IN', a0(114), 960, 320, 46, color=DIM), BIG('2014', W(114, 'two', 1, 0.3) - 0.1, 560, 200), T('at 92', W(114, 'ninety', 1, 0.75) - 0.1, 960, 720, 80, fam=POP)])
vc(115, [T('THEN PEOPLE FOUND OUT', a0(115), 960, 300, 46, color=DIM), NUM(W(115, 'eight', 1, 0.5) - 0.3, 8000000, y=600, size=200, frm=0, dur=1.2, fmt='money', color=GOLD),
         T('a lot of it in stocks', W(115, 'stocks', 1, 0.85) - 0.4, 960, 780, 60), T('close to', W(115, 'close', 1, 0.4), 960, 420, 46, color=DIM)])
caps(116, [('LOCAL HOSPITAL', 'hospital', 0, WHITE), ('+ THE LIBRARY', 'library', 0, GOLD)])
SAT = [('S', 'Select', 122, 'select'), ('A', '', 122, 'select'), ('I', 'Invest every month', 125, 'invest'), ('T', 'Trust the time', 126, 'trust')]
SAT = [('S', 'Select', 122, 'select'), ('A', '', 125, 'invest'), ('T', 'Trust the time', 126, 'trust')]
# the script spells SAT as S / I / T: show S, I (invest), T so the letters match his words
SATL = [('S', 'Select', 122, 'select'), ('I', 'Invest every month', 125, 'invest'), ('T', 'Trust the time', 126, 'trust')]
acro(122, None, 'HE SAT', SATL)
vc(123, [T('ONE SIMPLE FUND', a0(123), 960, 220, 56, fam=POP), dict(type='squares', at=W(123, 'hundreds', 1, 0.7) - 0.4, n=300, cols=30, size=26, gap=8, x=450, y=330, color=GREEN, dur=1.2),
         T('hundreds of companies', W(123, 'companies', 1, 0.9) - 0.2, 960, 760, 52)])
acro(125, None, 'HE SAT', SATL); acro(126, None, 'HE SAT', SATL)
# ======================= 5 WAITING (heavy: presenter-led, no graphics on him)
chapter(130, 5, 'green', ['WAITING', 'HAS'], ['A', 'PRICE'], 'WAITING HAS A PRICE')
vc(139, [dict(type='stmt', at=a0(139), size=96, fam=POP, lines=[wl(139, [('EVERYTHING', 'everything'), ('HAS', 'has'), ('TWO', 'two', 1, True), ('PRICES', 'prices', 1, True)]),
                                                               wl(139, [('the', 'one'), ('tag', 'tag')]), wl(139, [('what', 'what'), ('it', 'money'), ('could', 'could'), ('become', 'become', 1, True)])])])
WAIT = [('W', 'Who is it for?', 142, 'who'), ('A', 'In 30 days?', 143, 'am'), ('I', 'In 20 years?', 144, 'if'), ('T', 'Then decide', 145, 'then')]
acro(142, 145, 'WAIT', WAIT)
q = a0(151); card([dict(type='stmt', at=q, size=100, fam=POP, lines=[wl(151, [('You', 'you'), ('can', 'can'), ('earn', 'end'), ('the', 'the'), ('money', 'money'), ('again.', 'again')]),
                                                                  wl(151, [("You", 'you', 2), ("can't", 'cant'), ('earn', 'end', 2), ('the', 'the', 2), ('year.', 'year', 1, True)])])], q, a1(151), kind='clear')
# ======================= 6 PEOPLE
chapter(153, 6, 'red', ['PEOPLE'], ['COMPOUND', 'TOO'], 'PEOPLE COMPOUND TOO')
caps(154, [("MOM'S SHOP · GHANA", 'shop', 0, WHITE), ('BUTTONS', 'buttons', 0, GOLD), ('FABRIC', 'fabric', 0, GOLD), ('SEWING SUPPLIES', 'sewing', 0, GOLD)])
caps(155, [('WRITING IT DOWN', 'writing', 0, WHITE)])
caps(158, [('LEARNED TO SEW', 'sew', 0, GOLD)])
caps(160, [('KEROSENE', 'kerosene', 0, WHITE)])
cap(161, '"THE KEROSENE SELLER IS HERE"', W(161, 'shouting', 1, 0.6) - 0.1, a1(161) - 0.05, 930, 60)
MOM = [('M', 'Model it', 167, 'model'), ('O', 'Open the door', 168, 'open'), ('M', 'More than once', 169, 'more')]
acro(167, 169, "MOM", MOM)
caps(170, [('LET THEM SEE YOU PAY A BILL', 'pay', 0, WHITE), ('LET THEM HOLD THE PEN', 'let', 2, GOLD)])
# ======================= CLOSE
vc(174, split2(174, a0(174), '$1,000,000', '1¢', '', 'that penny'))
# ======================= SIDE view: his words rise beside him (locked DNA); badges; bell; disclaimer; end card
thoughts = []
for n, o in S.items():
    if o['ang'] != 'S': continue
    wlst = [w for w in ws(n) if w['s'] < o['c1'] - 0.1]
    if not wlst: continue
    words = [dict(w=w['w'].strip(), t=round(w['s'], 2), key=bool(re.match(r'[$]?\d', w['w'].strip())) or w['w'].strip().endswith('?')) for w in wlst]
    if len(words) > 9: words = words[-9:]
    thoughts.append(dict(t0=round(o['c0'], 2), t1=round(o['c1'], 2), x0=80, y0=540, maxw=640, words=words))
ks = sorted(CHAP); END = 173
badges = [dict(t0=round(a1(k), 2), t1=round(a0(ks[i + 1]) if i + 1 < len(ks) else a0(END), 2), n=CHAP[k][0], color=CHAP[k][1], label=CHAP[k][2]) for i, k in enumerate(ks)]
BELL = round(a0(36) + 0.5, 2)
DISCLAIMER = dict(t0=round(a0(10) + 0.2, 2), t1=round(a0(10) + 7.2, 2), str='Disclaimer: this video is for education and entertainment only and is not financial advice. The numbers are examples, returns are not guaranteed, and past results do not predict future ones. Do your own research or talk to a licensed financial professional before you invest.')
ENDCARD = dict(t0=round(S[max(S)]['c1'], 2), dur=8.0)
json.dump(dict(duration=S[max(S)]['c1'], images=images, cards=sorted(cards, key=lambda c: c['t0']), overlays=overlays, captions=[], thoughts=thoughts, badges=badges, fadeout=None,
               bell=BELL, disclaimer=DISCLAIMER, endcard=ENDCARD), open(f'{ROOT}/build/scenes.json', 'w'))
print(len(cards), "cards", len(overlays), "overlays", len(badges), "badges", "fallback words:", MISS)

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

# ---------- HOOK
vc(1, [T('YOUR OWN MONEY · FIRST $100,000', a0(1) + 0.1, 960, 400, 40, color=DIM), NUM(a0(1) + 0.15, 66500, color=GOLD, size=230, dur=1.4)])
vc(3, hbars([dict(label='1st $100,000', at=a0(3), segs=[dict(v=66500, color=YOU), dict(v=33500, color=GROW)], valueStr='$66,500 yours'),
             dict(label='2nd $100,000', at=wt(3, 'only'), segs=[dict(v=37000, color=YOU), dict(v=63000, color=GROW)], valueStr='$37,000 yours', vcolor=GOLD)], 100000, 430, 260, 'HOW MUCH OF IT IS YOUR MONEY', a0(3)) +
      [T('{■} your money    [■] growth', a0(3) + 0.4, 960, 900, 40, color=DIM)])
vc(5, [T('1ST $100,000', a0(5), 560, 400, 50, color=DIM), T('2ND $100,000', a0(5), 1360, 400, 50, color=DIM),
       GT('$500 / month', wt(5, 'five'), 560, 560, 70), GT('$500 / month', wt(5, 'five') + 0.2, 1360, 560, 70),
       T('=', wt(5, 'five') + 0.3, 960, 585, 110), T("Nothing changed", wt(5, 'change'), 960, 800, 64, color=WHITE)])
vc(7, [dict(type='calflip', at=a0(7), x=960, y=560, labels=[str(k) for k in range(1, 15)] + ['?'], step=round((wt(7, 'actual') - a0(7)) / 15, 3))])
# ---------- STORY
vc(14, [dict(type='rect', at=a0(14), x=200, y=340, w=720, h=400, color='rgba(255,255,255,0.05)', r=34), dict(type='rect', at=a0(14) + 0.15, x=1000, y=340, w=720, h=400, color='rgba(255,255,255,0.05)', r=34),
        T('TWO FRIENDS', a0(14), 960, 250, 56),
        dict(type='charcard', at=wt(14, 'rich') - 0.1, x=560, y=540, w=720, h=400, color=RED, name='Rich', lines=[]), dict(type='figure', at=wt(14, 'rich'), x=560, y=700, h=230, color=RED),
        dict(type='charcard', at=wt(14, 'freedom') - 0.1, x=1360, y=540, w=720, h=400, color=GREEN, name='Freedom', lines=[]), dict(type='figure', at=wt(14, 'freedom'), x=1360, y=700, h=230, color=GREENL)])
rows16 = [['Into', 'S&P 500 index fund'], ['Every', 'Month'], ['Starts', 'Today']]
vc(16, [app(620, 'Rich · recurring', '$500', 'every month', rows16, a0(16)), app(1300, 'Freedom · recurring', '$500', 'every month', rows16, wt(16, 'each'))])
gs = [100, 112, 104, 123, 131, 117, 140, 158, 149, 176, 197]
vc(19, [T('━ the real market', a0(19), 760, 950, 40, color=WHITE), T('[━ 7% a year, smooth]', a0(19) + 0.6, 1200, 950, 40, color=WHITE),
        dict(type='chart', at=a0(19), dur=a1(19) - a0(19) - 0.4, years=10, max=220, x=330, y=250, w=1300, h=560, grid=[], xticks=[0, 5, 10],
             series=[dict(ys=gs, color='rgba(255,255,255,0.75)', fill='rgba(0,0,0,0)', label=False), dict(ys=[100 * 1.07 ** k for k in range(11)], color=GREENL, label=False)])])
c = a0(21) + 0.2; e6 = wt(21, 'six')
vc(21, [calc(620, 540, typed('500', c, c + 0.4) + [(c + 0.6, '×')] + typed('12', c + 0.8, c + 1.0) + [(e6 - 0.1, '=')], a0(21), 0.95, GOLD),
        T('EACH OF THEM', a0(21) + 0.2, 1320, 420, 50, color=DIM), BIG('$6,000', e6, 620, 160, RED).__or__({'x': 1320}), T('in year one', e6 + 0.3, 1320, 720, 50)])
vc(23, [bal(960, a0(23), '$6,196', 'after year one', [dict(k='You put in', v='$6,000'), dict(k='Growth', v='+$196', color=GREENL, hi=True)],
            dict(s='+$196', at=a0(23) + 0.3, sub='for the whole year', color=GOLD))])
vc(27, [BIG('$196', a0(27), 560, 230, GOLD), T('=', wt(27, 'week') - 0.3, 960, 700, 90, color=DIM), T('one week of groceries', wt(27, 'week'), 960, 850, 70)])
# ---------- THE EARLY YEARS
yb = [('Year 1', 196, a0(30) + 0.1), ('Year 2', 640, wt(30, 'year', 1)), ('Year 3', 1100, wt(30, 'year', 2)), ('Year 4', 1600, wt(30, 'year', 3))]
vc(30, [T('WHAT THE MONEY MAKES', a0(30), 960, 170, 46, color=DIM),
        dict(type='vbars', at=a0(30), x=460, y=300, w=1000, h=540, max=7000, ref=dict(v=6000, label='HE PUTS IN $6,000', color=RED, at=a0(30)),
             bars=[dict(label=l, v=v, at=round(t, 2), color=GROW, vlabel=f'${v:,}') for l, v, t in yb])])
vc(33, [T('THE ACCOUNT AFTER 4 YEARS', a0(33), 960, 330, 46, color=DIM),
        dict(type='split', at=a0(33), x=260, y=450, w=1400, h=180, fs=64, segs=[dict(v=24000, color=YOU, label='$24,000', sub='their own money', at=a0(33)), dict(v=3540, color=GROW, label='', sub='growth', at=a0(33) + 0.6)]),
        T('Their own money, looking back at them', wt(33, 'them'), 960, 860, 54)])
vc(35, [T('END OF YEAR 6', a0(35), 960, 400, 50, color=DIM), NUM(a0(35) + 0.3, 44500, y=640, size=230, color=GOLD, dur=round(dg(35, 1) - a0(35) + 0.2, 2)), T('each', dg(35, 1) + 0.4, 960, 760, 50)])
receipt(37, 'vanguard', a0(37), a1(37), 'Vanguard How America Saves 2026 via Fortune · median 401(k) balance $44,115 · ~5 million participants')
vc(43, [T('6 years  →  $44,000', a0(43), 960, 380, 80, fam=POP), T('$100,000  →  ?', wt(43, 'seven') - 0.6, 960, 560, 80, fam=POP),
        GT('7 or 8 more years?', wt(43, 'seven'), 960, 760, 76), T('That sounds like forever', a1(43) - 1.2, 960, 920, 48, color=DIM)])
# ---------- RICH STOPS
vc(48, [bal(960, a0(48), '$0', 'basement: finished', [dict(k='Balance', v='$44,500'), dict(k='Withdrawal', v='−$44,500', color=RED, hi=True, at=a0(48) + 0.5)])])
stp = [wt(53, 'counting'), wt(53, 'take'), wt(53, 'move')]
vc(53, [T('WHAT RICH EXPECTED', a0(53), 960, 160, 46, color=DIM),
        dict(type='tline', at=a0(53), x=360, y=260, w=1200, h=540, min=0, max=100000, pts=[dict(t=round(stp[0], 2), v=0), dict(t=round(stp[1], 2), v=44500), dict(t=round(stp[2], 2), v=89000, label='12 yrs · $89,000?', lcolor=GOLD)]),
        T('6 yrs · $44,500', stp[1] + 0.1, 1000, 640, 50, align='left', fam=POP), T('one step = one step', stp[2], 960, 920, 48, color=DIM)])
# ---------- YEAR ELEVEN
yb2 = [('Year 7', 3400, a0(60) + 0.1, '$3,400'), ('Year 8', 4000, dg(60, 2), '$4,000'), ('Year 9', 4900, wt(60, 'five'), '≈ $5,000'), ('Year 10', 5600, dg(60, 4), '$5,600')]
v60 = lambda at, show: dict(type='vbars', at=round(at, 2), x=460, y=300, w=1000, h=540, max=7000, ref=dict(v=6000, label='HE PUTS IN $6,000', color=RED, at=round(at, 2)),
                            bars=[dict(label=l, v=v, at=round(t if show else at, 2), color=GROW, vlabel=vl) for l, v, t, vl in yb2])
vc(60, [T('WHAT THE MONEY MAKES', a0(60), 960, 170, 46, color=DIM), v60(a0(60), True)])
vc(62, [T('COMING UP BEHIND HIM', a0(62), 960, 170, 46, color=GOLD), v60(a0(62), False)])
vc(65, [T('YEAR 11', a0(65), 960, 170, 50, color=WHITE),
        dict(type='vbars', at=a0(65), x=560, y=300, w=800, h=540, max=7000, bars=[dict(label='He puts in', v=6000, at=a0(65), color=YOU, vlabel='$6,000'), dict(label='The money makes', v=6450, at=dg(65, 1), color=GROW, vlabel='$6,450', vcolor=GOLD)])])
vc(67, [GT('YEAR 11', a0(67), 960, 470, 130), T('The money put in more than he did', a0(67) + 0.4, 960, 720, 60)])
vc(72, [T("FREEDOM'S ACCOUNT", a0(72), 960, 380, 46, color=DIM), NUM(a0(72) + 0.3, 100000, y=620, size=230, color=GOLD, dur=round(wt(72, 'crosses') + 0.8 - a0(72), 2)), T('11 years, 1 month', wt(72, 'years'), 960, 780, 66)])
vc(73, [T('THE FIRST $100,000', a0(73), 960, 330, 46, color=DIM),
        dict(type='split', at=a0(73), x=260, y=450, w=1400, h=180, total=100000, segs=[dict(v=66500, color=YOU, label='$66,500', sub='he put in', at=a0(73) + 0.1), dict(v=33500, color=GROW, label='$33,500', sub='growth', at=wt(73, 'growth'))])])
# ---------- THE SECOND 100K
r1 = dict(label='1st $100,000', at=a0(77), segs=[dict(v=133, color=YOU)], valueStr='11 years')
r2 = dict(label='2nd $100,000', at=wt(77, 'this'), segs=[dict(v=74, color=GOLD)], valueStr='6 yrs 2 mo', vcolor=GOLD)
vc(77, hbars([r1, r2], 133, 420, 230, 'HOW LONG EACH $100,000 TAKES', a0(77)))
vc(78, [T('THE SECOND $100,000', a0(78), 960, 330, 46, color=DIM),
        dict(type='split', at=a0(78), x=260, y=450, w=1400, h=180, total=100000, segs=[dict(v=37000, color=YOU, label='$37,000', sub='he put in', at=a0(78) + 0.1), dict(v=63000, color=GROW, label='$63,000', sub='growth', at=wt(78, 'growth'))])])
vc(79, hbars([{**r1, 'at': a0(79)}, {**r2, 'at': a0(79), 'vcolor': WHITE, 'segs': [dict(v=74, color=GROW)]},
              dict(label='3rd $100,000', at=wt(79, 'third'), segs=[dict(v=52, color=GROW)], valueStr='4 yrs 4 mo'),
              dict(label='4th $100,000', at=wt(79, 'fourth'), segs=[dict(v=38, color=GOLD)], valueStr='3 years', vcolor=GOLD)], 133, 280, 190, 'HOW LONG EACH $100,000 TAKES', a0(79)))
# ---------- YOUR NUMBER
vc(85, [T('WHERE IT FLIPS', a0(85), 960, 300, 46, color=DIM),
        dict(type='rows', x=360, y=520, gap=200, w=1200, size=76, rule=True, rows=[dict(s='$500 / month', v='≈ $87,000', at=a0(85) + 0.1), dict(s='$1,000 / month', v='≈ $175,000', at=wt(85, 'if'))])])
yrs = 14; flipX = 330 + 1300 * 10.4 / yrs
vc(88, [T('SAME YEAR FOR EVERYBODY', a0(88), 960, 170, 46, color=DIM),
        dict(type='chart', at=a0(88), dur=min(3.5, a1(88) - a0(88) - 1), years=yrs, max=bal_at(1000, yrs) * 1.05, x=330, y=250, w=1300, h=560, grid=[], xticks=[0, 5, 10],
             series=[dict(ys=[bal_at(m, k) for k in range(yrs + 1)], color=cl, label=False) for m, cl in ((1000, GREENL), (500, GREEN), (300, 'rgba(255,255,255,0.7)'))]),
        T('$1,000 / mo', a0(88) + 3.5, 1655, 290, 36, align='left', color=GREENL), T('$500 / mo', a0(88) + 3.5, 1655, 555, 36, align='left', color=GREENL), T('$300 / mo', a0(88) + 3.5, 1655, 662, 36, align='left', color=WHITE),
        dict(type='rect', at=wt(88, 'flips'), x=flipX - 4, y=250, w=8, h=560, color=GOLD, r=4, grow='y', dur=0.5), GT('FLIPS ≈ YEAR 10', wt(88, 'flips'), flipX, 940, 54)])
c = wt(92, 'multiply'); d = wt(92, 'two')
vc(92, [T('YOUR NUMBER', a0(92), 1320, 380, 50, color=DIM), T('monthly  ×  170', a0(92) + 0.3, 1320, 480, 70, fam=POP),
        calc(620, 540, typed('200', d, d + 0.4) + [(d + 0.6, '×')] + typed('170', d + 0.8, d + 1.2) + [(wt(92, 'thirty') - 0.15, '=')], a0(92), 0.95, GOLD),
        GT('$34,000', wt(92, 'thirty'), 1320, 700, 100)])
# ---------- MUNGER
MG = f'file://{ROOT}/assets/munger.jpg'; images.append(MG); q0 = wt(97, 'first')
vc(97, [dict(type='photo', src=MG, fit='full', cx=620, at=a0(97), dur=a1(97) - a0(97), credit='Photo: Nick Webb · CC BY 2.0'),
        dict(type='shade', at=a0(97)),
        dict(type='namepill', at=round(a0(97) + 0.2, 2), x=90, y=900, name='Charlie Munger', role='Berkshire Hathaway', color=GOLD),
        dict(type='para', at=round(q0, 2), x=1080, y=470, size=78, maxw=760, left=True, str='“The first *$100,000* is a {b****,} but you gotta do it.”'),
        dict(type='rule', at=round(q0, 2), x=1280, y=720, w=400)])
vc(103, [T('$100,000', a0(103), 540, 560, 120, fam=POP), T('in the 1990s', a0(103) + 0.2, 540, 680, 50, color=DIM), T('≈', wt(103, 'more'), 960, 560, 110, color=DIM),
         T('$200,000', wt(103, 'two'), 1380, 560, 120, fam=POP, color=GOLD), T('today', wt(103, 'two') + 0.3, 1380, 680, 50, color=WHITE)])
# ---------- THE OTHER WAY
vc(107, [T('$5,000', a0(107), 960, 360, 120, fam=POP), T('MARKET  −20%', wt(107, 'market'), 960, 520, 80, color=RED, fam=POP), BIG('−$1,000', wt(107, 'lose'), 760, 190, RED)])
vc(109, [T('$100,000', a0(109), 960, 330, 120, fam=POP), T('SAME DROP  −20%', a0(109) + 0.4, 960, 470, 70, color=RED, fam=POP), BIG('−$20,000', wt(109, 'twenty', 1), 700, 210, RED),
         T('more than 3 years of deposits', wt(109, 'more'), 960, 880, 60)])
vc(116, [GT('DEPOSITS: $0', a0(116) + 0.3, 360, 230, 46).__or__({'align': 'left'}),
         dict(type='tline', at=a0(116), x=360, y=300, w=1150, h=520, min=0, max=420000, pts=[dict(t=round(a0(116) + 0.2, 2), v=100000, label='$100,000'),
              dict(t=round(wt(116, 'ten'), 2), v=200000, label='$200,000', color=GREENL, fill=GREEN), dict(t=round(wt(116, 'twenty'), 2), v=400000, label='≈ $400,000', lcolor=GOLD, color=GREENL, fill=GREEN)]),
         T('today', a0(116) + 0.2, 360, 880, 36, color=DIM), T('10 years', wt(116, 'ten'), 935, 880, 36, color=DIM), T('20 years', wt(116, 'twenty'), 1510, 880, 36, color=DIM)])
vc(119, [bal(960, a0(119), '$6,196', 'Rich · year one, again', [dict(k='He put in', v='$6,000'), dict(k='Growth', v='+$196', color=GREENL, hi=True)],
             dict(s='+$196', at=wt(119, 'hundred'), sub='again', color=GOLD))])
vc(120, [T('THE BASEMENT COST', a0(120), 960, 330, 46, color=DIM), T('$44,000', a0(120) + 0.2, 960, 520, 150, fam=POP, color=RED),
         T('+', wt(120, 'also'), 960, 650, 90), T('6 YEARS', wt(120, 'six'), 960, 820, 150, fam=POP, color=RED)])
# ---------- GET THERE FASTER
vc(124, [T('YEAR ONE · GENIUS FUND', a0(124), 960, 330, 46, color=DIM), T('$196', a0(124) + 0.2, 700, 560, 140, fam=POP, color=DIM, strike=wt(124, 'double')),
         T('×2', wt(124, 'double'), 960, 560, 100, color=WHITE), T('$392', wt(124, 'double') + 0.3, 1240, 560, 140, fam=POP), GT('only +$200', wt(124, 'another'), 960, 800, 80)])
vc(127, [dict(type='clipboard', at=a0(127), x=560, y=110, w=800, h=880, title='MONEY LEAVING',
              lines=[dict(s='Gym you never go to', at=a0(127) + 0.1, strike=wt(127, 'app') - 0.2), dict(s='App you forgot about', at=wt(127, 'app'), strike=wt(127, 'other') - 0.1),
                     dict(s='App to cancel apps', at=wt(127, 'other'), strike=a1(127) - 0.6, color=RED)])])
vc(135, [T('$500', a0(135), 560, 580, 130, fam=POP, color=WHITE), T('+', a0(135) + 0.2, 790, 575, 100), T('$500', a0(135) + 0.3, 1020, 580, 130, fam=POP, color=GREENL),
         T('=', a0(135) + 0.5, 1240, 575, 100), T('$1,000', a0(135) + 0.6, 1500, 580, 130, fam=POP, color=GOLD), T('/ month', a0(135) + 0.7, 1500, 690, 46, color=DIM)])
vc(136, hbars([dict(label='$500 / month', at=a0(136), segs=[dict(v=133, color=RED)], valueStr='11 yrs 1 mo'),
               dict(label='$1,000 / month', at=wt(136, 'six'), segs=[dict(v=80, color=GREEN)], valueStr='6 yrs 8 mo', vcolor=GOLD)], 133, 430, 260, 'THE FIRST $100,000 TAKES', a0(136)))
vc(143, [T('6 YEARS  ×  12 MONTHS', a0(143), 960, 380, 50, color=DIM), NUM(a0(143) + 0.3, 72, y=640, size=260, color=GOLD, dur=round(wt(143, 'seventy') + 0.3 - a0(143), 2), fmt='plain'),
         T('chances to say no', wt(143, 'seventy') + 0.5, 960, 780, 66)])
receipt(147, 'sp500', a0(147), a1(147), 'The Motley Fool · S&P 500 1928–2025: 9.92% a year · 6.64% after inflation')
# ---------- CLOSE
y151 = [bal_at(500, k) for k in range(16)]
vc(151, [T('THE FIRST PART LOOKS LIKE THIS FOR EVERYBODY', a0(151), 960, 170, 42, color=DIM),
         dict(type='chart', at=a0(151), dur=a1(151) - a0(151) - 0.3, years=15, max=170000, x=330, y=250, w=1300, h=560, grid=[], xticks=[0, 5, 10, 15], series=[dict(ys=y151, color=GREENL, label=False)]),
         GT('$2,000', wt(151, 'two'), 480, 760, 46), GT('$40,000', wt(151, 'forty'), 900, 640, 46)])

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
BELL = round(a0(36) + 0.5, 2)
DISCLAIMER = dict(t0=round(a0(2) + 0.2, 2), t1=round(a0(2) + 7.2, 2), str='Disclaimer: this video is for education and entertainment only and is not financial advice. The numbers are examples, returns are not guaranteed, and past results do not predict future ones. Do your own research or talk to a licensed financial professional before you invest.')
ENDCARD = dict(t0=round(S[max(S)]['c1'], 2), dur=8.0)   # owner's Subscribe or Follow card, full screen, after the last line
json.dump(dict(duration=S[max(S)]['c1'], images=images, cards=sorted(cards, key=lambda c: c['t0']), overlays=overlays, captions=[], thoughts=thoughts, fadeout=None,
               bell=BELL, disclaimer=DISCLAIMER, endcard=ENDCARD),
          open(f'{ROOT}/build/scenes.json', 'w'))
print(len(cards), 'cards', len(overlays), 'overlays')

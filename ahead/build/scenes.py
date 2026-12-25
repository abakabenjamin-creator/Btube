"""All graphics for 'Get Ahead' (Monk 1 editing style, monk1/editing_style_prompt.md) -> build/scenes.json (engine format)
and the stock / presenter-layout timeline -> build/broll.json. Every element is anchored to the spoken word.
- Side view: avatar pushed left, his words come out of his mouth letter by letter (thoughts of 3-6 words).
- Front view: clean (no text); punch-ins on short reaction lines; graphics only full-screen or beside him.
- Voiceover: clean premium b-roll (no text on footage), numbers as full-screen animated cards, math on a phone calculator."""
import json, re, sys
ROOT = '/home/user/Btube/ahead'; sys.path.insert(0, f'{ROOT}/build')
from plan import KEY
E = json.load(open(f'{ROOT}/build/edl.json')); P = {p['i']: p for p in E['pieces']}
MOUTH = json.load(open(f'{ROOT}/build/mouth.json'))
F = '"Inter", sans-serif'; POP = 'pop'
def t0(i): return P[i]['words'][0]['t']
def t1(i): return P[i]['words'][-1]['e']
def lend(i): return P[i]['start'] + P[i]['out'] - P[i]['in_']
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def wt(i, word, nth=1, end=False, prefix=False):   # time a word is spoken in line i (exact word unless prefix)
    k = 0
    for w in P[i]['words']:
        if (norm(w['w']).startswith(norm(word)) if prefix else norm(w['w']) == norm(word)):
            k += 1
            if k == nth: return w['e'] if end else w['t']
    raise KeyError((i, word))
def sentences(i):
    out, cur = [], []
    for w in P[i]['words']:
        cur.append(w)
        if re.search(r'[.?!]$', w['w']): out.append(cur); cur = []
    if cur: out.append(cur)
    return out

cards, broll, overlays, sfx = [], [], [], []
def T(s, at, x, y, size=58, align='center', weight=700, **k): return dict(type='text', str=s, at=at, x=x, y=y, size=size, align=align, weight=weight, **k)
def PARA(s, at, x, y, size=80, maxw=1400, **k): return dict(type='para', str=s, at=at, x=x, y=y, size=size, maxw=maxw, fam=POP, weight=700, **k)
def card(els, a, b, kind='full', side=None, slide=False):
    c = dict(t0=round(a, 2), t1=round(b, 2), els=els, kind=kind)
    if side: c['side'] = side
    cards.append(c)
    if slide: SLIDES.append((round(a - 0.45, 2), round(a, 2), round(b, 2)))   # presenter slides left 0.45 s before the card lands beside him
    return c
SLIDES = []
def src_note(s, at): return T(s, at, 960, 1000, 26, weight=500, color='rgba(255,255,255,0.6)')
DIM = 'rgba(255,255,255,0.72)'
def calc(x, y, steps, at, scale=1.0, res_color=None):
    """phone calculator; steps = [(t, key)], display/expression replayed here so the engine just draws state"""
    seq, cur, expr, acc, op = [], '', '', None, None
    def ev(a, o, b):
        return a * b if o == '×' else a / b if o == '÷' else a + b if o == '+' else a - b
    def fmt(v):
        s = f'{v:,.2f}'.rstrip('0').rstrip('.'); return s
    for t, k in steps:
        if k.isdigit() or k == '.':
            cur += k; disp = f'{int(cur.split(".")[0]):,}' + ('.' + cur.split('.')[1] if '.' in cur else '')
        elif k in '×÷+−':
            v = float(cur) if cur else acc
            acc = ev(acc, op, v) if (acc is not None and op and cur) else v
            op = k; expr = f'{fmt(acc)} {k}'; cur = ''; disp = fmt(acc)
        elif k == '%':
            v = float(cur) / 100 * (acc if op in '×÷' and False else 1); cur = repr(v); disp = fmt(v * 100) + '%'
            expr += f' {fmt(v * 100)}%'
        elif k == '=':
            v = float(cur) if cur else acc
            if expr and not expr.endswith('%'): expr += f' {fmt(v)}'
            acc = ev(acc, op, v); expr += ' ='; disp = fmt(acc); cur = ''; op = None
        seq.append([round(t, 2), k, disp, expr])
    return dict(type='calc', at=at, x=x, y=y, sc=scale, seq=seq, rescolor=res_color)
def typed(s, a, b):   # keys of s spread evenly over [a, b]
    n = len(s); return [(a + (b - a) * k / max(1, n - 1), c) for k, c in enumerate(s)]

# =============== framework number cards (full screen, progress marker, entrance varies) ===============
FW = [(5, 'Know what *ahead* means', None, t0(5) - 0.1, wt(5, 'I') - 0.15),
      (11, 'Buy yourself some *room*', None, t0(11) - 0.1, lend(11) + 0.15),
      (17, 'Get good at something people *pay* for', None, t0(17) - 0.1, lend(17) + 0.15),
      (22, 'Own *something*', "Even if it's small.", t0(22) - 0.1, lend(22) + 0.15),
      (29, "The one I'm *fighting* with", None, t0(29) - 0.1, lend(29) + 0.15)]
for k, (i, title, sub, a, b) in enumerate(FW):
    els = [T(f'{k + 1} / 5', a + 0.1, 960, 330, 40, weight=600, color=DIM),
           dict(type='marks', at=a + 0.1, x=960, y=410, n=5, active=k + 1),
           PARA(title, a + 0.15, 960, 590, 104, 1500)]
    if sub: els.append(T(sub, wt(22, 'Even') - 0.1, 960, 800, 52, weight=600, color=DIM))
    card(els, a, b, kind='framework'); sfx.append(('whoosh', a))

# =============== principle cards (one design, white text, one yellow word, subtle hit) ===============
PR = [('If nobody ever saw me with this, | would I still *want* it?', wt(8, 'if') - 0.15, wt(8, 'Some') - 0.15),
      ('Build a small *cushion* first. | Then go after the debt.', wt(14, 'Build') - 0.15, lend(14) + 0.1),
      ("Then practice it on *purpose*, | even if it's thirty minutes a day.", wt(19, 'Then') - 0.15, lend(19) + 0.15),
      ("More of the thing that's *already working*.", wt(24, 'by') - 0.45, wt(24, 'not', 2) - 0.15),
      ("It has to be small enough | that you'll still do it | when you're *tired*.", wt(33, 'It', 2) - 0.15, lend(33) + 0.1)]
for s, a, b in PR:
    card([dict(type='rule', at=a + 0.05, x=960, y=360, w=90), PARA(s, a + 0.05, 960, 540, 84, 1380)], a, b, kind='principle')
    sfx.append(('hit', a))

# =============== proof numbers + math (full screen, on black) ===============
# ---- 3: the raise (Atlanta Fed) + calculator 50,000 x 3.4% = 1,700
a = wt(3, 'This') - 0.15
k3 = typed('50000', wt(3, 'fifty'), wt(3, 'thousand', end=True) - 0.1) + [(wt(3, "that's"), '×')] + \
     typed('3.4', wt(3, 'hold'), wt(3, 'on', end=True)) + [(wt(3, 'on', end=True) + 0.15, '%'), (wt(3, 'seventeen'), '=')]
card([T('The typical raise', a + 0.1, 170, 230, 52, align='left', weight=700, color=DIM),
      T('Same job', wt(3, 'stayed') - 0.2, 170, 340, 46, align='left', weight=700),
      dict(type='num', at=wt(3, 'three'), to=3.4, dec=1, suffix='%', x=170, y=480, size=150, align='left', color='#FFD400', fam=POP, dur=0.9),
      T('a year', wt(3, 'whole'), 170, 550, 44, align='left', weight=600, color=DIM),
      T('before taxes', wt(3, 'Before'), 1395, 958, 36, weight=600, color=DIM),
      T('Changed jobs', wt(3, 'changed'), 170, 690, 46, align='left', weight=700),
      dict(type='num', at=wt(3, 'four', 2) if False else wt(3, 'seven', 1) - 0.4, to=4.7, dec=1, suffix='%', x=170, y=820, size=110, align='left', fam=POP, dur=0.7),
      T('Nobody retires on 4.7%.', wt(3, 'nobody'), 170, 910, 44, align='left', weight=700),
      calc(1395, 520, k3, wt(3, 'fifty') - 0.5, 0.95, '#00A651'),
      src_note('Source: Atlanta Fed Wage Growth Tracker, September 2026 (3-month median)', a + 0.3)], a, lend(3) + 0.2)
sfx += [('tick', wt(3, 'three')), ('tick', wt(3, 'seventeen'))]
REVEALS = [wt(3, 'seventeen')]
# ---- 9: the goal study (Dominican University)
a, b = wt(9, 'She') - 0.15, wt(9, 'But') - 0.15
BX, BW = 900, 760
card([T('One goal study', a + 0.1, 960, 200, 56, weight=800),
      T('Just thought about it', wt(9, 'think'), 260, 392, 44, align='left', weight=700),
      dict(type='rect', at=wt(9, 'forty'), x=BX, y=345, w=BW * 0.43, h=64, color='rgba(255,255,255,0.9)', grow='x', dur=0.8, r=8),
      dict(type='num', at=wt(9, 'forty'), to=43, suffix='%', x=BX + BW * 0.43 + 24, y=400, size=60, align='left', dur=0.8, fam=POP),
      T('Wrote it, made a plan,', wt(9, 'Another'), 260, 545, 44, align='left', weight=700),
      T('weekly update to a friend', wt(9, 'sent'), 260, 605, 44, align='left', weight=700),
      dict(type='rect', at=wt(9, 'Seventy'), x=BX, y=525, w=BW * 0.76, h=64, color='#00A651', grow='x', dur=0.8, r=8),
      dict(type='num', at=wt(9, 'Seventy'), to=76, suffix='%', x=BX + BW * 0.76 + 24, y=580, size=60, align='left', dur=0.8, color='#00A651', fam=POP),
      T('One study. Four weeks. People graded themselves.', wt(9, 'Now'), 960, 780, 40, weight=600, color=DIM),
      T("Don't *marry* the number.", wt(9, 'marry') - 0.4, 960, 870, 54, weight=800),
      src_note('Source: Gail Matthews, Dominican University of California', a + 0.3)], a, b)
sfx += [('tick', wt(9, 'forty')), ('tick', wt(9, 'Seventy'))]
# ---- 12: the $400 emergency (Federal Reserve)
a = wt(12, 'If') - 0.15; th = wt(12, 'thirty')
dots = [dict(type='dot', at=th + 0.012 * k, x=330 + (k % 10) * 62, y=390 + (k // 10) * 52, r=19,
             color=('#E10600' if k >= 63 else 'rgba(255,255,255,0.85)')) for k in range(100)]
card([T('A *$400* emergency', a + 0.1, 960, 200, 72, weight=900),
      T('Cash, or a card you pay right off?', wt(12, 'cover'), 960, 290, 44, weight=600, color=DIM)] + dots +
     [T('{37} out of 100', th + 0.4, 1060, 560, 92, align='left', weight=900),
      T('adults: not completely', th + 0.8, 1060, 640, 48, align='left', weight=600),
      T("That's a tire.", wt(12, 'tire'), 1060, 790, 56, align='left', weight=800),
      T('Okay, two tires.', wt(12, 'Okay'), 1060, 870, 56, align='left', weight=800),
      src_note('Source: Federal Reserve, Economic Well-Being of U.S. Households in 2025', a + 0.3)], a, lend(12) + 0.2)
sfx.append(('thud', th + 0.4))
# ---- 20: thirty minutes a day + calculator 30 x 365 / 60 = 182.5
b = wt(20, 'And', 3) - 0.15; a = wt(20, 'thirty') - 0.15
k20 = typed('30', wt(20, 'Every'), wt(20, 'day', end=True) - 0.1) + [(wt(20, 'day', end=True), '×')] + \
      typed('365', wt(20, 'for'), wt(20, 'year', end=True) - 0.05) + [(wt(20, 'year', end=True) + 0.05, '÷')] + \
      typed('60', wt(20, "that's"), wt(20, 'more', end=True)) + [(wt(20, 'hundred'), '=')]
card([T('*30* minutes a day', a + 0.1, 170, 300, 76, align='left', weight=900),
      T('every day, for a year', wt(20, 'Every'), 170, 390, 48, align='left', weight=600, color=DIM),
      dict(type='num', at=wt(20, 'hundred') + 0.1, to=182, suffix='+', x=170, y=650, size=200, align='left', color='#00A651', dur=1.2, fam=POP),
      T('hours', wt(20, 'hours') - 0.2, 175, 740, 60, align='left', weight=700),
      T('On one thing.', wt(20, 'On', 2), 170, 880, 64, align='left', weight=900),
      calc(1395, 520, k20, wt(20, 'Every') - 0.5, 0.95)], a, b)
sfx += [('tick', wt(20, 'hundred') + 0.1)]
REVEALS.append(wt(20, 'hundred'))
# ---- 26: the Saturday math: 100 x 52 = 5,200, then side by side with the raise
a, b = wt(26, 'hundred') - 0.45, wt(26, 'And', 2) - 0.15
k26 = typed('100', wt(26, 'hundred'), wt(26, 'dollars', end=True)) + [(wt(26, 'Do'), '×')] + \
      typed('52', wt(26, 'for'), wt(26, 'year', end=True)) + [(wt(26, 'five'), '=')]
RW = 640
card([T('Clean one small office', a + 0.1, 170, 220, 52, align='left', weight=700, color=DIM),
      T('*$100* every Saturday', wt(26, 'hundred'), 170, 320, 72, align='left', weight=900),
      calc(1450, 520, k26, wt(26, 'hundred') - 0.2, 0.95, '#00A651'),
      T('Your Saturdays', wt(26, 'five'), 170, 525, 46, align='left', weight=800),
      dict(type='rect', at=wt(26, 'five'), x=170, y=550, w=RW, h=70, color='#00A651', grow='x', dur=1.0, r=8),
      dict(type='num', at=wt(26, 'five'), to=5200, prefix='$', x=170 + RW + 24, y=605, size=60, align='left', color='#00A651', fam=POP),
      T('before taxes, before soap', wt(26, 'Before'), 170, 680, 34, align='left', weight=600, color=DIM),
      T('The raise', wt(26, 'raise'), 170, 790, 46, align='left', weight=800),
      dict(type='rect', at=wt(26, 'Seventeen'), x=170, y=815, w=RW * 1700 / 5200, h=70, color='rgba(255,255,255,0.9)', grow='x', dur=0.8, r=8),
      dict(type='num', at=wt(26, 'Seventeen'), to=1700, prefix='$', x=170 + RW * 1700 / 5200 + 24, y=870, size=60, align='left', fam=POP),
      T('for a whole year of being good', wt(26, 'being') - 0.5, 170, 945, 34, align='left', weight=600, color=DIM)], a, b)
sfx += [('tick', wt(26, 'five')), ('tick', wt(26, 'Seventeen'))]
REVEALS.append(wt(26, 'five'))

# =============== graphics beside the presenter (front view; he slides left, card on the right) ===============
XR = 1430
# ---- 7: one year from now
a = wt(7, 'One') - 0.15
card([T('One year from now', a + 0.1, XR, 250, 54, weight=800),
      T('Successful', wt(7, 'successful'), XR, 370, 62, weight=800, color=DIM, strike=wt(7, 'what', 2) + 0.2),
      T('Something you can *point at*:', wt(7, 'Write', 2), XR, 490, 44, weight=600),
      T('[$2,000] in savings', wt(7, 'Two'), XR, 600, 56, weight=800),
      T('One credit card, [gone]', wt(7, 'One', 2), XR, 700, 56, weight=800),
      T('Home for dinner, 3 nights a week', wt(7, 'Home'), XR, 800, 50, weight=800)], a, lend(7) + 0.15, kind='beside', side='r', slide=True)
# ---- 15: how much - calculator 400 / 50 = 8, then 400 / 20 = 20
a = wt(15, 'Just') - 0.15
k15 = typed('400', wt(15, 'fifty') - 0.5, wt(15, 'fifty') - 0.05) + [(wt(15, 'fifty') + 0.05, '÷')] + typed('50', wt(15, 'dollars'), wt(15, 'week', end=True) - 0.1) + \
      [(wt(15, 'eight'), '='), (wt(15, 'You', 2) - 0.05, 'C')] + typed('400', wt(15, 'Do', 2) - 0.1, wt(15, 'twenty') - 0.25) + [(wt(15, 'twenty') - 0.1, '÷')] + \
      typed('20', wt(15, 'twenty'), wt(15, 'twenty', end=True)) + [(wt(15, 'twenty', 2), '=')]
card([T('Start with *$400*', a + 0.1, XR, 190, 62, weight=900),
      calc(XR, 590, k15, a + 0.2, 0.82),
      T('8 weeks', wt(15, 'eight'), XR - 330, 640, 44, weight=800, color='#00A651', until=wt(15, 'You', 2) - 0.1),
      T('20 weeks', wt(15, 'twenty', 2), XR - 330, 640, 44, weight=800, color='#00A651')], a, wt(15, 'But') - 0.15, kind='beside', side='r', slide=True)
sfx += [('tick', wt(15, 'eight')), ('tick', wt(15, 'twenty', 2))]
# ---- 19: contrast trio, rising in scale, last one yellow
a = wt(19, 'Fixing') - 0.15
card([T('Fixing the phone.', wt(19, 'Fixing'), XR, 400, 50, weight=700),
      T('Doing hair.', wt(19, 'Doing'), XR, 540, 70, weight=800),
      T('Filling out *forms*.', wt(19, 'Filling'), XR, 720, 92, weight=900)], a, wt(19, 'Pick') - 0.15, kind='beside', side='r', slide=True)
# ---- 34: recap - the five principle cards come back one by one and stack
REC = [('Know what *ahead* means', 'Know'), ('Buy yourself some *room*', 'Buy'), ('Get good at *one* thing', 'Get'),
       ('Own *something*', 'Own'), ('The *promise*', 'promise')]
a = wt(34, 'Know') - 0.35
card([dict(type='minicard', str=s, at=wt(34, cue) - 0.1, x=XR, y=250 + 150 * k, w=760, h=118, n=k + 1) for k, (s, cue) in enumerate(REC)],
     a, wt(34, 'See') - 0.15, kind='beside', side='r', slide=True)

# =============== source receipts: the real page, key line highlighted ===============
RC = f'file://{ROOT}/assets/receipts/'
PROOFS = []
def proof(name, label, a, b):
    PROOFS.append(name)
    cards.append(dict(t0=round(a, 2), t1=round(b, 2), kind='receipt', els=[
        dict(type='photo', src=RC + name + '.png', zsrc=RC + name + '_z.png', at=a, x=0, y=0, w=1920, h=1080, scroll=True, dur=b - a),
        T('Source: ' + label, a + 0.3, 960, 1035, 28, weight=600, color='rgba(255,255,255,0.85)')]))
proof('atl', 'Atlanta Fed, Wage Growth Tracker', wt(3, 'The') - 0.15, wt(3, 'This') - 0.2)
proof('matthews', 'Gail Matthews, Dominican University of California', wt(9, "There's") - 0.15, wt(9, 'She') - 0.2)
proof('shed', 'Federal Reserve: 63% could cover $400 with cash', t0(12) - 0.15, wt(12, 'If') - 0.2)
proof('index', 'Vanguard: what is an index fund?', wt(27, 'For') - 0.15, wt(27, 'goes') - 0.45)
cards.sort(key=lambda c: c['t0'])
for x, y in zip(cards, cards[1:]):
    if y['t0'] < x['t1']: x['t1'] = y['t0']
# entrances: never the same twice in a row (receipts open on their page scroll)
ENT = ['slide', 'zoom', 'wipe', 'flip', 'rise']; prev = None; k = 0
for c in cards:
    if c['kind'] == 'receipt': c['enter'] = 'fade'; continue
    while ENT[k % len(ENT)] == prev: k += 1
    c['enter'] = ENT[k % len(ENT)]; prev = c['enter']; k += 1
CARDW = [(c['t0'], c['t1']) for c in cards]

# =============== premium b-roll under the voiceover (clean, one clip per beat, no repeats) ===============
def roll(a, b, cid, over=False):
    d = dict(t0=round(a, 2), t1=round(b, 2), id=cid)
    if over: d['over'] = True
    broll.append(d)
s = lambda i, w, n=1, pf=False: wt(i, w, n, prefix=pf) - 0.1
roll(s(1, "I'd"), s(1, "I'm", 2), 2890, over=True)                         # the metaphor: recording this from a beach
roll(P[3]['start'] - 0.2, wt(3, 'The') - 0.15, 221)                        # so I went and looked it up
roll(P[9]['start'] - 0.2, wt(9, "There's") - 0.15, 4805)                     # and then tell somebody
roll(wt(9, 'But') - 0.15, lend(9) + 0.25, 4808)                            # a text message to a friend? come on
roll(P[20]['start'] - 0.2, wt(20, 'thirty') - 0.15, 28896)                 # thirty minutes sounds like nothing
roll(wt(20, 'And', 3) - 0.15, s(20, 'You', 1, True), 12524)                      # the beginning is going to be ugly
roll(s(20, 'You', 1, True), s(20, "Don't"), 41428)                               # you'll want to hide it
roll(s(20, "Don't"), lend(20) + 0.25, 48151)                               # look at what went wrong, do another one
roll(P[26]['start'] - 0.2, s(26, 'Say'), 46768)                           # let me show you
roll(s(26, 'Say'), wt(26, 'hundred') - 0.45, 914)                          # say you clean one small office
roll(wt(26, 'And', 2) - 0.15, s(26, 'I', 3) if False else s(26, 'mean'), 41859)   # and this one is just your Saturdays
roll(s(26, 'mean') - 0.1, s(26, 'But'), 223)                               # you'll miss your Saturdays
roll(s(26, 'But'), lend(26) + 0.1, 45706)                                  # that's the kind of math
roll(P[27]['start'] - 0.1, wt(27, 'For') - 0.15, 47214)                    # put it where it can grow
roll(wt(27, 'goes') - 0.45, s(27, 'some', 2), 47012)                          # it goes up, it goes down
roll(s(27, 'some', 2), s(27, 'So'), 47792)                                    # some years are ugly, no guarantee
roll(s(27, 'So'), s(27, 'But'), 15064)                                     # don't put your rent money in there
roll(s(27, 'But'), s(27, 'And', 5), 3649)                                  # the earlier you start, the more time
roll(s(27, 'And', 5), lend(27) + 0.25, 35811)                             # time is what I spent on shoes
ids = [x['id'] for x in broll]; assert len(ids) == len(set(ids)), 'repeated clip'
broll.sort(key=lambda x: x['t0'])
for x, y in zip(broll, broll[1:]):
    if y['t0'] < x['t1']: x['t1'] = y['t0']
broll = [x for x in broll if x['t1'] - x['t0'] > 0.3]

# disclaimer: one small still tag, high in frame, while he talks about the index fund
D0, D1 = wt(27, 'goes') - 0.1, wt(27, 'But') + 0.4
overlays.append(dict(t0=round(D0, 2), t1=round(D1, 2), panel=[90, 120, 610, 74], style='tag', els=[
    T('Education only, not financial advice', D0 + 0.1, 120, 168, 32, align='left', weight=700)]))
# cold open count: five small markers, high above his head
a = wt(4, 'five')
overlays.append(dict(t0=round(a, 2), t1=round(lend(4) - 0.4, 2), els=[dict(type='marks', at=a, x=960, y=70, n=5, active=0, stagger=0.12, small=True)]))
# close: comment bubble above his shoulder
a = wt(35, 'Then')
overlays.append(dict(t0=round(a, 2), t1=round(E['duration'] + 1.6, 2), els=[dict(type='bubble', at=a, x=1240, y=300, w=560,
    str='Tell me in the comments what you wrote.')]))

# =============== side view: pushed left, words spat out letter by letter ===============
PUSH = dict(s=1.25, ox=480, oy=60, dur=0.5)
import bisect
MT = [m[0] for m in MOUTH]
def mouth(src_t):
    k = min(len(MOUTH) - 1, max(0, bisect.bisect_left(MT, src_t)))
    m = MOUTH[k]; return m[1] * PUSH['s'] - PUSH['ox'], m[2] * PUSH['s'] - PUSH['oy'], m[4] * PUSH['s'] - PUSH['ox']
STOP = set('maybe because thought there where would could about really then a an the and or but so to of in on at for is it its i im you your me my we he she they this that be was are do did not no if with just like'.split())
def keyword(ws):
    c = [w for w in ws if norm(w['w']) in KEY]
    if not c: c = [w for w in ws if re.search(r'\d|hundred|thousand|dollar', w['w'], re.I)]
    if not c: c = sorted([w for w in ws if norm(w['w']) not in STOP], key=lambda w: -len(norm(w['w'])))[:1]
    return c[0] if c else None
def thoughts_of(words):
    out, cur = [], []
    for k, w in enumerate(words):
        cur.append(w); nxt = words[k + 1] if k + 1 < len(words) else None
        end = re.search(r'[.?!]$', w['w']) or (re.search(r'[,;:]$', w['w']) and len(cur) >= 3) or len(cur) >= 6
        if nxt and nxt['t'] - w['e'] > 0.6: end = True
        if end or not nxt: out.append(cur); cur = []
    res = []   # very short pieces join the next thought when they run straight on
    for th in out:
        if res and len(res[-1]) < 3 and th[0]['t'] - res[-1][-1]['e'] < 0.35 and len(res[-1]) + len(th) <= 6 and not re.search(r'[.?!]$', res[-1][-1]['w']): res[-1] += th
        else: res.append(th)
    return res
SIDE = sorted(i for i in P if P[i]['src'] == 'S')
runs = []
for i in SIDE:
    a, b = P[i]['start'], lend(i)
    if runs and abs(runs[-1]['t1'] - a) < 0.05 and runs[-1]['off'] == P[i]['in_'] - a: runs[-1]['t1'] = b; runs[-1]['lines'].append(i)
    else: runs.append(dict(t0=a, t1=b, off=P[i]['in_'] - a, lines=[i]))
thoughts = []
for r in runs:
    words = [w for i in r['lines'] for w in P[i]['words']]
    rx0 = round(max(1060, max(mouth(w['t'] + r['off'])[2] for w in words) + 60)); ry0 = round(sorted(mouth(w['t'] + r['off'])[1] for w in words)[len(words) // 2])
    ths = thoughts_of(words)
    for k, th in enumerate(ths):
        nxt = ths[k + 1][0]['t'] if k + 1 < len(ths) else None
        end = th[-1]['e'] + 1.2
        if nxt is not None: end = min(end, nxt - 0.06)
        end = min(end, r['t1'] + 0.35)   # leaves with the shot
        kw = keyword(th); fx = max(mouth(w['t'] + r['off'])[2] for w in th)
        thoughts.append(dict(t0=round(th[0]['t'], 2), t1=round(end, 2), x0=rx0, y0=ry0,
            words=[dict(w=w['w'], t=round(w['t'], 2), e=round(max(w['e'], w['t'] + 0.12), 2), key=(w is kw),
                        mx=round(mouth(w['t'] + r['off'])[0]), my=round(mouth(w['t'] + r['off'])[1])) for w in th]))
thoughts = [th for th in thoughts if not any(c0 <= th['t0'] and th['t1'] <= c1 for c0, c1 in CARDW)]
PUSHES = [dict(t0=round(r['t0'], 2), t1=round(r['t1'], 2)) for r in runs]

# =============== front view camera moves: punch-ins on short reaction lines ===============
PUNCH_LINES = [(0, 'So', 2), (1, "I'm", 2), (4, 'Please'), (8, 'You', 3), (14, 'The', None), (14, 'I', None), (23, 'And', None), (24, 'Not', 2), (34, 'See'), (35, 'Please')]
def sent_at(i, t):
    for sn in sentences(i):
        if sn[0]['t'] <= t + 1e-6 <= sn[-1]['e'] + 1e-6: return sn
    raise KeyError((i, t))
PUNCH = []
for i, txt in [(0, "So, don't come for me yet."), (1, "I'm in Indiana."), (4, 'Please, go to work.'), (8, 'You were fine.'), (14, 'The same day!'),
               (14, 'I would.'), (23, "And don't quit your job!"), (24, 'Not a food truck.'), (34, "See? That's the one I forget."), (35, 'Please.')]:
    ss = sentences(i); tw = norm(txt)
    for k in range(len(ss)):
        for j in range(k, min(k + 2, len(ss))):
            if norm(' '.join(w['w'] for x in ss[k:j + 1] for w in x)) == tw:
                PUNCH.append((round(ss[k][0]['t'] - 0.04, 2), round(ss[j][-1]['e'] + 0.12, 2))); break
        else: continue
        break
    else: raise KeyError(txt)
PUNCH = [p for p in PUNCH if not any(c0 < p[1] and p[0] < c1 for c0, c1 in CARDW)]

# =============== sound design cues ===============
sfx = [x for x in sfx]
for c in cards:
    for e in c['els']:
        if e['type'] == 'calc':
            for st in e['seq']: sfx.append(('tap', st[0]))
END = round(E['duration'] + 1.8, 2)
S = dict(duration=END, broll=broll, images=[RC + n + '.png' for n in PROOFS] + [RC + n + '_z.png' for n in PROOFS], cards=cards,
         overlays=overlays, captions=[], sides=[], chapters=[], thoughts=thoughts, end=None, fadeout=END - 0.8)
json.dump(S, open(f'{ROOT}/build/scenes.json', 'w'), indent=0)
json.dump(dict(broll=broll, slide=SLIDES, push=PUSHES, pushp=PUSH, punch=PUNCH, close=[round(P[35]['start'], 2), round(E['duration'] + 1.8, 2)]), open(f'{ROOT}/build/broll.json', 'w'), indent=0)
json.dump(dict(sfx=sorted(sfx, key=lambda x: x[1]), reveals=REVEALS, cold_end=lend(4), end=END), open(f'{ROOT}/build/sound.json', 'w'), indent=0)
vo = sum(P[i]['out'] - P[i]['in_'] for i in P if P[i]['src'] == 'V')
print(f"cards {len(cards)} ({sum(c['t1'] - c['t0'] for c in cards):.0f}s) entrances {[c['enter'] for c in cards]}")
print(f"broll {len(broll)} clips ({sum(b['t1'] - b['t0'] for b in broll):.0f}s), max {max(b['t1'] - b['t0'] for b in broll):.1f}s | thoughts {len(thoughts)} | punches {len(PUNCH)} | slides {len(SLIDES)} | duration {END}")
for b in broll: print(f"  {b['t0']:7.2f}-{b['t1']:7.2f} {b['t1'] - b['t0']:4.1f}s {b['id']}{' over' if b.get('over') else ''}")

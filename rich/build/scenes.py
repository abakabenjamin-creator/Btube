"""All graphics for 'Rich vs Freedom' -> build/scenes.json (engine format)
and the stock-footage timeline -> build/broll.json. Every element is anchored to the spoken word."""
import json, re, sys
ROOT = '/home/user/Btube/rich'; sys.path.insert(0, f'{ROOT}/build')
from plan import BROLL, DIMBG, CHAPTERS, SIDES, KEY, IMPACT
E = json.load(open(f'{ROOT}/build/edl.json')); P = {p['i']: p for p in E['pieces']}
F = '"Inter", sans-serif'
def L(i): return P[i]
def t0(i): return P[i]['words'][0]['t']
def t1(i): return P[i]['words'][-1]['e']
def wt(i, word, nth=1):   # time a word is spoken in line i
    k = 0
    for w in P[i]['words']:
        if re.sub(r'[^a-z0-9]', '', w['w'].lower()).startswith(re.sub(r'[^a-z0-9]', '', word.lower())):
            k += 1
            if k == nth: return w['t']
    raise KeyError((i, word))
def sentences(i):
    out, cur = [], []
    for w in P[i]['words']:
        cur.append(w)
        if re.search(r'[.?!]$', w['w']): out.append(cur); cur = []
    if cur: out.append(cur)
    return out

cards, captions, sides, broll = [], [], [], []
def T(s, at, x, y, size=58, align='center', weight=700, **k): return dict(type='text', str=s, at=at, x=x, y=y, size=size, align=align, weight=weight, font=F, **k)
def card(lines, els, dim=False, black=False, a0=None):
    a = (a0 if a0 is not None else t0(lines[0])) - 0.15; b = t1(lines[-1]) + 0.25
    c = dict(t0=round(a, 2), t1=round(b, 2), els=els)
    if dim: c['dim'] = True
    cards.append(c)
    if dim:
        for i in lines: broll.append(dict(t0=P[i]['start'] - 0.2, t1=P[i]['start'] + P[i]['out'] - P[i]['in_'] + 0.2, id=DIMBG.get(lines[0])))
    return c

# ---------------- graph cards ----------------
card([9], [T('The raise', t0(9) - 0.1, 960, 230, 60, weight=800),
           T('+[$500] a month', wt(9, 'raise'), 960, 360, 84, weight=900),
           T('The car payment', wt(9, 'payment'), 960, 520, 50, weight=600),
           T('{-$500} a month', wt(9, 'five', 2), 960, 640, 84, weight=900),
           T('Raise on *Friday*. Gone by Monday.', wt(9, 'So'), 960, 820, 54, weight=700)], dim=True)
card([12], [T('Money going out', t0(12) - 0.1, 960, 200, 62, weight=800),
            T('Your car', t0(12), 520, 320, 48, weight=800, color='#FFD400'),
            T('Payment', wt(12, 'payment'), 520, 410, 44, weight=600), T('Insurance', wt(12, 'insurance'), 520, 480, 44, weight=600),
            T('Gas', wt(12, 'gas'), 520, 550, 44, weight=600), T('Repairs', wt(12, 'noise'), 520, 620, 44, weight=600),
            T('Your house', wt(12, 'house'), 1400, 320, 48, weight=800, color='#FFD400'),
            T('Mortgage', wt(12, 'mortgage'), 1400, 410, 44, weight=600), T('Taxes', wt(12, 'taxes'), 1400, 480, 44, weight=600),
            T('Insurance', wt(12, 'insurance', 2), 1400, 550, 44, weight=600), T('Something breaking', wt(12, 'breaking'), 1400, 620, 44, weight=600),
            T('{Every month}', wt(12, 'every'), 960, 820, 60, weight=900)], dim=True)
r, m = 0.07 / 12, 300
fv = [round(m * ((1 + r) ** (12 * y) - 1) / r) for y in range(21)]; paid = [m * 12 * y for y in range(21)]
card([17], [T('$300 a month at about 7%', t0(17), 960, 190, 56, weight=700),
            dict(type='chart', at=wt(17, 'After'), dur=9.0, x=300, y=290, w=1250, h=560, years=20, max=170000, grid=[50000, 100000, 150000],
                 xticks=[[0, 'Now'], [10, 'Year 10'], [20, 'Year 20']], yfmt='k',
                 series=[dict(ys=fv, color='#00A651', label=True, fmt='money', lsize=56), dict(ys=paid, color='#FFFFFF', label=False)]),
            T('White: what you put in. Green: what it grew to.', wt(17, 'After'), 960, 990, 30, weight=600, color='rgba(255,255,255,0.75)'),
            T('Not promised. Some years go down.', wt(17, 'Nobody'), 960, 1040, 26, weight=500, color='rgba(255,255,255,0.6)')], black=True)
card([22], [T('Age', t0(22), 960, 330, 60, weight=600),
            dict(type='num', at=wt(22, 'thirty'), to=35, x=960, y=560, size=240, color='#00A651'),
            T('What he owned covered *every* bill', wt(22, 'things'), 960, 720, 60, weight=800),
            T("He didn't have to work anymore.", wt(22, 'He'), 960, 820, 52, weight=600)], black=True)
card([24], [T('Tonight: one piece of paper', t0(24) - 0.1, 960, 210, 60, weight=800),
            dict(type='line', at=t0(24) + 1.0, x1=960, y1=300, x2=960, y2=820, color='rgba(255,255,255,0.6)', lw=4),
            T('{Takes money from you}', wt(24, 'One'), 560, 360, 46, weight=800),
            T('[Pays you]', wt(24, 'other'), 1360, 360, 46, weight=800),
            T('Nobody sees it but you.', wt(24, 'And'), 960, 920, 48, weight=600)], dim=True)
for c in cards:
    for e in c['els']:
        if 'from_' in e: e['from'] = e.pop('from_')

# ---------------- source receipts: the original page, key line highlighted ----------------
RC = f'file://{ROOT}/assets/receipts/'
PROOFS = []
def proof(name, label, a, b):
    PROOFS.append(name)
    cards.insert(0, dict(t0=round(a, 2), t1=round(b, 2), nopill=True, els=[
        dict(type='photo', src=RC + name + '_z.png', at=a, x=0, y=0, w=1920, h=1080, fx=0.5, fy=0.5, dur=6),
        dict(type='pill', str='Source: ' + label, at=a + 0.15, x=960, y=1000, size=34, tint='#E10600')]))
proof('carpay', 'Experian: average new-car payment, Q2 2026', t1(9) + 0.3, t1(9) + 2.9)
proof('index', 'Vanguard: what is an index fund?', t0(15) - 0.15, wt(15, 'Your') - 0.1)
proof('market', 'SoFi: S&P 500 long-run ~10% a year, 6-7% after inflation', wt(17, 'Nobody') - 0.15, wt(17, 'After') - 0.1)
proof('apr', 'LendingTree: average credit card rate', wt(26, 'If') - 0.15, wt(26, 'If', 2) - 0.1)
proof('emerg', "Bankrate 2026: only 47% could cover a $1,000 emergency", t1(28) - 0.1 if False else wt(28, 'And') - 2.6, wt(28, 'And') - 0.1)
CARDED = {i for c in cards for i in P if c['t0'] - 0.01 <= t0(i) < c['t1']}

# ---------------- stock footage under the remaining voiceover ----------------
for i, ids in BROLL.items():
    ss = sentences(i); a0 = P[i]['start'] - 0.2
    for k, s in enumerate(ss):
        a = a0 if k == 0 else s[0]['t'] - 0.1; b = (ss[k + 1][0]['t'] - 0.1) if k + 1 < len(ss) else P[i]['start'] + P[i]['out'] - P[i]['in_'] + 0.25
        broll.append(dict(t0=round(a, 2), t1=round(b, 2), id=ids[k % len(ids)]))
# disclaimer tag (channel rule: no such line in this script, so near the start, while he says the line after the intro)
D0, D1 = t0(2) - 0.1, t1(2) + 1.2
overlays_ = [dict(t0=round(D0, 2), t1=round(D1, 2), panel=[875, 740, 1000, 170], style='tag', els=[
    T('Education, not financial advice', D0 + 0.15, 925, 812, 52, align='left', weight=700),
    T('Talk to a licensed pro before you move real money.', D0 + 0.6, 925, 872, 32, align='left', weight=500, color='rgba(255,255,255,0.88)')])]
broll.sort(key=lambda x: x['t0'])
for x, y in zip(broll, broll[1:]):   # butt joins, no overlaps
    if y['t0'] < x['t1']: x['t1'] = y['t0']
broll = [x for x in broll if x['t1'] - x['t0'] > 0.3]

# ---------------- side layouts (rule moments) ----------------
SLIDE = []   # (slide start, slide end) for the base layer
for sd in SIDES:
    a, b = sd['lines']; s0 = t0(a) + 1.4; s1 = s0 + 0.45      # original framing first, then a 0.45 s slide during the line
    words = P[a]['words'] + P[b]['words']
    body = []; at = s1 + 0.25
    for k, line in enumerate(sd['body']):
        body.append(dict(str=line, at=round(max(at, s1 + 0.25 + 0.9 * k), 2)))
    # time later body lines to the words that introduce them where we can
    end = P[b]['start'] + P[b]['out'] - P[b]['in_']
    sides.append(dict(t0=round(s1, 2), t1=round(end, 2), heading=sd['heading'], body=body))
    SLIDE.append((round(s0, 2), round(s1, 2), round(end, 2)))
SIDE_LINES = {i for sd in SIDES for i in range(sd['lines'][0], sd['lines'][1] + 1)}
# body timing to speech for the rule lists
sides[0]['body'][0]['at'] = max(sides[0]['body'][0]['at'], wt(6, 'own')); sides[0]['body'][1]['at'] = wt(6, 'enough'); sides[0]['body'][2]['at'] = wt(6, 'work')
sides[1]['body'][0]['at'] = max(sides[1]['body'][0]['at'], wt(11, 'liability')); sides[1]['body'][1]['at'] = wt(11, 'An', 1)
sides[2]['body'][0]['at'] = max(sides[2]['body'][0]['at'], wt(16, 'cut')); sides[2]['body'][1]['at'] = wt(16, 'So'); sides[2]['body'][2]['at'] = wt(16, 'Get')

# ---------------- captions: presenter (chest) and stock (low); none under cards or side text ----------------
def chunks(words, n=6):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or re.search(r'[.?!,]$', w['w']) and len(cur) >= 3: out.append(cur); cur = []
    if cur:
        if out and len(cur) < 3: out[-1] += cur
        else: out.append(cur)
    return out
for i, p in sorted(P.items()):
    if i in CARDED: continue
    ws = list(p['words'])
    if i in SIDE_LINES:
        sl = [x for x in SLIDE if x[0] - 2 < t0(i) < x[2]]
        if not sl: continue
        ws = [w for w in ws if w['e'] < sl[0][0] - 0.3]     # caption only during the original framing
        if not ws: continue
    on_stock = p['src'] == 'V'
    for ch in chunks(ws):
        cap = dict(t0=round(ch[0]['t'], 2), t1=round(ch[-1]['e'] + 0.15, 2), upper=True, pos='c',
                   words=[dict(w=w['w'], t=round(w['t'], 2), key=KEY.get(w['w'].lower()) == 'y', gkey=KEY.get(w['w'].lower()) == 'g') for w in ch])
        if on_stock: cap.update(broll=True, size=66)
        if p['src'] == 'S': cap['side'] = 'r'   # side-angle presenter: text on the ABAKA SIKA side
        if i in IMPACT: cap['impact'] = True
        captions.append(cap)
for a, b in zip(captions, captions[1:]): a['t1'] = min(a['t1'], b['t0'] - 0.3)   # a line fades out before the next rises
for s0, s1, e in SLIDE:   # chest captions gone before the slide begins
    for c in captions:
        if c['t0'] < s0 <= c['t1'] + 0.3: c['t1'] = min(c['t1'], s0 - 0.3)
captions = [c for c in captions if not (D0 - 0.3 <= c['t0'] < D1)]   # no chest caption under the disclaimer
captions = [c for c in captions if c['t1'] - c['t0'] > 0.25]

# ---- keep ~50% of caption screen time: the lines that carry the story
def score(c):
    txt=' '.join(w['w'] for w in c['words']); n=len(c['words'])
    return (3 if c.get('impact') else 0) + (2 if any(w.get('key') or w.get('gkey') for w in c['words']) else 0) \
         + (1.5 if re.search(r'[0-9$%]|hundred|thousand|million|billion|percent|grand', txt, re.I) else 0) \
         + (1 if re.search(r'[?!]$', txt) else 0) + (1 if n <= 4 else 0) + (0.5 if c.get('side') == 'r' else 0)
groups, cur = [], []   # whole sentences only: a sentence's captions are kept or dropped together
for k, c in enumerate(captions):
    if cur and (c['t0'] - captions[cur[-1]]['t1'] > 1.2 or c.get('broll') != captions[cur[-1]].get('broll') or c.get('side') != captions[cur[-1]].get('side')):
        groups.append(cur); cur = []
    cur.append(k)
    if re.search(r'[.?!]$', c['words'][-1]['w']): groups.append(cur); cur = []
if cur: groups.append(cur)
dur = lambda g: sum(captions[k]['t1'] - captions[k]['t0'] for k in g)
gscore = lambda g: max(score(captions[k]) for k in g) + (1 if sum(len(captions[k]['words']) for k in g) <= 6 else 0)
full = sum(c['t1'] - c['t0'] for c in captions); kept = set(); acc = 0
for g in sorted(groups, key=lambda g: (-gscore(g), dur(g))):
    if acc >= 0.5 * full: break
    kept |= set(g); acc += dur(g)
captions = [c for k, c in enumerate(captions) if k in kept]
print(f'captions kept {len(captions)} ({acc:.0f}s of {full:.0f}s)')
chapters = [dict(t=round(max(0.3, P[i]['start'] - 0.1), 2), label=lab) for i, lab in sorted(CHAPTERS.items())]
END0 = E['duration'] + 0.3
end = dict(t0=END0, els=[T('Rich or *Freedom*?', END0 + 0.3, 960, 380, 84, weight=900),
                         T('Which one do you want to be? Tell me in the comments.', END0 + 0.8, 960, 500, 46, weight=600, color='rgba(255,255,255,0.85)'),
                         T('Tonight: draw the line. Find one thing to cut.', END0 + 1.4, 960, 650, 54, weight=700)])
S = dict(duration=round(END0 + 5.5, 2), broll=broll, images=[RC + n + '_z.png' for n in PROOFS], cards=cards,
         overlays=overlays_, captions=captions, sides=sides, chapters=chapters, end=end)
json.dump(S, open(f'{ROOT}/build/scenes.json', 'w'), indent=0)
json.dump(dict(broll=broll, slide=SLIDE), open(f'{ROOT}/build/broll.json', 'w'), indent=0)
vo = sum(P[i]['out'] - P[i]['in_'] for i in P if P[i]['src'] == 'V')
cardt = sum(c['t1'] - c['t0'] for c in cards); dimt = sum(c['t1'] - c['t0'] for c in cards if c.get('dim'))
stock = sum(b['t1'] - b['t0'] for b in broll)
print(f'cards {len(cards)} ({cardt:.0f}s, {dimt:.0f}s of it over stock) | stock {stock:.0f}s | captions {len(captions)} | sides {len(sides)} | duration {S["duration"]}')

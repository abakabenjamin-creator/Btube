"""All graphics for 'Rich vs Freedom' -> build/scenes.json (engine format)
and the stock-footage timeline -> build/broll.json. Every element is anchored to the spoken word."""
import json, re, sys
ROOT = '/home/user/Btube/ahead'; sys.path.insert(0, f'{ROOT}/build')
from plan import BROLL, CARD_BG, CHAPTERS, SIDES, KEY, IMPACT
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
def card(i, els, a=None, b=None, bg=None, dim=True):
    a = (t0(i) if a is None else a) - 0.15; b = (t1(i) + 0.25) if b is None else b
    c = dict(t0=round(a, 2), t1=round(b, 2), els=els)
    if dim: c['dim'] = True
    cards.append(c)
    if bg: broll.append(dict(t0=round(a - 0.1, 2), t1=round(b + 0.1, 2), id=bg, over=True))   # stock under a card on a presenter line
    return c
def src_note(s, at): return T(s, at, 960, 985, 26, weight=500, color='rgba(255,255,255,0.62)')
DIM = 'rgba(255,255,255,0.75)'

# ---- 3: the raise (Atlanta Fed)
a = wt(3, 'This')
card(3, [T('The typical raise', a, 960, 200, 56, weight=800),
         T('Same job: [3.4%] a year', wt(3, 'three'), 960, 320, 76, weight=900),
         T('On $50,000, that is', wt(3, 'fifty'), 960, 440, 48, weight=600, color=DIM),
         dict(type='num', at=wt(3, 'seventeen'), to=1700, prefix='+$', x=960, y=600, size=150, color='#00A651'),
         T('before taxes', wt(3, 'Before'), 960, 680, 44, weight=600, color=DIM),
         T('Changed jobs: [4.7%]', wt(3, 'changed'), 960, 800, 64, weight=800),
         T('Nobody retires on *4.7%*.', wt(3, 'nobody'), 960, 900, 52, weight=700),
         src_note('Atlanta Fed Wage Growth Tracker, September 2026 (3-month median)', a + 0.3)], a=a)
# ---- 7: one year from now (presenter line, stock under)
a = wt(7, 'And')
card(7, [T('One year from now', a, 960, 210, 56, weight=800),
         T('Successful', wt(7, 'successful'), 960, 330, 66, weight=800, strike=wt(7, 'what', 2) if False else wt(7, 'Write') - 0.6),
         T('Something you can *point at*:', wt(7, 'Write'), 960, 440, 48, weight=600),
         T('[$2,000] in savings', wt(7, 'Two'), 960, 570, 64, weight=800),
         T('One credit card, {gone}', wt(7, 'One', 2), 960, 670, 64, weight=800),
         T('Home for dinner *3 nights* a week', wt(7, 'Home'), 960, 770, 64, weight=800),
         T('That one counts too.', wt(7, 'That', 2), 960, 890, 48, weight=600, color=DIM)], a=a, bg=CARD_BG[7])
# ---- 9: the goal study (Dominican University)
a, b = wt(9, 'She'), wt(9, 'But') - 0.15
BX, BW = 900, 760
card(9, [T('One goal study', a, 960, 200, 56, weight=800),
         T('Just thought about it', wt(9, 'think'), 260, 392, 44, align='left', weight=700),
         dict(type='rect', at=wt(9, 'forty'), x=BX, y=345, w=BW * 0.43, h=64, color='rgba(255,255,255,0.9)', grow='x', dur=0.8, r=8),
         dict(type='num', at=wt(9, 'forty'), to=43, suffix='%', x=BX + BW * 0.43 + 24, y=400, size=60, align='left', dur=0.8),
         T('Wrote it, made a plan,', wt(9, 'Another'), 260, 545, 44, align='left', weight=700),
         T('weekly update to a friend', wt(9, 'sent'), 260, 605, 44, align='left', weight=700),
         dict(type='rect', at=wt(9, 'Seventy'), x=BX, y=525, w=BW * 0.76, h=64, color='#00A651', grow='x', dur=0.8, r=8),
         dict(type='num', at=wt(9, 'Seventy'), to=76, suffix='%', x=BX + BW * 0.76 + 24, y=580, size=60, align='left', dur=0.8, color='#00A651'),
         T('One study. Four weeks. People graded themselves.', wt(9, 'Now'), 960, 780, 40, weight=600, color=DIM),
         T("Don't marry the number.", wt(9, 'marry') - 0.4, 960, 870, 54, weight=800),
         src_note('Gail Matthews, Dominican University of California', a + 0.3)], a=a, b=b)
# ---- 12: the $400 emergency (Federal Reserve)
a = wt(12, 'If'); th = wt(12, 'thirty')
dots = [dict(type='dot', at=th + 0.012 * k, x=330 + (k % 10) * 62, y=390 + (k // 10) * 52, r=19,
             color=('#E10600' if k >= 63 else 'rgba(255,255,255,0.85)')) for k in range(100)]
card(12, [T('A *$400* emergency', a, 960, 200, 72, weight=900),
          T('Cash, or a card you pay right off?', wt(12, 'cover'), 960, 290, 44, weight=600, color=DIM)] + dots +
         [T('{37} out of 100', th + 0.4, 1060, 560, 92, align='left', weight=900),
          T('adults: not completely', th + 0.8, 1060, 640, 48, align='left', weight=600),
          T("That's a tire.", wt(12, 'tire'), 1060, 790, 56, align='left', weight=800),
          T('Okay, *two* tires.', wt(12, 'Okay'), 1060, 870, 56, align='left', weight=800),
          src_note('Federal Reserve, Economic Well-Being of U.S. Households in 2025', a + 0.3)], a=a)
# ---- 15: how much (presenter line, stock under)
a = wt(15, 'Just')
card(15, [T('Start with *$400*', a, 960, 250, 84, weight=900),
          T('[$50] a week', wt(15, 'fifty'), 720, 450, 66, weight=800), T('8 weeks', wt(15, 'eight'), 1260, 450, 66, weight=800),
          T('[$20] a week', wt(15, 'twenty'), 720, 590, 66, weight=800), T('20 weeks', wt(15, 'twenty', 2), 1260, 590, 66, weight=800),
          dict(type='line', at=wt(15, 'eight') - 0.3, x1=930, y1=428, x2=1080, y2=428, color='rgba(255,255,255,0.6)', lw=4),
          dict(type='line', at=wt(15, 'twenty', 2) - 0.3, x1=930, y1=568, x2=1080, y2=568, color='rgba(255,255,255,0.6)', lw=4),
          T('Then a tire is just a tire.', wt(15, 'But'), 960, 790, 60, weight=800)], a=a, bg=CARD_BG[15])
# ---- 20: thirty minutes a day
b = wt(20, 'And', 3) - 0.15
card(20, [T('[30] minutes a day', wt(20, 'thirty'), 960, 280, 80, weight=900),
          T('every day, for a year', wt(20, 'Every'), 960, 400, 60, weight=700, color=DIM),
          dict(type='num', at=wt(20, 'more'), to=182, suffix='+', x=960, y=650, size=220, color='#00A651', dur=1.4),
          T('hours', wt(20, 'hours') - 0.2, 960, 750, 60, weight=700),
          T('On *one* thing.', wt(20, 'On', 2), 960, 880, 64, weight=900)], b=b)
# ---- 26: the Saturday math
a, b = wt(26, 'hundred') - 0.4, wt(26, 'And', 2) - 0.15
RW = 740
card(26, [T('Clean one small office', a, 960, 200, 56, weight=800),
          T('[$100] every Saturday', wt(26, 'hundred'), 960, 310, 72, weight=900),
          T('Your Saturdays', wt(26, 'year'), 260, 525, 50, align='left', weight=800),
          dict(type='rect', at=wt(26, 'year'), x=760, y=478, w=RW, h=70, color='#00A651', grow='x', dur=1.0, r=8),
          dict(type='num', at=wt(26, 'five'), to=5200, prefix='$', x=760 + RW + 28, y=535, size=64, align='left', color='#00A651'),
          T('a year, before taxes (and soap)', wt(26, 'Before'), 760, 610, 36, align='left', weight=600, color=DIM),
          T('The raise', wt(26, 'raise'), 260, 765, 50, align='left', weight=800),
          dict(type='rect', at=wt(26, 'raise'), x=760, y=718, w=RW * 1700 / 5200, h=70, color='rgba(255,255,255,0.9)', grow='x', dur=0.8, r=8),
          dict(type='num', at=wt(26, 'Seventeen'), to=1700, prefix='$', x=760 + RW * 1700 / 5200 + 28, y=775, size=64, align='left'),
          T('For a whole year of being good.', wt(26, 'being') - 0.5, 960, 900, 46, weight=600, color=DIM)], a=a, b=b)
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
proof('atl', 'Atlanta Fed, Wage Growth Tracker', wt(3, 'The') - 0.15, wt(3, 'This') - 0.2)
proof('matthews', 'Dominican University of California, Gail Matthews', wt(9, 'There') - 0.15, wt(9, 'She') - 0.2)
proof('shed', 'Federal Reserve: 63% could cover $400 with cash', t0(12) - 0.15, wt(12, 'If') - 0.2)
proof('index', 'Vanguard: what is an index fund?', wt(27, 'For') - 0.15, wt(27, 'goes') - 0.45)
CARDW = [(c['t0'], c['t1']) for c in cards]

# ---------------- stock footage under the voiceover ----------------
for i, ids in BROLL.items():
    ss = sentences(i); a0 = P[i]['start'] - 0.2
    for k, s in enumerate(ss):
        a = a0 if k == 0 else s[0]['t'] - 0.1; b = (ss[k + 1][0]['t'] - 0.1) if k + 1 < len(ss) else P[i]['start'] + P[i]['out'] - P[i]['in_'] + 0.25
        broll.append(dict(t0=round(a, 2), t1=round(b, 2), id=ids[min(k, len(ids) - 1)] if k < len(ids) else ids[k % len(ids)]))
# disclaimer tag while he talks about investing
D0, D1 = wt(27, 'goes') - 0.1, wt(27, 'But') + 0.6
overlays_ = [dict(t0=round(D0, 2), t1=round(D1, 2), panel=[875, 740, 1000, 170], style='tag', els=[
    T('Education, not financial advice', D0 + 0.15, 925, 812, 52, align='left', weight=700),
    T('Talk to a licensed pro before you move real money.', D0 + 0.6, 925, 872, 32, align='left', weight=500, color='rgba(255,255,255,0.88)')])]
broll.sort(key=lambda x: x['t0'])
for x, y in zip(broll, broll[1:]):   # butt joins, no overlaps
    if y['t0'] < x['t1']: x['t1'] = y['t0']
broll = [x for x in broll if x['t1'] - x['t0'] > 0.3]
mg = []
for x in broll:   # the same clip twice in a row plays on as one shot
    if mg and mg[-1]['id'] == x['id'] and abs(mg[-1]['t1'] - x['t0']) < 0.05 and mg[-1].get('over') == x.get('over'): mg[-1]['t1'] = x['t1']
    else: mg.append(dict(x))
broll = mg

# ---------------- side layouts (rule moments) ----------------
CUES = {5: ['Know', 'for'], 11: ['Buy', 'some'], 17: ['Get', 'people'], 22: ['Own', 'Even'], 29: ['fifth', 'fighting'],
        34: ['Know', 'Buy', 'Get', 'Own', 'promise']}
SLIDE = []
for sd in SIDES:
    a, b = sd['lines']; cue = CUES[a]
    s0 = max(t0(a) + 0.8, wt(a, cue[0]) - 0.6); s1 = s0 + 0.45      # original framing first, then a 0.45 s slide
    end = P[b]['start'] + P[b]['out'] - P[b]['in_']
    n = len(sd['body'])
    body = [dict(str=line, span=0.45, at=round(min(max(s1 + 0.25 + 0.5 * k, wt(a, cue[k]) - 0.15), end - 1.2 - 0.45 * (n - 1 - k)), 2))
            for k, line in enumerate(sd['body'])]
    sides.append(dict(t0=round(s1, 2), t1=round(end + 0.25, 2), heading=sd['heading'], body=body))
    SLIDE.append((round(s0, 2), round(s1, 2), round(end + 0.25, 2)))
SIDE_LINES = {i for sd in SIDES for i in range(sd['lines'][0], sd['lines'][1] + 1)}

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
    ws = [w for w in p['words'] if not any(c0 - 0.25 <= w['t'] <= c1 + 0.1 for c0, c1 in CARDW)]
    if not ws: continue
    if i in SIDE_LINES:
        sl = [x for x in SLIDE if x[0] - 2 < t0(i) < x[2]]
        if not sl: continue
        ws = [w for w in ws if w['e'] < sl[0][0] - 0.3]     # caption only during the original framing
        if not ws: continue
    on_stock = p['src'] == 'V'
    for ch in chunks(ws):
        cap = dict(t0=round(ch[0]['t'], 2), t1=round(ch[-1]['e'] + 0.15, 2), upper=True, pos='c',
                   words=[dict(w=w['w'], t=round(w['t'], 2), key=re.sub(r'[^a-z0-9]', '', w['w'].lower()) in KEY, gkey=False) for w in ch])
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
end = dict(t0=END0, els=[T('Do the *paper* tonight.', END0 + 0.3, 960, 380, 84, weight=900),
                         T('Write down the one thing. Text it to that friend.', END0 + 0.8, 960, 500, 46, weight=600, color='rgba(255,255,255,0.85)'),
                         T('Then tell me in the comments what you wrote.', END0 + 1.4, 960, 650, 54, weight=700)])
S = dict(duration=round(END0 + 5.5, 2), broll=broll, images=[RC + n + '_z.png' for n in PROOFS], cards=cards,
         overlays=overlays_, captions=captions, sides=sides, chapters=chapters, end=end)
json.dump(S, open(f'{ROOT}/build/scenes.json', 'w'), indent=0)
json.dump(dict(broll=broll, slide=SLIDE), open(f'{ROOT}/build/broll.json', 'w'), indent=0)
vo = sum(P[i]['out'] - P[i]['in_'] for i in P if P[i]['src'] == 'V')
cardt = sum(c['t1'] - c['t0'] for c in cards); dimt = sum(c['t1'] - c['t0'] for c in cards if c.get('dim'))
stock = sum(b['t1'] - b['t0'] for b in broll)
print(f'cards {len(cards)} ({cardt:.0f}s, {dimt:.0f}s of it over stock) | stock {stock:.0f}s | captions {len(captions)} | sides {len(sides)} | duration {S["duration"]}')

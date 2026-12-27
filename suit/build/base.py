"""Suit — base video layer (adapted from Get Ahead) (1080p25): presenter shots cut exactly on his words (front cam = simon_main, side cam = ring-cleaned
money_while_you_sleep), stock footage under the voiceover, black under the graphic cards. Gentle 3% push-in on every
other long presenter shot; rule moments hold the original framing, then slide him left (mirrored room fills the right).
Breaths between speakers: extend the neighbouring stock clip, or hold his last frame. -> work/base.mp4"""
import json, os, subprocess
ROOT = '/home/user/Btube/suit'; FPS = 25
E = json.load(open(f'{ROOT}/build/edl.json')); SC = json.load(open(f'{ROOT}/build/scenes.json')); B = json.load(open(f'{ROOT}/build/broll.json'))
NF = round(SC['duration'] * FPS)
FILE = {'P': f'{ROOT}/src/front_look.mp4', 'S': f'{ROOT}/src/side_look.mp4'}
SH = 380
ONLY = [float(v) for v in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else None
runs = []   # lines that run straight on in the same recording become ONE continuous shot (no cut, no freeze)
for p in E['pieces']:
    if p['view'] == 'V': continue
    p['src'] = 'P' if p['view'] == 'F' else 'S'
    a = p['start']; b = p['end']; off = p['src_in'] - a
    if runs and runs[-1]['src'] == p['src'] and abs(runs[-1]['t1'] - a) < 1e-3 and abs(runs[-1]['off'] - off) < 1e-3: runs[-1]['t1'] = b
    else: runs.append(dict(t0=a, t1=b, src=p['src'], off=off))
shots = []; n_long = 0
PU = B['pushp']; PUNCH = B['punch']
for r in runs:
    a, b = r['t0'], r['t1']
    sl = [x for x in B['slide'] if a - 0.6 <= x[0] < b]   # a card can cue a beat before the cut
    mv = None
    if r['src'] == 'P' and not sl and b - a >= 8: n_long += 1; mv = 'in' if n_long % 2 == 1 else 'out'   # slow push-in as an idea builds, pull-out as it lands
    shots.append(dict(r, slides=sl, move=mv, punch=[p for p in PUNCH if a - 0.05 <= p[0] < b] if r['src'] == 'P' else [],
                      close=r['src'] == 'P' and b > B['close'][0]))
SW = {'P': json.load(open(f'{ROOT}/build/front_words.json')), 'S': json.load(open(f'{ROOT}/build/side_words.json'))}
for sh in shots:   # timeline limits for using his real frames outside the line: silence only (no other line's mouth movement)
    a, b = sh['t0'] + sh['off'], sh['t1'] + sh['off']
    pe = [w['e'] for w in SW[sh['src']] if w['e'] <= a + 0.02]; ns = [w['s'] for w in SW[sh['src']] if w['s'] >= b - 0.02]
    sh['safe0'] = (pe[-1] + 0.12 - sh['off']) if pe else -1e9
    sh['safe1'] = (ns[0] - 0.12 - sh['off']) if ns else 1e9
own = [None] * NF
for k, br in enumerate(B['broll']):
    for f in range(round(br['t0'] * FPS), min(NF, round(br['t1'] * FPS))): own[f] = ('broll', k)
for k, sh in enumerate(shots):
    for f in range(round(sh['t0'] * FPS), min(NF, round(sh['t1'] * FPS))): own[f] = ('shot', k)
for k, br in enumerate(B['broll']):   # stock under a card that sits on a presenter line covers him
    if br.get('over'):
        for f in range(round(br['t0'] * FPS), min(NF, round(br['t1'] * FPS))): own[f] = ('broll', k)
f = 0
while f < NF:
    if own[f] is not None: f += 1; continue
    g = f
    while g < NF and own[g] is None: g += 1
    prev = own[f - 1] if f else None; nxt = own[g] if g < NF else None
    if (g - f) <= round(1.6 * FPS):
        for h in range(f, g):
            T = h / FPS
            if prev and prev[0] == 'shot' and T <= shots[prev[1]]['safe1']: own[h] = ('hold', prev[1])
            elif nxt and nxt[0] == 'shot' and T >= shots[nxt[1]]['safe0']: own[h] = ('hold0', nxt[1])
            elif prev and prev[0] == 'broll': own[h] = prev
            elif nxt and nxt[0] == 'broll': own[h] = nxt
            elif prev and prev[0] == 'shot': own[h] = ('freeze', prev[1])
            elif nxt and nxt[0] == 'shot': own[h] = ('freeze0', nxt[1])
    f = g
segs = []; f = 0
while f < NF:
    g = f
    while g < NF and own[g] == own[f]: g += 1
    segs.append((own[f], f, g)); f = g
d = f'{ROOT}/work/base'; os.makedirs(d, exist_ok=True); lst = []
enc = ['-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an']
for i, (o, f0, f1) in enumerate(segs):
    out = f'{d}/s{i:03d}.mp4'; n = f1 - f0; lst.append(out); T0 = f0 / FPS
    if ONLY and os.path.exists(out) and not (ONLY[0] < f1 / FPS and f0 / FPS < ONLY[1]): continue   # partial rebuild
    if o is None:
        cmd = ['-f', 'lavfi', '-i', f'color=c=0x0A0A0A:s=1920x1080:r={FPS}']; vf = None
    elif o[0] == 'broll':
        br = B['broll'][o[1]]; D = max(1.0, br['t1'] - br['t0']); off = max(0.0, T0 - br['t0']) + 0.3
        Z = f"(1+0.06*(t+{off:.3f})/{D + 0.5:.3f})"
        vf = (f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=25,"
              f"scale=w='2*trunc(960*{Z})':h='2*trunc(540*{Z})':eval=frame:flags=lanczos,crop=1920:1080:'(iw-1920)/2':'(ih-1080)/2',"
              f"eq=contrast=1.07:saturation=0.95:brightness=-0.03,colorbalance=rs=-0.02:bs=0.03:rh=0.05:gh=0.015:bh=-0.04")   # one look: warm highlights, deep blacks
        cmd = ['-stream_loop', '-1', '-ss', f'{off:.3f}', '-i', f"{ROOT}/clips/{br['id']}.mp4"]
    else:
        sh = shots[o[1]]
        st = T0 + sh['off']
        if o[0] == 'freeze': st = min(sh['t1'], sh['safe1']) - 1 / FPS + sh['off']
        if o[0] == 'freeze0': st = max(sh['t0'], sh['safe0']) + sh['off']   # breaths between speakers: the presenter's real frames just before/after his line (no freeze frames)
        pre = ''
        live = o[0] in ('shot', 'hold', 'freeze')
        if sh['slides'] and live:   # beside-card layout: slide left 0.45 s, back out when the card leaves
            parts = []
            for s0, s1, se in sh['slides']:
                dd = s1 - s0; ui = f"clip((t-{s0 - T0:.3f})/{dd:.3f}\\,0\\,1)"; uo = f"clip((t-{se - T0:.3f})/{dd:.3f}\\,0\\,1)"
                parts.append(f"((3*pow({ui}\\,2)-2*pow({ui}\\,3))-(3*pow({uo}\\,2)-2*pow({uo}\\,3)))")
            pre = f"[1:v]setsar=1[r];[0:v][r]hstack=shortest=1,crop=1920:1080:'{SH}*({'+'.join(parts)})':0,"
        if sh['src'] == 'S' and live:   # side view: pushed left so his words have room in front of him
            u = f"clip((t+{T0 - sh['t0']:.3f})/{PU['dur']}\\,0\\,1)"; Ez = f"(3*pow({u}\\,2)-2*pow({u}\\,3))"
            Z = f"(1+{PU['s'] - 1:.3f}*{Ez})"
            pre = (f"scale=w='2*trunc(960*{Z})':h='2*trunc(540*{Z})':eval=frame:flags=lanczos,"
                   f"crop=1920:1080:'{PU['ox']}*{Ez}':'{PU['oy']}*{Ez}',")
        elif sh['src'] == 'P' and live and (sh['move'] or sh['punch'] or sh['close']):
            D = sh['t1'] - sh['t0']; tin = T0 - sh['t0']
            u = f"clip((t+{tin:.3f})/{D:.3f}\\,0\\,1)"
            fac = [{'in': f"(1+0.06*{u})", 'out': f"(1.06-0.06*{u})", None: "1"}[sh['move']]]
            if sh['close']:
                c0, c1 = B['close']; fac.append(f"(1+0.08*clip((t-{c0 - T0:.3f})/{c1 - c0:.3f}\\,0\\,1))")
            if sh['punch']: fac.append("(1+0.15*(" + '+'.join(f"between(t\\,{p0 - T0:.3f}\\,{p1 - T0:.3f})" for p0, p1 in sh['punch']) + "))")
            Z = '(' + '*'.join(fac) + ')'
            pre += (f"scale=w='2*trunc(960*{Z})':h='2*trunc(540*{Z})':eval=frame:flags=lanczos,"
                    f"crop=1920:1080:'960*({Z}-1)':'300*({Z}-1)',")
        vf = pre + ('trim=end_frame=1,' if o[0] in ('freeze', 'freeze0') else '') + 'tpad=stop_mode=clone:stop_duration=30,fps=25'
        cmd = ['-ss', f'{max(0, st):.3f}', '-i', FILE[sh['src']]]
    if vf and '[1:v]' in vf: cmd += ['-loop', '1', '-framerate', '25', '-i', f'{ROOT}/work/plate_front.png']   # clean room plate: one lamp only
    flt = [] if vf is None else (['-filter_complex', vf] if ('split' in vf or '[1:v]' in vf) else ['-vf', vf])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, *flt, '-frames:v', str(n), *enc, out], check=True)
open(f'{d}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in lst))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', '-c', 'copy', f'{ROOT}/work/base.mp4'], check=True)
json.dump(shots, open(f'{ROOT}/build/shots.json', 'w'), indent=0)
print(f"{len(segs)} segments, {sum(1 for s in shots if s['move'])} moves, {sum(len(s['punch']) for s in shots)} punches, {sum(len(s['slides']) for s in shots)} slides, {NF} frames")

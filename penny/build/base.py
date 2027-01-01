"""Rich vs Freedom (car) — base video layer, 1080p25, hard cuts on the shot list.
F  = FRONT render (look 76), eased 6% push-in / pull-out on every other long take; the last shot pushes 8% over the whole close.
FC = FRONT close-up: a tighter crop (1.3x) of the same front render, face in the upper third.
S  = SIDE render (look 77) full frame (his words sit on the left, in front of him).
VO = word-matched stock clip with a slow 6% push and one grade; black under full cards.
Renders are frame-locked to the master audio, so timeline t = render t.  -> work/base.mp4"""
import json, os, subprocess
ROOT = '/home/user/Btube/penny'; FPS = 25
SH = json.load(open(f'{ROOT}/build/shots_timed.json')); B = json.load(open(f'{ROOT}/build/broll.json'))
END = SH[-1]['c1']
segs = []; nlong = 0
for o in SH:
    a, b = o['c0'], o['c1']
    if o['ang'] == 'VO':
        rolls = [r for r in B if r['shot'] == o['n']]
        if not rolls: segs.append(dict(kind='black', t0=a, t1=b)); continue
        for r in rolls: segs.append(dict(kind='broll', t0=r['t0'], t1=r['t1'], id=r['id'], ss=r.get('ss', 0.3)))
    else:
        mv = None
        if o['ang'] == 'F' and b - a >= 6:
            nlong += 1; mv = 'in' if nlong % 2 else 'out'
        if o is SH[-1]: mv = 'close'
        segs.append(dict(kind=o['ang'], t0=a, t1=b, move=mv, src=o.get('src', a) - a))   # src: shot moved on the timeline, render read at its old time
d = f'{ROOT}/work/base'; os.makedirs(d, exist_ok=True); lst = []
enc = ['-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an']
LOOK = 'null'  # Main Monk look already in the footage;   # presenter: gentle contrast, keep skin natural
GRADE = 'eq=contrast=1.07:saturation=0.95:brightness=-0.03,colorbalance=rs=-0.02:bs=0.03:rh=0.05:gh=0.015:bh=-0.04'
f_prev = 0
for i, s in enumerate(segs):
    f0, f1 = round(s['t0'] * FPS), round(s['t1'] * FPS)
    f0 = f_prev; n = f1 - f0; f_prev = f1
    if n <= 0: continue
    out = f'{d}/s{i:03d}.mp4'; lst.append(out); T0 = f0 / FPS; D = (f1 - f0) / FPS
    if os.environ.get('SKIP') and os.path.exists(out): continue
    if os.environ.get('ONLY') and i not in map(int, os.environ['ONLY'].split(',')): continue   # re-make just these segments
    if os.environ.get('ONLY'): print('seg', i, s['kind'], f0, f1)
    if s['kind'] == 'black':
        cmd = ['-f', 'lavfi', '-i', f'color=c=0x0A0A0A:s=1920x1080:r={FPS}']; vf = 'null'
    elif s['kind'] == 'broll':
        Z = f"(1+0.06*t/{D + 0.5:.3f})"
        vf = (f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=25,"
              f"scale=w='2*trunc(960*{Z})':h='2*trunc(540*{Z})':eval=frame:flags=lanczos,crop=1920:1080:'(iw-1920)/2':'(ih-1080)/2',{GRADE}")
        cmd = (['-loop', '1', '-i', f"{ROOT}/assets/illus/{s['id']}"] if str(s['id']).endswith('.png')   # illustration still (Monk 2: personal stories)
               else ['-stream_loop', '-1', '-ss', str(s.get('ss', 0.3)), '-i', f"{ROOT}/clips/{s['id']}.mp4"])
    else:
        src = f"{ROOT}/work/look/{'side' if s['kind'] == 'S' else 'front'}_look.mp4"   # Main Monk presenter look (look2.py)
        u = f"clip(t/{D:.3f}\\,0\\,1)"; e = f"(3*pow({u}\\,2)-2*pow({u}\\,3))"
        if s['kind'] == 'FC': Z, cx, cy = '1.3', 940, 280
        elif s['kind'] == 'F' and s['move'] == 'in': Z, cx, cy = f"(1+0.06*{e})", 940, 330
        elif s['kind'] == 'F' and s['move'] == 'out': Z, cx, cy = f"(1.06-0.06*{e})", 940, 330
        elif s['kind'] == 'F' and s['move'] == 'close': Z, cx, cy = f"(1+0.08*{u})", 940, 330
        elif s['kind'] == 'S': Z, cx, cy = '1.2', 0, 150   # side: tighter, anchored left so he sits right of centre
        else: Z, cx, cy = None, 0, 0
        vf = (f"scale=w='2*trunc(960*{Z})':h='2*trunc(540*{Z})':eval=frame:flags=lanczos,"
              f"crop=1920:1080:'min(iw-1920\\,max(0\\,{cx}*{Z}-{cx}))':'min(ih-1080\\,max(0\\,{cy}*{Z}-{cy}))'," if Z else '') + LOOK
        cmd = ['-ss', f"{T0 + s.get('src', 0):.3f}", '-i', src]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-vf', vf, '-frames:v', str(n), *enc, out], check=True)
if os.environ.get('ONLY'): raise SystemExit
open(f'{d}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in lst))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt', '-c', 'copy', f'{ROOT}/work/base.mp4'], check=True)
print(len(lst), 'segments', round(f_prev / FPS, 2), 's')

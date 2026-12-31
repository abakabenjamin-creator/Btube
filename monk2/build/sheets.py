# Contact sheets of the reference: 1 frame/s, spoken words and detected cuts under each tile.
import json, sys
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]; skip = [(317, 421)]
S = json.load(open(f'{d}/words.json')); W = [w for s in S for w in s['words']]
C = [float(l.split()[0]) for l in open(f'{d}/cuts.txt')]
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
ts = [t for t in range(1, 1281) if not any(a <= t < b for a, b in skip)]
tw, th, cols, rows = 320, 144, 6, 6
for k in range(0, len(ts), cols * rows):
    s = Image.new('RGB', (cols * tw, rows * (th + 36)), '#111'); g = ImageDraw.Draw(s)
    for i, t in enumerate(ts[k:k + cols * rows]):
        x, y = (i % cols) * tw, (i // cols) * (th + 36)
        s.paste(Image.open(f'{d}/f1/{t:05d}.jpg').resize((tw, th)), (x, y))
        cut = any(t - 1 < c <= t for c in C)
        words = ''.join(w['w'] for w in W if t - 1.2 <= w['s'] <= t + 0.2).strip()
        g.text((x + 3, y + th + 1), f"{t // 60}:{t % 60:02d}" + ('  CUT' if cut else ''), fill='#ff5555' if cut else 'cyan', font=f)
        g.text((x + 3, y + th + 18), words[:48], fill='yellow', font=f)
    s.save(f'{d}/sheet_{k // (cols * rows):02d}.jpg', quality=85)
print(len(ts), 'frames')

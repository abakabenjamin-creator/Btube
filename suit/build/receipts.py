"""Source receipts from the real documents: page render + gold highlight on the key line, plus a close crop.
-> assets/receipts/<name>.png (full page, 1920 wide) and <name>_z.png (16:9 close crop)"""
import subprocess, re, os
from PIL import Image, ImageDraw
D = '/home/user/Btube/suit/assets/receipts/'; DPI = 220
def words(pdf, page):
    x = subprocess.run(['pdftotext', '-bbox', '-f', str(page), '-l', str(page), pdf, '-'], capture_output=True, text=True).stdout
    pw = float(re.search(r'<page width="([\d.]+)"', x).group(1))
    return pw, [(float(a), float(b), float(c), float(d), w) for a, b, c, d, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', x)]
def find(ws, seq):   # bbox of a run of words
    n = len(seq)
    for i in range(len(ws) - n + 1):
        if all(ws[i + k][4] == seq[k] for k in range(n)): return ws[i:i + n]
    raise KeyError(seq)
def make(name, pdf, page, lines, zoom_on):
    subprocess.run(['pdftoppm', '-r', str(DPI), '-f', str(page), '-l', str(page), '-png', '-singlefile', pdf, f'/tmp/claude-0/s/922843399057/scratchpad/{name}'], check=True)
    im = Image.open(f'/tmp/claude-0/s/922843399057/scratchpad/{name}.png').convert('RGB'); k = DPI / 72
    pw, ws = words(pdf, page)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); boxes = []
    for seq in lines:
        r = find(ws, seq.split()); x0 = min(w[0] for w in r) * k - 8; y0 = min(w[1] for w in r) * k - 6; x1 = max(w[2] for w in r) * k + 8; y1 = max(w[3] for w in r) * k + 6
        d.rectangle([x0, y0, x1, y1], fill=(255, 210, 31, 120)); boxes.append((x0, y0, x1, y1))
    from PIL import ImageChops
    hl = Image.new('RGB', im.size, (255, 255, 255)); hl.paste((255, 222, 90), mask=ov.split()[3].point(lambda v: 255 if v else 0)); im = ImageChops.multiply(im, hl)
    W = 1920; im2 = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS); im2.save(D + name + '.png')
    bx = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)); cx = (bx[0] + bx[2]) / 2; cy = (bx[1] + bx[3]) / 2
    cw = max(bx[2] - bx[0] + 240, im.width * 0.62); ch = cw * 9 / 16
    cx = min(max(cx, cw / 2), im.width - cw / 2)
    im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((1920, 1080), Image.LANCZOS).save(D + name + '_z.png')
    print(name, im2.size)
make('scf', D + 'dl/scf23.pdf', 21, ['Retirement accounts 50.5 54.3 75.3 86.9 15 295.8 334.0 13'], 0)
make('bo', D + 'dl/bo.pdf', 1, ['Of 66,465 households', 'those that trade most earn an annual return', 'of 11.4 percent, while the market returns 17.9 percent.'], 2)

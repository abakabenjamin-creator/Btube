"""Full-timeline QA: one frame every STEP seconds of the finished file, labelled with time, shot, angle and the words
being spoken at that moment. 5 x 6 frames per sheet. Inspect every sheet before delivery.
usage: python3 build/qa_sheets.py [video] [outdir] [step] [t0] [t1]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
stem = [f for f in os.listdir(f'{ROOT}/out') if f.endswith('_1080p_upload.mp4')]
VID = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/out/{stem[0]}'
OUT = sys.argv[2] if len(sys.argv) > 2 else f'{ROOT}/work/qa'
STEP = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
S = json.load(open(f'{ROOT}/build/shots_timed.json')); W = json.load(open(f'{ROOT}/build/words.json'))
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VID], capture_output=True, text=True).stdout)
T0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
T1 = float(sys.argv[5]) if len(sys.argv) > 5 else dur - 0.1
os.makedirs(OUT, exist_ok=True)
fn = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
TW, TH, IH = 384, 252, 216
times = []; t = T0
while t <= T1: times.append(round(t, 2)); t += STEP
# all frames in one decode pass: fps filter at the step rate, scaled
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{T0:.2f}', '-i', VID, '-t', f'{T1 - T0 + 0.05:.2f}', '-vf', f'fps=1/{STEP},scale={TW}:{IH}',
                         '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
tiles = []
for t in times:
    b = proc.stdout.read(TW * IH * 3)
    if len(b) < TW * IH * 3: break
    sh = next((o for o in S if o['c0'] <= t < o['c1']), None)
    ws = ' '.join(w['w'].strip() for w in W if t - 1.3 <= w['s'] <= t + 0.3)[-56:]
    tile = Image.new('RGB', (TW, TH), '#111'); tile.paste(Image.frombytes('RGB', (TW, IH), b), (0, 0))
    lab = f"{t:.0f}s {sh['n']}{sh['ang']}" if sh else f"{t:.0f}s end"
    d = ImageDraw.Draw(tile); d.text((3, 219), lab, fill='cyan', font=fn); d.text((3, 235), ws, fill='yellow', font=fn); tiles.append(tile)
proc.stdout.close(); proc.wait()
per = 30
for k in range(0, len(tiles), per):
    sh = Image.new('RGB', (5 * TW, 6 * TH))
    for i, x in enumerate(tiles[k:k + per]): sh.paste(x, ((i % 5) * TW, (i // 5) * TH))
    sh.save(f'{OUT}/qa_{k // per:02d}.jpg', quality=80)
print(len(tiles), 'frames', (len(tiles) + per - 1) // per, 'sheets ->', OUT)

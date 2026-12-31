"""Source clips for HeyGen lip-sync: existing First $100,000 avatar footage (already generated in HeyGen), cut to line up
frame for frame with voice/<angle>_cut.wav (each span + the 0.6 s gap angle_cut.py puts after it). Footage per span =
the rhythm-matched stretch picked by match_lips.py.  usage: lipsync_src.py front|side -> work/lips/<angle>_src.mp4"""
import json, sys, subprocess
R = '/home/user/Btube/million/'; SRC = '/home/user/Btube/first100k/renders/'; ANG = sys.argv[1]; FPS = 25; GAP = 0.6
P = json.load(open(R + f'build/{ANG}_lips.json')); M = json.load(open(R + f'build/{ANG}_map.json'))['spans']
assert len(P) == len(M)
import os
TMP = R + f'work/lips/{ANG}_parts/'; os.makedirs(TMP, exist_ok=True); lst = []
for i, (p, m) in enumerate(zip(P, M)):
    d = (m['t1'] - m['t0']) + (GAP if i < len(M) - 1 else 0); n = max(1, round(d * FPS)); fn = TMP + f'{i:03d}.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f"{p['src']:.3f}", '-i', SRC + f'{ANG}.mp4', '-frames:v', str(n),
                    '-an', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', fn], check=True)
    lst.append(f"file '{fn}'")
open(TMP + 'list.txt', 'w').write('\n'.join(lst) + '\n')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', TMP + 'list.txt', '-c', 'copy',
                R + f'work/lips/{ANG}_src.mp4'], check=True)

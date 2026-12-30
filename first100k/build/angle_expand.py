"""Put a short angle render back on the full timeline: renders/<angle>_cut.mp4 -> renders/<angle>.mp4 (full voice length),
that angle's frames exactly where build/<angle>_map.json says, black elsewhere (never used: the look pass skips them and
base.py only takes that angle's shots). Streams frame by frame (low memory). Everything downstream is unchanged.
usage: angle_expand.py front|side"""
import sys, json, subprocess, numpy as np
ROOT = '/home/user/Btube/first100k/'; ANG = sys.argv[1]
M = json.load(open(ROOT + f'build/{ANG}_map.json')); F = M['fps']; W, H = 1920, 1080; FS = W * H * 3; N = round(M['duration'] * F)
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', ROOT + f'renders/{ANG}_cut.mp4', '-vf', f'fps={F},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-pix_fmt', 'yuv420p', ROOT + f'renders/{ANG}.mp4'], stdin=subprocess.PIPE)
black = bytes(FS); rpos = 0; last = black; out = 0; short = 0
def read_to(k):   # advance the short render to frame k, return it
    global rpos, last
    while rpos <= k:
        b = rd.stdout.read(FS)
        if len(b) < FS: return None
        last = b; rpos += 1
    return last
for s in M['spans']:
    f0, f1, r0 = round(s['t0'] * F), round(s['t1'] * F), round(s['r0'] * F)
    while out < f0: wr.stdin.write(black); out += 1
    for j in range(f1 - f0):
        b = read_to(r0 + j)
        if b is None: b = last; short += 1          # render a frame or two shorter than the audio: hold the last frame
        wr.stdin.write(b); out += 1
while out < N: wr.stdin.write(black); out += 1
wr.stdin.close(); wr.wait(); rd.kill()
print(f'{ANG}.mp4 {out} frames (expected {N})' + (f', {short} held frames at span ends' if short else ''))

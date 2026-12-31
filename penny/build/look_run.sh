#!/bin/bash
# Locked presenter look (look4: Main Monk skin smoothness + True wisdom room/skin colour) on both cameras.
# 3 front chunks balanced by used seconds + 1 side chunk, run in parallel (4 cores, ~2.5 h for a 10-min video).
# Joins the chunks, dropping the one duplicate frame ffmpeg -ss puts at the start of chunks 2 and 3, and checks the frame count.
# usage: bash build/look_run.sh      (needs renders/front.mp4, renders/side.mp4, build/shots_timed.json)
set -e; cd "$(dirname "$0")/.."
mkdir -p work/look4 work/look
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 renders/front.mp4)
read T1 T2 < <(python3 - <<'P'
import json
S = [(o['c0'] - 0.6, o['c1'] + 0.6) for o in json.load(open('build/shots_timed.json')) if o['ang'] in ('F', 'FC')]
tot = sum(b - a for a, b in S); out = []; acc = 0
for a, b in S:
    for k in (1, 2):
        if len(out) < k and acc + (b - a) >= tot * k / 3: out.append(round(a + tot * k / 3 - acc, 2))
    acc += b - a
print(*out)
P
)
echo "front chunks: 0-$T1, $T1-$T2, $T2-end"
python3 build/look4.py front work/look4/front_0.mp4 --chunk 0 $T1   > work/look4/front_0.log 2>&1 &
python3 build/look4.py front work/look4/front_1.mp4 --chunk $T1 $T2 > work/look4/front_1.log 2>&1 &
python3 build/look4.py front work/look4/front_2.mp4 --chunk $T2 100000 > work/look4/front_2.log 2>&1 &
python3 build/look4.py side  work/look4/side_0.mp4  --chunk 0 100000 > work/look4/side_0.log 2>&1 &
wait
[ $(grep -l "^done" work/look4/*.log | wc -l) -eq 4 ] || { echo "a look chunk failed: see work/look4/*.log"; exit 1; }
# ffmpeg -ss sometimes adds one duplicate frame at the start of chunks 2 and 3, sometimes not: trim only when the sum is over
CNT() { ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$1"; }
SUM=$(( $(CNT work/look4/front_0.mp4) + $(CNT work/look4/front_1.mp4) + $(CNT work/look4/front_2.mp4) ))
TR=""; [ "$SUM" -gt "$(CNT renders/front.mp4)" ] && TR="trim=start_frame=1,"
ffmpeg -nostdin -v error -y -i work/look4/front_0.mp4 -i work/look4/front_1.mp4 -i work/look4/front_2.mp4 -filter_complex \
 "[0:v]setpts=PTS-STARTPTS[a];[1:v]${TR}setpts=PTS-STARTPTS[b];[2:v]${TR}setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0,fps=25[v]" \
 -map "[v]" -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p work/look/front_look.mp4
N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 work/look/front_look.mp4)
WANT=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 renders/front.mp4)
echo "front_look $N frames (render $WANT)"; [ "$N" = "$WANT" ] || { echo "frame count mismatch: check the chunk joins"; exit 1; }
mv work/look4/side_0.mp4 work/look/side_look.mp4; rm -f work/look4/front_?.mp4
echo "look done: work/look/front_look.mp4, work/look/side_look.mp4"

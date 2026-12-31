#!/bin/bash
# graphics layer (PNG frames from the engine) over the base cut, in parallel parts; then master audio -> out/
set -e; cd "$(dirname "$0")/.."; mkdir -p work/comp out
END=$(python3 -c "import json;print(json.load(open('build/shots_timed.json'))[-1]['c1'])")
N=${N:-4}
for i in $(seq 0 $((N-1))); do
  T0=$(python3 -c "print(round($END*$i/$N*25)/25)"); T1=$(python3 -c "print(round($END*($i+1)/$N*25)/25)")
  ( node build/render.js pipe $T0 $T1 25 2> work/comp/render_$i.log | \
    ffmpeg -v error -y -ss $T0 -t $(python3 -c "print($T1-$T0)") -i work/base.mp4 -f image2pipe -framerate 25 -i - \
      -filter_complex "[0:v][1:v]overlay=format=auto,format=yuv420p" -c:v libx264 -preset medium -crf 17 -r 25 -an work/comp/part_$i.mp4 ) &
done
wait
for i in $(seq 0 $((N-1))); do echo "file '$PWD/work/comp/part_$i.mp4'"; done > work/comp/list.txt
# end card (owner's Subscribe or Follow card), full screen after the last line
EC=$(python3 -c "import json;e=json.load(open('build/scenes.json')).get('endcard');print(f\"{e['t0']} {e['t0']+e['dur']}\" if e else '')")
if [ -n "$EC" ]; then set -- $EC
  node build/render.js pipe $1 $2 25 2> work/comp/render_end.log | ffmpeg -v error -y -f lavfi -i color=black:s=1920x1080:r=25 -f image2pipe -framerate 25 -i - \
    -filter_complex "[0:v][1:v]overlay=format=auto:shortest=1,format=yuv420p" -c:v libx264 -preset medium -crf 17 -r 25 -an work/comp/part_end.mp4
  echo "file '$PWD/work/comp/part_end.mp4'" >> work/comp/list.txt; fi
ffmpeg -v error -y -f concat -safe 0 -i work/comp/list.txt -c copy work/comp/video.mp4
ffmpeg -v error -y -i work/comp/video.mp4 -i work/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest out/PennyCompound_1080p.mp4
ls -la out

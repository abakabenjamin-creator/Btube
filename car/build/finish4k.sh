#!/bin/bash
# 4K: parallel native-4K graphics composite -> master (H.264 CRF 16, -14 LUFS) + a sendable HEVC copy sized to MB
set -e; cd "$(dirname "$0")/.."; N=4; MB=${MB:-385}
END=$(ffprobe -v error -show_entries format=duration -of csv=p=0 work/base.mp4)
for i in $(seq 0 $((N-1))); do
  T0=$(python3 -c "print(round($END*$i/$N*25)/25)"); T1=$(python3 -c "print(round($END*($i+1)/$N*25)/25)")
  bash build/comp4k.sh $i $T0 $T1 &
done; wait
for i in $(seq 0 $((N-1))); do echo "file '$PWD/work/comp4k/part_$i.mp4'"; done > work/comp4k/list.txt
ffmpeg -v error -y -f concat -safe 0 -i work/comp4k/list.txt -c copy work/comp4k/video.mp4
M=$(ffmpeg -nostats -i work/mix.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
get(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i work/mix.wav -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,aresample=48000" -c:a aac -b:a 256k work/comp4k/audio.m4a
ffmpeg -v error -y -i work/comp4k/video.mp4 -i work/comp4k/audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart -shortest out/RichFreedom_Car_4K_master.mp4
echo MASTER_DONE
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 work/comp4k/video.mp4)
VB=$(python3 -c "print(int(($MB*8*1000*1000/$DUR-260000)/1000))")
cd work/comp4k
ffmpeg -v error -y -i video.mp4 -c:v libx265 -preset fast -b:v ${VB}k -x265-params pass=1:log-level=error -an -f null /dev/null
ffmpeg -v error -y -i video.mp4 -i audio.m4a -map 0:v -map 1:a -c:v libx265 -preset fast -b:v ${VB}k -x265-params pass=2:log-level=error -tag:v hvc1 -c:a copy -movflags +faststart -shortest ../../out/RichFreedom_Car_4K.mp4
cd ../..; ls -la out; echo ALLDONE

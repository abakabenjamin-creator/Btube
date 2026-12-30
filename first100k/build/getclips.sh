#!/bin/bash
# download every clip in broll.json (Mixkit, 1080p if available)
cd /home/user/Btube/first100k && mkdir -p clips
for id in $(python3 -c "import json;print(' '.join(sorted({str(o['id']) for o in json.load(open('build/broll.json'))})))"); do
  [ -s clips/$id.mp4 ] && continue
  for r in 1080 720; do curl -sfL -A Mozilla/5.0 -o clips/$id.mp4 https://assets.mixkit.co/videos/$id/$id-$r.mp4 && break; done
  sleep 2
done
ls clips | wc -l

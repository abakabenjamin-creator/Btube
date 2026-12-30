#!/bin/bash
# Start a new Btube video project from the proven car pipeline.
# usage: new_project.sh <folder> <FileStem> "<Video title>"
#   e.g. new_project.sh rent Rent_vs_Own "Rent vs Own"
# Copies the generic build scripts + graphics engine from car/, rewrites paths/names,
# and leaves the per-video files (shots.py, scenes.py, broll.py, sources.js, music cues) as worked examples to rewrite.
set -e
DIR=$1; STEM=$2; TITLE=$3
[ -z "$DIR" ] || [ -z "$STEM" ] || [ -z "$TITLE" ] && { echo "usage: $0 <folder> <FileStem> \"<Video title>\""; exit 1; }
R=/home/user/Btube; SRC=$R/car; DST=$R/$DIR
[ -e "$DST" ] && { echo "$DST already exists"; exit 1; }
mkdir -p $DST/{build,web,voice,renders,clips,assets/receipts,assets/music,assets/stock,work,out}
cp $SRC/make_shotlist.py $DST/
cp $SRC/voice/build.py $DST/voice/
for f in angle_cut.py angle_expand.py transcribe.py timing.py scenes.py broll.py base.py composite.sh music.py look2.py comp4k.sh finish4k.sh sources.js mixkit.py croprc.py getclips.sh render.js; do cp $SRC/build/$f $DST/build/; done
cp $SRC/web/engine.js $SRC/web/index.html $DST/web/
ln -s ../suit/node_modules $DST/node_modules
cp $SRC/shots.py $DST/shots_example.py      # format reference: (section, angle, exact line, on-screen note)
# paths, file names, title
grep -rlI . $DST --exclude-dir=node_modules | while read f; do
  sed -i -e "s#/home/user/Btube/car#$DST#g" -e "s#RichFreedom_Car#$STEM#g" -e "s#Rich vs Freedom (the car)#$TITLE#g" \
         -e "s#/tmp/claude-0/s/[0-9]*/scratchpad/car_pre.wav#$DST/work/voice_pre.wav#g" "$f"
done
chmod +x $DST/build/*.sh
echo "created $DST"
echo "next: write $DST/shots.py from the script (see shots_example.py), then: python3 make_shotlist.py > SHOT_LIST.md"

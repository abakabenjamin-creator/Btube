#!/bin/bash
# Start a new Btube video project from the LOCKED template: first100k/ ("The First $100,000", owner: "the best one").
# usage: new_project.sh <folder> <FileStem> "<Video title>"
#   e.g. new_project.sh rent Rent_vs_Own "Rent vs Own"
# Copies the build scripts, graphics engine, locked presenter look (look4 + tw_look.json), censor beep and
# per-angle render scripts, rewrites paths/names, and leaves the per-video files (shots.py, scenes.py, broll.py,
# sources.js, music CUES, censor SPANS) as worked examples to rewrite.
set -e
DIR=$1; STEM=$2; TITLE=$3
[ -z "$DIR" ] || [ -z "$STEM" ] || [ -z "$TITLE" ] && { echo "usage: $0 <folder> <FileStem> \"<Video title>\""; exit 1; }
R=/home/user/Btube; SRC=$R/first100k; DST=$R/$DIR
[ -e "$DST" ] && { echo "$DST already exists"; exit 1; }
mkdir -p $DST/{build,web,voice,renders,clips,assets/receipts,assets/music,assets/stock,assets/sfx/dl,work,out}
cp $SRC/make_shotlist.py $DST/
cp $SRC/voice/build.py $DST/voice/
for f in angle_cut.py angle_expand.py transcribe.py timing.py scenes.py broll.py base.py composite.sh music.py censor.py \
         look4.py look_run.sh tw_look.json tw_fit.py tw_fit_side.py comp4k.sh finish4k.sh sources.js mixkit.py croprc.py getclips.sh render.js; do
  cp $SRC/build/$f $DST/build/; done
cp $SRC/web/engine.js $SRC/web/index.html $DST/web/
cp $SRC/assets/music/sfx_*.mp3 $DST/assets/music/                       # whoosh / cash / stamp
cp "$(dirname "$0")/../assets/tv_censor_beep_mixkit1083.wav" $DST/assets/sfx/dl/1083.wav   # TV censor beep (owner approved)
ln -s ../suit/node_modules $DST/node_modules
cp $SRC/shots.py $DST/shots_example.py      # format reference: (section, angle, exact line, on-screen note)
# paths, file names, title
grep -rlI . $DST --exclude-dir=node_modules | while read f; do
  sed -i -e "s#/home/user/Btube/first100k#$DST#g" -e "s#First100K#$STEM#g" -e "s#The First \\\$100,000#$TITLE#g" "$f"
done
sed -i 's|^SPANS = .*|SPANS = []   # (t0, t1) seconds of each word to bleep, from build/words.json|' $DST/build/censor.py
chmod +x $DST/build/*.sh
echo "created $DST"
echo "next: write $DST/shots.py from the script (see shots_example.py), then: python3 make_shotlist.py   (writes SHOT_LIST.md itself)"

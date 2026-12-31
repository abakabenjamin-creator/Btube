# Btube video pipeline: commands and file formats

Every step below was run end to end on `car/`, `suit/` and `first100k/` ("The First $100,000", 10:46, the locked template that `new_project.sh` copies).
`new_project.sh` copies those scripts into a new folder `P=/home/user/Btube/<folder>` with paths rewritten.
All commands run from `$P` unless noted. Times are for a ~12-minute video on this 4-core container.

## Contents
1. Project setup
2. Shot split (front / side / voiceover)
3. Voice (HeyGen, Real Acent#1)
4. Avatar renders (HeyGen, looks 76 / 77)
5. Word timing
6. Graphics cards (scenes.py)
7. B-roll (broll.py, Mixkit)
8. Source screens (sources.js)
9. Presenter look (look4, locked)
10. Base cut, soundtrack, composite, 1080p delivery
11. 4K
12. Commit, push, deliver

---

## 1. Project setup
```bash
bash /home/user/Btube/.claude/skills/btube-video/scripts/new_project.sh <folder> <FileStem> "<Title>"
```
Save the user's script verbatim as `$P/script_raw.txt`. Add `<folder>/clips/`, `renders/`, `out/`, `work/`, `preview/`, `node_modules`, `build/*.log` and `assets/music/*.wav` to `.gitignore` (big binaries never go in git).

## 2. Shot split
Write `$P/shots.py` (format in `shots_example.py`):
```python
SH = [('HOOK', 'VO', 'Forty-five thousand dollars.', 'Close-up: window sticker, "$45,000" in gold'),
      ('HOOK', 'F',  "That's what the sticker says.", ''), ...]
```
- Section names in caps (HOOK, STORY, numbered framework parts, CLOSE ...); they drive the music cues later.
- Angles: `F` front wide, `FC` front close-up (takeaways), `S` side (short asides, "and I'm going to…"), `VO` voiceover (b-roll, cards, source screens).
- The line text must be the user's exact words, in order, covering the whole script; timing aligns these words to the audio.
- Targets from Monk 1 (`monk1/angles/angle_pattern.md`): FRONT 40–50 %, SIDE 12–20 %, VO 35–45 %, 10–15 angle changes a minute. Put every number, statistic, list and story beat on VO so it can be shown.

Then `python3 make_shotlist.py` writes SHOT_LIST.md with the mix table (do not redirect its output into the file). Show the user the table and a few sample rows before spending HeyGen credits.

## 3. Voice
Follow `VOICE_DEFAULTS.md` exactly. In short:
- Split the script at paragraph breaks into `voice/part1.txt`, `part2.txt`… (each ≤ 5,000 characters).
- `create_speech` for each part: voice_id `da717a882e2e40a7a6d0010f69cc8d37`, expressiveness 0.5, speed 1.0, no tags. Save audio as `voice/partN.wav` and the word timestamps as `voice/wordsN.json`.
- `python3 voice/build.py` adds the 0.25 / 0.5 / 1.0 s pauses with room tone, repairs clicks, applies the clean-up chain and writes `voice/<Stem>_voice.wav` and `.mp3`. It prints duration and wpm; check there are no clicks and the transcript matches.
- If a speech call errors or times out, ask the user before retrying (one automatic backoff retry only when the error says retryable).

## 4. Word timing (before the renders: the per-angle cut needs it)
```bash
python3 build/transcribe.py      # faster-whisper small.en → build/words.json  [{w, s, e}]
python3 build/timing.py          # aligns shots.py words → build/shots_timed.json  [{n, sec, ang, text, vis, t0, t1, c0, c1}]
```
`t0/t1` = first/last word of the shot, `c0/c1` = cut points (midpoints between shots). Whisper writes numbers as digits ("45", "$700,000"); `wt()` in scenes.py falls back to the nth digit token for number words.

## 5. Avatar renders: one short audio per angle (RULE: never the full script on an angle)
- Cut the voice per angle (needs `build/shots_timed.json`):
  ```bash
  python3 build/angle_cut.py front   # FRONT + close-up lines -> voice/front_cut.mp3, build/front_map.json
  python3 build/angle_cut.py side    # SIDE lines only        -> voice/side_cut.mp3,  build/side_map.json
  ```
  Each prints its render length and credit estimate (~20 credits per rendered minute). VO lines go on neither.
- Upload each cut: `create_asset_upload` → PUT the mp3 → `complete_asset_upload`, keep both `asset_id`s.
- Look IDs (same person, same room as Suit and Car):
  - FRONT: "Benjamin Abaka -- 76", avatar_id `4e80b49a77ea4c22934e14d663407bd2` ← `front_cut.mp3`
  - SIDE: "Benjamin Abaka -- 77", avatar_id `3f38263c37c44704921dfde280ced380` ← `side_cut.mp3`
- `create_video_from_avatar` once per angle with that angle's `audioAssetId`: 1080p, 16:9, motion expressiveness "less", default engine.
  Never the full voice. Confirm the credit cost with the user first.
- Record ids in `$P/heygen_renders.json` (format: `car/heygen_renders.json`).
- Poll `get_video` (never resubmit to check progress). Download to `renders/front_cut.mp4` and `renders/side_cut.mp4`, then
  ```bash
  python3 build/angle_expand.py front   # -> renders/front.mp4 on the full timeline (black where front isn't used)
  python3 build/angle_expand.py side    # -> renders/side.mp4
  ```
  Check the printed frame count equals duration × 25. From here timeline time = render time, as before.
- While renders run, do steps 6–8.

## 6. Graphics cards
Rewrite `build/scenes.py` for this script (keep the helper functions at the top, replace the card list). Helpers:
- `wt(n, 'word', nth)` word start time inside shot n; `a0(n)/a1(n)` shot audio start/end.
- `card([...], t0, t1)` full-screen black card; `vc(n, [...])` card covering VO shot n; `ov(t0, t1, [...])` overlay on footage.
- Elements: `T` text, `BIG`, `NUM` (counter, `fmt='money'|'plain'`, prefix/suffix), `GT` gold tag, `SRC` source line, `receipt(n, name, a, b, credit)` source screen, `listcard(n, k, a, b)` framework list with item k active, `calc`, `typed`, bars, `tline` value curve, `chart`, `map4` bubble map, `icons`, `stamp`, `app`, `cars`, `figure`, clipboard checklist.
- Engine: `web/engine.js` (Canvas2D). New element types go in `EL.<name>`.
- `python3 build/scenes.py` → `build/scenes.json`.
- Check: `cd web && node ../build/render.js stills t1,t2,... <outdir>` renders PNG stills at any times. Make a labelled contact sheet of every VO shot at 20 %, 55 % and 90 % with the spoken text under it and read every frame (see editing_rules.md).

## 7. B-roll
- Search: `python3 build/mixkit.py "query one" "query two" ... > build/mixkit_searchN.txt` (scrapes Mixkit, 8 s per request, backs off on HTTP 429; cache in `assets/stock/search_cache.json`).
- Preview candidates before choosing: download to the scratchpad, grab a frame at 2 s, make a labelled grid and look at it.
- Plan in `build/broll.py`: `PLAN = {shot: ([clip ids], [cut words])}`; cut words split the shot so each clip changes on the word it shows.
- `python3 build/broll.py && bash build/getclips.sh` (tries `-1080.mp4`, then `-720.mp4`).
- HeyGen's `search_audio_sounds` is for audio only; for 1080p/4K video a Pexels API key is needed (`request_credential` for api.pexels.com, if the user wants it).

## 8. Source screens
- Entries in `build/sources.js`: name, URL, needle text. It opens the page, removes ads/fixed/sticky/video players/off-site image links, zooms 1.7, wraps the sentence with the needle in a gold highlight and screenshots 1920×1080 into `assets/receipts/<name>.png`.
- `node build/sources.js <name> ...` then `python3 build/croprc.py <name> ...` crops to the article text so the quote fills the frame.
- Look at every screenshot: no ads, no pop-ups, highlighted sentence readable, credit line correct.

## 9. Presenter look: look4, LOCKED (longest step, start as soon as renders land)
`build/look4.py` = Main Monk skin smoothness (look2's face block, Suit texture targets in `suit/build/`, `skinlib.py`) on the True wisdom colour fit (`build/tw_look.json`: 10-term RGB polynomial for the front room, Lab room/skin shift for the side). Only frames used in the edit are processed; unused frames pass through.
```bash
python3 build/look4.py front work/l4 --stills 60,200,400     # raw_/new_ PNGs: check a face crop first
nohup bash build/look_run.sh > work/look_run.log 2>&1 &       # 3 front chunks (balanced by used seconds) + side, joined
```
- `look_run.sh` drops the one duplicate frame `ffmpeg -ss` puts at the start of front chunks 2 and 3 and stops if the joined frame count differs from `renders/front.mp4`.
- Speed: a 10.8-min video (6 min front used) took ~2.5 h on 4 cores. Tell the user the estimate; it uses no HeyGen credits (say "processing", not "rendering").
- Older looks stay for reference only: `look2.py` (Main Monk, Suit room LUT) and `look3.py` (True wisdom only).
- Different avatar or room: re-fit `tw_look.json` with `tw_fit.py` + `tw_fit_side.py` against an owner reference clip.

## 10. Base cut, soundtrack, composite
```bash
python3 build/base.py        # per-shot encodes from work/look/*_look.mp4 + clips → work/base.mp4 (~25 min)
python3 build/music.py       # music cues per section + SFX, ducked under voice → work/mix.wav (+ work/bed.wav for checks)
bash build/composite.sh      # 4 parallel parts: engine PNG frames over base, + work/mix.wav → out/<Stem>_1080p.mp4 (~20 min)
ffmpeg -v error -y -i out/<Stem>_1080p.mp4 -c:v libx264 -preset slow -crf 21 -c:a copy -movflags +faststart out/<Stem>_1080p_upload.mp4
```
- base.py framing: F gets a 6 % eased push on every other shot ≥ 6 s; FC = 1.3× crop centred on the face; S = 1.2× anchored left so he sits right of centre; last shot 8 % push; b-roll 6 % push + warm grade; black under cards.
- music.py: edit `CUES` (section → track, gain) for the new sections. Find tracks with `search_audio_sounds` (type music: one mood per section; type sound_effects: whoosh, cash register, stamp/impact), download into `assets/music/`. Measure the voice-to-music gap with `work/bed.wav`; target 14–20 dB under the voice.
- The upload copy must be under 400 MiB to send with SendUserFile (CRF 21 gave 254–300 MB for 12.5 min).

## 11. 4K
```bash
MB=385 bash build/finish4k.sh   # SCALE=2 native-4K graphics over Lanczos-upscaled base (~35 min),
                                # master out/<Stem>_4K_master.mp4 (H.264 CRF 16, -14 LUFS, ~2.3 GB)
                                # + out/<Stem>_4K.mp4 HEVC two-pass sized to MB (~90 min)
```
Send the sized copy; tell the user the master path and size (too large to send).

## 12. Commit, push, deliver
- Commit scripts, shot list, scenes, receipts, small assets on the session's development branch; push with retries. Never commit renders, clips, out/ or work/.
- Send the upload copy (and 4K copy) with SendUserFile, `display: attach`.

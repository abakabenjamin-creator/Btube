---
name: btube-video
description: Master pipeline for Ben's Btube / Abaka Sika YouTube videos. Turns a script into a finished, edited avatar video in the MAIN MONK style (Monk 1 template). It covers the front/side/voiceover shot split, Real Acent#1 voice in HeyGen, the HeyGen avatar renders (looks 76 front, 77 side), word-synced graphic cards, b-roll matched to the exact words, real source screens, the locked presenter look (Main Monk skin smoothness + True wisdom room and skin colour), TV censor beep only when the script has curse words, a story-driven soundtrack with SFX, and 1080p + 4K exports. Use this skill whenever Ben gives a script and asks to make, generate, produce, render or edit a video, avatar video, YouTube video or "a video like the car/suit/100k one", or asks for any single stage of that process (shot list, voice, avatar renders, edit, graphics, b-roll, music, look, 4K), even if he doesn't name the skill.
---

# Btube video: script to finished video

This is the whole process used for "Rich vs Freedom (the car)", "Suit" and "The First $100,000". The owner called the final First $100,000 cut "the best one" and asked that it be kept as his editing DNA, so **`first100k/` is the template** and its finished file (`first100k/out/First100K_1080p_upload.mp4`) is the reference every new video should match. This skill tells you the order, the decisions, the checkpoints and the rules. Do the work yourself and keep going between checkpoints. The owner is often away, so report progress briefly and give honest time estimates when asked.

Read these before starting. They are short and they are the style law:
- `CLAUDE.md`, `VOICE_DEFAULTS.md`: voice settings and clean-up.
- `monk1/MAIN_MONK_DNA.md`: colours, presenter look, graphics system.
- `monk1/MONK1_DELIVERY.md`: how he talks. Use it when reviewing the shot split.
- **Pick the DNA the owner names** (default Main Monk) and use its editing DNA and script prompt, listed in `CLAUDE.md`. **Voice delivery is the owner's old delivery on every DNA** (`VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md`, normal speed, no slow-down): **Main Monk** (`monk1/`), **Monk 2** (`monk2/MONK2_DNA.md`, `prompts/SCRIPT_PROMPT_MONK2.md`), **Merge Monk** (`mergemonk/MERGE_MONK_DNA.md`, `prompts/SCRIPT_PROMPT_MERGE_MONK.md`). All three use only the brand colours and keep every locked item below.
- `references/pipeline.md` (this skill): exact commands, file formats and timings for each stage.
- `references/editing_rules.md` (this skill): what the owner corrected before, and the QA pass.

## LOCKED EDITING DNA (owner: "keep this always as my editing DNA")
Every new video copies The First $100,000 exactly, unless the owner asks for a change:
- **Presenter look = look4** (`build/look4.py`, run by `build/look_run.sh`): skin **smoothness** from the Main Monk look (band smoothing scaled to face size, real pore texture kept, colour blotches evened) on top of the **True wisdom** room colour and skin tone (`build/tw_look.json`, fitted to the owner's "True wisdom.mp4" reference). No sharpening, no grain. Side camera gets its own measured shift so both cameras match. Never fall back to look2 (too orange, over-sharpened room) or look3 alone (skin not smooth enough).
- **Graphics, b-roll, sources, music, SFX, mix levels, loudness**: exactly as in `first100k/build/` (scenes.py, broll.py, music.py) and `references/editing_rules.md`.
- **Beep ONLY when the script has curse words.** Most videos have none: then there is no beep anywhere, `SPANS` in `build/censor.py` stays empty and `music.py` uses the clean voice. When the script does curse, bleep each word with the TV censor beep (Mixkit #1083, bundled in `assets/`) and star it on screen (`b****`); `music.py` then picks up `voice/<Stem>_voice_bleeped.wav`.
- **Subscribe button stays the original small red "Subscribe" pill top-right, all the time.** Do not redesign it.
- **End card, every video:** after the last spoken line, 8 s full screen of the owner's own card in 16:9: red radial background, "Subscribe or Follow" in white Poppins Bold Italic, then the YouTube logo + "@Abakasika" (reference: `first100k/assets/ref/subscribe_card_owner.jpg`). Fades up from black, slow push-in, whoosh on entry, the closing music plays out under it. Set `ENDCARD` in `build/scenes.py`; `engine.js` draws it, `composite.sh` appends it, `music.py` extends the mix. (8 s also leaves room for YouTube end-screen elements.)
- **Subscribe + bell prompt, once per video, about 2 minutes in:** on a FRONT presenter shot (no card) near 2:00, a hand cursor taps the Subscribe button (it turns grey, "Subscribed"), then taps the bell, which rings with a click and a bell ding (Mixkit #1113, #933). Set `BELL` in `build/scenes.py` (default `a0(<front shot near 2:00>) + 0.5`, needs ~4.6 s of the shot); `engine.js` draws it and `music.py` adds the sounds.
- **Disclaimer, every video, early:** small frosted bar bottom-left for ~7 s on the first FRONT shot: "Disclaimer: this video is for education and entertainment only and is not financial advice..." Set `DISCLAIMER` in `build/scenes.py`; adjust the wording if the topic isn't money.
- **Renders**: FRONT render = the front-view script alone; SIDE render = the side-view script alone. Never the full script on either angle. Same script = reuse (rules below).
- Before delivery, compare a few frames of the new video side by side with the reference file above: same skin, same room colour, same card style.

## The stages

| # | Stage | Output | Typical time (12-min video) |
|---|---|---|---|
| 1 | New project from template | `<folder>/` with scripts | 1 min |
| 2 | Shot split: FRONT / FRONT close-up / SIDE / VOICEOVER | `shots.py`, `SHOT_LIST.md` | 15 min |
| 3 | Voice: Real Acent#1, 0.5, pauses, clean-up | `voice/<Stem>_voice.wav` | 15 min |
| 4 | Word timing (Whisper + alignment) | `build/shots_timed.json` | 5 min |
| 5 | Avatar renders, **one short audio per angle**: look 76 from `voice/front_cut.mp3` (FRONT + close-up lines only), look 77 from `voice/side_cut.mp3` (SIDE lines only); expand back to the timeline | `renders/front.mp4`, `side.mp4` | HeyGen queue |
| 6 | Graphic cards, word-synced | `build/scenes.json` | 1–2 h |
| 7 | B-roll matched to exact words | `build/broll.json`, `clips/` | 1 h |
| 8 | Source screens (real 2026 sources, ad-free) | `assets/receipts/*.png` | 20 min |
| 9 | Locked presenter look (look4) | `work/look/front_look.mp4`, `side_look.mp4` | ~2.5 h compute |
| 10 | Base cut → soundtrack/SFX → composite → upload copy | `out/<Stem>_1080p_upload.mp4` | ~1 h compute |
| 11 | 4K (when asked) | `out/<Stem>_4K.mp4` + master | ~2 h compute |
| 12 | QA, commit, push, send | | |

Stages 6–8 only need the voice and timing, so do them while HeyGen renders. Start stage 9 the moment the renders land, because it is the longest. Run long jobs in the background with `nohup`, and check them with sleeps of about 10 minutes.

## RULE: never render the full script on an avatar angle
The owner's standing rule, repeated by him more than once, so never forget it: **side render = side-view script alone, front render = front-view script alone.** Each angle is rendered from its own separate script/audio containing **only that angle's lines**:
- FRONT render (look 76) = FRONT + FRONT close-up lines only → `python3 build/angle_cut.py front` → `voice/front_cut.mp3`
- SIDE render (look 77) = SIDE lines only → `python3 build/angle_cut.py side` → `voice/side_cut.mp3`
- VOICEOVER lines are rendered on **no** angle (cards, b-roll and source screens cover them).
Never upload the full voice to `create_video_from_avatar`, never render the full video twice. After the renders land,
`python3 build/angle_expand.py front` and `... side` put each short render back on the full timeline, so the look, base cut
and composite run unchanged. Rendering full length on both angles paid for ~437 credits on The First $100,000; the per-angle
way costs about 125 + 48 ≈ 175 credits for the same finished video (~20 credits per rendered minute).
If the owner says not to render, render nothing (HeyGen or local) until told.
**Same script = reuse the existing renders.** If the script (or the part being changed) has already been rendered on HeyGen,
never render it again: re-edit from the existing `renders/*.mp4` (re-grade, re-cut, new graphics, new music). Only lines that
are new or reworded may be rendered, and only on the angle that uses them. A new look, colour or edit never needs a new HeyGen render.

## Checkpoints: stop and ask only here
1. **After the shot split.** Show the mix table (FRONT 40–50 %, SIDE 12–20 %, VO 35–45 %) and a sample of rows. A wrong split is cheap to fix now and expensive after rendering.
2. **Before spending HeyGen credits.** Confirm the voice settings, the looks (76 front, 77 side) and the credit cost of the two short per-angle renders (minutes printed by `angle_cut.py`).
3. **Speech or render errors.** Ask before retrying, and never resubmit a create call to check progress. Poll `get_video` instead.

Everything else is your call: card design, clip choice, music, framing. Make good choices, then report them.

## Start a project
```bash
bash /home/user/Btube/.claude/skills/btube-video/scripts/new_project.sh <folder> <FileStem> "<Title>"
```
This copies the car pipeline (build scripts, graphics engine, voice builder, shot-list printer) with paths and names rewritten. `shots.py`, `build/scenes.py`, `build/broll.py`, `build/sources.js` and the `CUES` list in `build/music.py` are per-video. They arrive as the car's worked examples: rewrite them for the new script and keep their helper code.

## The parts that need judgment

**Shot split.** Use the user's exact words, every line, in order. Put numbers, statistics, lists, stories and named things on VOICEOVER so they can be shown. Use FRONT for direct address, FRONT close-up for takeaways, and SIDE for short asides and setups ("and I'm going to give it to you at the end"). The on-screen note for each VO line plans the visual: card, b-roll or source.

**Graphics.** One idea per card, built from the Monk 1 object set: bubble map, clipboard checklist, list card with the active item, counters, bars, value curve, chart, calculator, phone app, stamp, icons. Every element is anchored to its spoken word. A card is never blank, even for a moment. Gold marks the one key number, red marks a loss, green marks a gain.

**B-roll.** Match the exact words, not the topic. Preview every candidate as a frame grid before using it. Cut on the word. Prefer 1080p clips, and say honestly which are only 720p.

**Soundtrack.** Pick one music cue per story section with `search_audio_sounds`, following the story's mood: tension, then warmth, explanation, caution, the hard part, hope, the build and the resolution. Duck it 14–20 dB under the voice. Add small sound effects only on card entrances, money reveals and stamps. Measure the levels rather than guessing.

**Presenter look.** Always look4 (locked DNA). Check stills first (`python3 build/look4.py front work/l4 --stills 60,200`, raw vs new), then `nohup bash build/look_run.sh &`. Skin smooth but real (pores stay), natural brown tone, room colours like True wisdom: warm wood, cream lamps, soft daylight in the blinds.

## QA before every delivery
Follow the QA pass in `references/editing_rules.md`. **Owner's standing order: inspect every second of the finished file (1 frame/s with the spoken words, `build/qa_sheets.py`) for word-for-word sync, b-roll matching the story at that moment, and any visual bug, and fix everything before sending.** Also:
- Contact sheets of every VO shot at three points, with the spoken words printed under each, checked frame by frame.
- Presenter spot checks.
- Source screens at full size.
- Measured audio levels.

Fix what you find, then re-check the fixed frames in the final file.

## Delivering
- Send `out/<Stem>_1080p_upload.mp4` (under 400 MiB) with SendUserFile, plus the sized 4K copy if asked. Give the master paths and sizes when they're too big to send.
- Commit scripts and small assets on the session branch, then push. Never commit renders, clips, `out/` or `work/`.
- End with a short, honest summary:
  - what the video contains (soundtrack, look, sources);
  - what was fixed;
  - what is still not perfect and why (720p stock, loose b-roll matches);
  - the one thing that would improve it, such as a Pexels key for 1080p/4K stock.

## When something is different
- **New avatar, outfit or room:** `tw_look.json` (colour fit) and the Suit texture targets no longer apply. Re-fit with `build/tw_fit.py` / `tw_fit_side.py` against an owner reference clip (ask for one), keep the look4 method, and show stills before the full run.
- **Curse word in the script (and only then):** set `SPANS` in `build/censor.py` from `build/words.json`, run it, star the word on any card.
- **Short video or a single stage:** run only the stages needed. The same rules apply.
- **No HeyGen access in the session:** stop at the shot list and voice script. Say what's needed: the HeyGen connector and credits.

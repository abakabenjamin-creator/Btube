# Editing rules (learned the hard way)

These come from the owner's corrections across Five Rules, River, Simon & Solomon, Rich vs Freedom, Get Ahead, Suit, Car and The First $100,000 (the locked reference). Each rule says why, so you can judge cases it doesn't name. The style source of truth is `monk1/MAIN_MONK_DNA.md`; if it and this file ever disagree, follow the DNA file and update this one. When the owner picks Monk 2 or Merge Monk, their pacing, chapter, text and music rules (`monk2/MONK2_DNA.md` §5, `mergemonk/MERGE_MONK_DNA.md`) apply on top of these.

## Contents
- Words and timing
- Graphics cards
- B-roll
- Source screens
- Presenter
- Sound
- QA pass (do this every time)

## Words and timing
- **Every graphic lands on the word it shows.** Anchor elements with `wt(shot, 'word')`, not fixed offsets. A number that appears a second early or late reads as a mistake. Counters should finish on the spoken number (start the count ~0.3 s into the shot, end on the word).
- **The screen is never empty.** A card must show something from its first frame: a title, the first data point, the empty boxes that will fill. The car value curve opened on 0.3 s of black before the line started; that is a bug.
- **Show what is said, in the order it is said.** If the line names gas, tires, repairs and "what the car loses", the icons light up in that order, on those words, and all four exist.
- **Numbers match the script and the source.** "Almost thirteen thousand" stays $12,863 on the receipt; the card can round only the way the voice rounds it.

## Graphics cards
- Colours: red #D3161C (loss, cost, warning, the loser), gold #FFD21F (the one key number or word per card, black text on it, never white on gold), green #0B7A3B (money growing, the winner), on black #0A0A0A. Poppins Bold for titles and numbers, Inter for the rest.
- Monk 1 objects the owner asked for explicitly: bubble-map spheres around a centre idea, a clipboard checklist (items appear as said, the active one in red), glass prompt bars, soft-3D round icons, a hand holding an icon, PAID OFF stamp, value curves, bars, counters, calculator, phone app screen.
- Hard cuts in and out of cards; the contents animate (zoom, slide, rise, flip, wipe, cycling).
- Avatar-scene words (side view "thoughts"): Inter ExtraBold 86 px, each word rises 0.6 em into place over 0.45 s. Keep them to the last ~9 words, max width 640 px, on a left dark gradient, so they never cover his body.
- Text must fit: check labels at the frame edge (−$22,000, $280,000 were clipped once), and give stamps and sums room so they don't overlap.

## B-roll
- **Stock must show the exact words spoken.** Not the general topic: "the big screen" needs a car touchscreen, not rpm gauges; "it's clean, it runs" needs a clean used car, not a car being washed; "sitting in the kitchen" needs a kitchen table, not a bedroom; "he" needs a man. "The years go by" means visible time passing (calendar pages), not fog.
- Change clips on the word: use cut words in `broll.py` so each clip arrives with the thing it shows. Monk 1 b-roll clips average ~1.9 s; split VO lines longer than ~4 s into 2–4 clips.
- No slivers: drop a clip that would run under ~0.8 s.
- Look at every clip before using it (a frame grid): titles lie ("pressure washer" was tire cleaning), some clips are vertical, some have watermarks or text.
- Prefer 1080p; Mixkit gives only 720p for many clips (1080 returns 403). Say so in the delivery note rather than hiding it.
- Real people named in the script get their real photo full screen while the name is said (whole photo at full height over a blurred copy, slow push-in, name pill bottom-left); AI-upscale low-res photos.

## Source screens
- Real, current sources only (the owner's figures are 2026 data). Credit line at the bottom: "Publisher · date · the figure".
- Remove ads, video players, cookie bars, sticky headers and pop-ups; a late-loading floating player needs a second clean-up pass right before the screenshot.
- Crop to the article so the highlighted sentence fills the frame; highlight only the sentence with the number.

## Presenter
- **Locked look (look4) on both cameras before any graphics:** Main Monk skin smoothness (band by band, pores kept) on the True wisdom room colour and skin tone. The owner compared three versions of The First $100,000 (Main Monk look2, True wisdom look3, this hybrid) and picked the hybrid as "the best one". look2 alone was too orange with an over-sharpened room; look3 alone had less smooth skin. No sharpening, no grain. Glasses, eyes, brows, lips, beard never touched.
- He must read as a real person, not artwork: pores and texture stay, nothing plastic or painted.
- Side view starts already framed (no zoom after the cut); front push-ins are slow and eased.
- Presenter audio is never the render's own track (it sounds hollow); the voice track is the clean HeyGen voice.

- Subscribe + bell prompt once, ~2 min in, on a front shot; disclaimer bar on the first front shot (bottom-left, never over the ABAKA SIKA wordmark). Both are required in every video.

## Sound
- Voice: `VOICE_DEFAULTS.md` (Real Acent#1, 0.5, speed 1.0, no tags, HeyGen-guideline pauses, clean-up). Never speed up or stretch the voice in the edit.
- Music follows the story, one cue per section with 1.5 s crossfades: tension under the hook, warm and curious for the story setup, steady minimal for explanations, cautionary for losses, somber for the hard part, hopeful for "what to do", building for the reveal, resolved for the close.
- Music sits 14–20 dB under the voice (sidechain duck) and can rise a little at the close. Measure it with `work/bed.wav`; don't guess (the first car mix was 25 dB down and inaudible).
- Beep only videos whose script has curse words; no curse words = no beep at all. Those words get the TV censor beep (Mixkit #1083, steady middle of the tone, a hair longer than the word), never cartoon sounds: the owner rejected coo, beep, cuckoo, hoot, quack and "kuu". Star the word on screen (`b****`).
- SFX are small: a soft whoosh on card entrances, a cash chime on the big money reveals, a stamp hit on PAID OFF. Nothing on every word.
- Deliver at -16 LUFS for the 1080p mix as built, -14 LUFS for the 4K master (YouTube level).

## QA pass (do this every time, before delivery)
Owner's standing order: after the video is built, inspect the WHOLE finished file, every second of it, and fix every bug left
before sending. Nothing goes to the owner with a known glitch.
0. Full-timeline inspection of the final file: one frame per second, start to end card (`build/qa_sheets.py`), every
   frame labelled with its time and the words being spoken at that moment. Check each frame for:
   - word-for-word sync: each number, word and item appears on (not before, not long after) the word that says it, and is
     finished typing/counting before the shot cuts away; no card sits empty or title-only while the narration has moved on;
   - b-roll matches the story he is telling at that exact moment (who, what, where), not just the topic;
   - nothing clipped, overlapping, cut off at a card edge, misspelt, or showing a wrong number;
   - presenter shots: face uncovered, no frozen or glitched frames, both cameras matching, no black or flash frames at cuts.
   Then fix, re-composite, and re-run this inspection on the fixed parts of the final file.
1. Contact sheets of every VO shot at 20 %, 55 % and 90 % with the spoken text printed under each row. Read every frame against its words.
2. Spot sheets of the presenter (front, close-up, side) from `work/base.mp4`: same skin and room on both cameras, his face not covered.
3. Check source screens and the clipboard/list cards at full size.
4. Listen-check by numbers: voice-to-music gap per section, final integrated loudness.
5. Fix what you find, re-render only what changed when possible, then re-check the fixed frames in the final file.
6. Report honestly: what was fixed, what still isn't perfect (720p clips, loose matches) and why.

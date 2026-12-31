# MERGE MONK: Main Monk + Monk 2 in one rulebook

**What this is.** This is the third of the channel's three editing DNAs (owner, 2026-12-31):
1. **Main Monk**: `monk1/MAIN_MONK_DNA.md`. The default when no DNA is named.
2. **Monk 2**: `monk2/MONK2_DNA.md`. The Monk 2 production style on its own.
3. **Merge Monk**: this file. It combines the two into one rulebook.

**What Merge Monk takes from each:**
- **From Main Monk:**
  - the colours and their jobs;
  - the look4 presenter look;
  - the measured Monk 1 edit scale (FRONT / SIDE / VO shares, angle changes per sentence);
  - the graphics kit (chapter map, framework, list, icon, principle, quiz, data callout, calculator, source scroll);
  - the Monk 1 b-roll and data style.
- **From Monk 2:**
  - the story structure and script formula;
  - the chapter cards and chapter badge;
  - delivery by angle (setup questions on SIDE);
  - the fast/slow pacing contrast, with long held takes for heavy stories and the close;
  - the quiet text styles (quote cards, statement cards, word-by-word terms);
  - illustrated and archival b-roll;
  - music that swells into the paragraph breaks and drops before the key line.
- **Where the two disagree,** §9 records which rule this file uses.

**Merge Monk files:** this DNA, `prompts/SCRIPT_PROMPT_MERGE_MONK.md` (script prompt). Voice delivery: the owner's old delivery on every DNA, `VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md` (normal speed, no slow-down; `monk2/MONK2_DELIVERY.md` is reference only).

Details and measurements live in the two source files. This file is the combined law when Merge Monk is chosen. If something isn't covered here, follow Main Monk first, then Monk 2.

---

## 1. Always the same (all three DNAs)

**Colours: brand colours only.**

| Colour | Code | Text on it | Job |
|---|---|---|---|
| Red | `#D3161C` | white | losses, warnings, danger keyword, Subscribe pill, end card |
| Gold | `#FFD21F` | **black only** | the **one** key word or number per card or caption |
| Green | `#0B7A3B` | white | gains, the right move, the winner |
| Light green | `#19A55A` | (text colour) | big green numbers on black |
| Black | `#0A0A0A` | white | all card and graphic backgrounds |
| White | `#FFFFFF` | — | all ordinary text; titles dimmed to 55–62 % |

- One gold item per card or caption, never two.
- Red and green only when the line is about loss or gain.
- No other palette, ever: no lilac, blue, mint, teal or aurora. Monk 2's purple and aurora fields become black with a soft deep-red or deep-green glow.

**Fonts:**
- Poppins Bold or ExtraBold for titles, numbers and framework cards.
- Inter for everything else (Google Sans is acceptable where the engine already uses it).

**Channel items** (locked First $100,000 DNA):
- **look4 presenter:** Main Monk skin smoothness plus True wisdom room and skin colour. No sharpening, no grain.
- **Subscribe pill:** the small red pill top-right, all the time, unchanged.
- **Subscribe + bell prompt:** once, on a FRONT shot about 2:00.
- **Disclaimer:** the frosted bar bottom-left for about 7 s on the first FRONT shot.
- **End card:** after the last line, 8 s of "Subscribe or Follow / @Abakasika".
- **Beep:** the TV censor beep only when the script has curse words.

**Production rules:**
- Voice per `VOICE_DEFAULTS.md`.
- Per-angle renders: front lines only on look 76, side lines only on look 77, VO never rendered.
- The same script never gets new renders.
- Frame-by-frame QA (`build/qa_sheets.py`) before sending.

---

## 2. Story structure and script (Monk 2 formula)

**Hook (35–45 s): Arc → Promise → Benefits → Map.**
1. **Arc:** "I went from [low point] to [high point]."
2. **Promise:** "[N] [truths / rules] that [outcome]."
3. **Benefits:** 3–4 visual benefits.
4. **Map:** "Here are the [N]… Let's dive in."
- No greeting and no channel name.
- The cold-open visuals follow Main Monk: the dream number on a counter, one cinematic metaphor shot, N markers for the N chapters.

**Each chapter / lesson:**
1. **Bridge:** a relatable question or joke.
2. **Title:** "Number [n]: [2–4 word title]."
3. **Proof:** a personal failure story, a named study or a parable.
4. **Name it:** a term, framework or rule.
5. **Land it:** one quotable line, then a paragraph break.

**Order of chapters:** practical → personal → heavy (warn first: "the next one is a bit heavy") → meaning. Put the most personal story at about 60–75 % of runtime.

**Script rhythm:**
- About 8-word phrases; mix 3–5 word punches with 12–18 word explanations.
- The key word goes last in the sentence.
- A question before each reveal.
- One number and one physical metaphor per idea.
- Parallel pairs ("get me / make me").
- Credentials once, in the hook; self-deprecation after it.
- Cite real sources by name.

**Close:**
1. A personal answer.
2. A universal line.
3. An imperative.
4. "Thank you."
- Then the end card.

---

## 3. Delivery by angle (Main Monk scale + Monk 2 roles)

| Line | Angle | Notes |
|---|---|---|
| Hook credentials and benefits | mostly VOICEOVER, quick FRONT / SIDE between | about 2 s per shot, all three angles in the first 15 s |
| Bridge question / joke | FRONT, held 8–15 s | punchline on his face |
| **Setup question** ("Why do so many…?") | **SIDE** | floating question beside the head |
| Answer, "you" line | FRONT | cut to FRONT on the first answer word |
| Transition ("Now…", "Number 4…") | SIDE or the chapter card | FRONT is saved for content |
| New point / framework name | VOICEOVER card names it, then FRONT explains | |
| Number | VOICEOVER graphic (counter, bar, curve, calculator) | source scroll if quoted |
| List | VOICEOVER, one visual per item, 1–1.5 s | |
| Personal story | switch FRONT / SIDE / VO every phrase | story b-roll shot like a short film |
| Honest admission / takeaway | FRONT **close-up** punch-in, held | then the principle card |
| Heavy, vulnerable passage | FRONT wide ↔ medium ↔ close, **no graphics for up to 60 s** | the one place long holds are allowed mid-video |
| Quote / principle | VOICEOVER quote or statement card | word by word |
| Ending | FRONT, one long take, close-up on the last line | |

- **Runtime shares (Main Monk):** FRONT 40–50 %, SIDE 12–20 %, VOICEOVER 35–45 %. SIDE shots 1.5–4 s, never more than 7 s.
- **Voice delivery:** the owner's **old voice delivery** (`VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md`): Real Acent#1, expressiveness 0.5, speed 1.0, no tags, no slow-down, about 155 wpm, comma 0.25 s / sentence 0.5 s / paragraph 1.0 s, one pointer word per key line, no extra beats.

---

## 4. Pacing

- **Content sections run at the Main Monk pace:**
  - 3–4 s per shot on average;
  - 10–15 angle changes per minute;
  - cut mid-sentence at phrase breaks ("and / so / but / because");
  - after b-roll, come back on FRONT.
- **Monk 2 contrast on top of that:**
  - lists and montages at 0.8–1.5 s per shot;
  - one long held take (15 s or more) is allowed only in the bridge joke, the heavy story and the close;
  - a 1.0 s paragraph break after each chapter's last line.
- **Pace through the video:**
  - the hook is fastest;
  - the middle stays steady, with no slow middle;
  - the heavy chapter is slow;
  - the final montage is fast;
  - the close is one long take.

---

## 5. Graphics and text kit (all in brand colours)

**From Main Monk (unchanged):**
- **Framework card:** "N / x", with a gold mark.
- **List card:** builds item by item; the current item gold, earlier items white at 50 %.
- **Icon carousel / trio:** red circles, the active label gold.
- **Principle card:** black, white text, one gold word.
- **Quiz / clipboard:** answers in green or red.
- **Data callout:** beside the presenter, never on the face.
- **Full-screen counter, bar, curve.**
- **Phone calculator:** result in gold.
- **Real source scroll:** gold highlight at 35 %.
- **Real person:** full-screen photo with a name pill.
- **Monk 1 soft-3D objects:** on black with a dark red glow.

**From Monk 2 (recoloured):**
- **Chapter card** (replaces the chapter map at chapter starts):
  - a white card on a collage of the chapter's props;
  - number tile cycling gold (black text) → green → red;
  - title strips in black / white / gold pills, built word by word as the title is spoken;
  - paper-tear wipe in and out, with a whoosh.
- **Chapter badge:** a small number tile top-**left** for the whole chapter. The Subscribe pill stays top-right.
- **Hook kinetic caps:** big white caps beside the head, keyword gold.
- **Floating question (SIDE):** white text beside the head; keyword box red (danger) or green (gain).
- **Word-by-word term:** small white text bottom centre, fading from grey to white as spoken.
- **Quote card on b-roll:** centred, 2 lines max, word-by-word fade, one gold word, over darkened footage.
- **Statement card:** black with a soft deep-red or deep-green glow; the sentence builds word by word; keyword in a gold box with black text.
- **Framework object:** glass tiers or a wireframe on black, filled one label per word; the active tier gold; it returns between presenter cuts.
- **Receipt / document prop:** beside the presenter, with a gold marker highlight on each word as spoken.
- **8-tile map in the hook:** the list card or icon overview builds tile by tile, and the tiles flip to chapter thumbnails.
- **Small reference poster** (a film or book): a framed card top-left that slides in on the title word.

**Text rules (both DNAs):**
- Every element is word-synced (`W()` anchors).
- A card is never blank.
- One text style per beat.
- Text stays off the face.
- Card text appears with the card. Kinetic words rise in, Monk 1 style.

---

## 6. B-roll

- **Literal match to the exact words,** about 2 s per clip (Main Monk). Lists 0.8–1.5 s per item, with a small label when the item is a word (white text in a dark rounded box).
- **Stories shot like a short film:** establishing shot → hands, feet and objects → extreme close-up for the climax. Night and rain for tension; golden → blue hour for passing time. Never show a stand-in's face for "me" or "a person": backs, hands, silhouettes.
- **Real places and real people** for biography and names (the real-person photo rule from Main Monk).
- **Trauma, abuse or death:** stylised cream-on-black illustration or silhouette, never literal stock.
- **Studies of "people's lives":** archival or home-movie footage with film borders, plus young/old pairs on the same set.
- **Luxury footage** where the line is about wealth (Main Monk).
- **Grading:** b-roll graded to the presenter look. Archival keeps its faded film colour.

---

## 7. Transitions, camera moves, grade

- **Transitions:**
  - hard cuts by default;
  - full-screen cards cut in and out (their contents animate);
  - the paper-tear wipe only into and out of chapter cards;
  - a dip to white or a light leak at most 3 times per video, at time jumps.
- **Camera moves:**
  - punch-ins on admissions and takeaways (1–2 lines per chapter);
  - slow 3–5 % push-ins on documents, photos, objects and the final line;
  - eased moves only, no shakes or whips.
- **Grade:**
  - look4 (locked);
  - targets: lifted blacks (2nd percentile ≈ 0.05), soft highlights (98th percentile ≈ 0.72), warm skin against a cool background, saturation ≈ 0.3.

---

## 8. Music, SFX, mix

**Music:**
- One cue per chapter, following the mood:
  - suspense in the cold open;
  - soft piano or pads for practical lessons;
  - a tension pulse for stories;
  - felt piano for the heavy chapter;
  - warm strings building through the final montage, thinning out for the close.
- **Levels:** 18–22 dB under the voice, swelling 6–10 dB into paragraph breaks and statement cards, ducking on the next word.
- **Silence:** drop the music completely for 1–2 s before the key line of the video and about 1 s before a peak reveal.

**SFX:**
- Paper whoosh on chapter wipes.
- Soft pop on tiles, icons and tags.
- A subtle hit on the principle card.
- Tick on counters.
- Projector hum on archival footage (−30 dB).
- The bell / click / card whoosh from the locked DNA.
- No impacts on emotional lines.

**Mix:**
- Voice dry and close, the same chain on every line.
- Delivered at −16 to −17 LUFS, −1 dBTP.

---

## 9. Conflicts settled in Merge Monk

| Topic | Main Monk | Monk 2 | **Merge Monk uses** |
|---|---|---|---|
| Colours | brand red / gold / green | multi-colour tiles, aurora | **brand colours only** |
| Chapter starts | chapter-map bubbles | chapter card + badge | **chapter card + badge**; the chapter map only for a mid-video recap |
| SIDE angle | short breaks, transitions | setup questions | **both**: setup questions and transitions |
| Long takes | only the close | jokes, heavy story, close | **bridge joke, heavy story, close only** |
| B-roll pace | about 2 s | about 1 s in lists | **2 s normally, 0.8–1.5 s for lists** |
| Words over footage | hook and quotes, one gold word | quote cards everywhere for metaphors | **quote cards for metaphors and principles, one gold word** |
| Hook | fast b-roll + counter | arc / promise / benefits / map | **Monk 2 formula with Main Monk cold-open visuals** |
| Music in hook | suspense bed | almost none | **low suspense bed (about −28 dB under the voice)** |
| Ending | one long FRONT take, comment bubble | thank-you, no end card | **long FRONT take → thank-you → 8 s end card** |
| Grain | (overridden by look4) | film-like | **look4: no grain** |

---

## 10. Workflow

Use the 13 stages in `monk2/MONK2_DNA.md` §6, run through the btube-video skill. Stage 5 (shot split) uses §3 of this file, and stage 8 (editing) uses §§4–7.

---

## 11. Master prompt (paste-ready)

```
Make a Btube long-form video in the MERGE MONK DNA (Main Monk + Monk 2).
COLOURS: brand only: red #D3161C (white text), gold #FFD21F (black text, one per card), green #0B7A3B (white text), black #0A0A0A backgrounds, white text. No other palette.
SCRIPT: hook = Arc ("I went from <low> to <high>") → Promise → 3–4 visual Benefits → Map ("Let's dive in"). <N> chapters, each: Bridge → "Number n: <title>" → Proof (story, study or parable) → Named principle → quotable line + paragraph break. Order practical → personal → heavy (warned) → meaning. About 8-word phrases, a question before each reveal. Close: personal answer → universal line → imperative → "Thank you".
VOICE: old delivery (VOICE_DEFAULTS + monk1/MONK1_DELIVERY.md): Real Acent#1, expressiveness 0.5, speed 1.0, no tags, no slow-down, about 155 wpm.
ANGLES (per-angle renders): FRONT 40–50 % (answers, "you" lines, jokes; close-up for admissions and takeaways), SIDE 12–20 % (setup questions, transitions; 1.5–4 s), VO 35–45 % (new-point cards, numbers, lists, stories, quotes).
PACE: content 3–4 s per shot, 10–15 angle changes a minute, cut mid-sentence on "and / so / but / because"; lists and montages 0.8–1.5 s; long held takes only for the bridge joke, the heavy story (no graphics, up to 60 s) and the close; a 1.0 s paragraph break after each chapter's last line.
GRAPHICS: chapter card (prop collage, number tile gold → green → red, title built word by word, paper-tear wipe) + chapter badge top-left; framework, list, icon, principle, quiz, data callout, calculator, source scroll, real-person photo, soft-3D objects on black with a red glow; floating questions on SIDE; quote cards on darkened b-roll; statement cards on black with a gold keyword box; receipts with a gold marker. Everything word-synced, never blank, off the face.
B-ROLL: exact-word match, about 2 s; stories shot like a short film with no stand-in faces; real places and people; illustration for trauma; archival montage for life studies.
LOOK: look4, punch-ins on admissions, slow 3–5 % push-ins, hard cuts, at most 3 light leaks.
SOUND: one cue per chapter, bed 18–22 dB under the voice, swelling into paragraph breaks, a full drop before the key line; whoosh on chapter wipes, pops on tiles, hit on principle cards; −16 to −17 LUFS, −1 dBTP.
CHANNEL ITEMS: small red Subscribe pill top-right always; subscribe + bell about 2:00 on FRONT; early disclaimer; beep only for curse words; 8 s "Subscribe or Follow / @Abakasika" end card.
EXPORT: 1920×1080, H.264 CRF 21, yuv420p, AAC 48 kHz, +faststart; 4K on request.
QC: 1 fps sheets with words; fix every sync, b-roll and visual issue; re-check, then send.
```

---

## 12. Final check

1. Only brand colours, black text on gold, one gold item per card?
2. Hook follows Arc → Promise → Benefits → Map, with all three angles in the first 15 s?
3. Every chapter has a chapter card read aloud and a badge top-left for the whole chapter?
4. Setup questions on SIDE, answers on FRONT, admissions in close-up?
5. FRONT / SIDE / VO shares inside the bands; long takes only where §4 allows?
6. Every card element and list visual within ±0.15 s of its word, never blank, off the face?
7. B-roll matches the story being told at that moment; no stand-in faces?
8. Music swells into the paragraph breaks and drops before the key line; no impacts on emotional lines?
9. Subscribe pill, bell prompt, disclaimer and end card all present; beep only if the script curses?
10. Loudness −16 to −17 LUFS; frame-by-frame QA done and the fixes re-checked?

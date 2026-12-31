# MONK 2: production DNA (story-driven lesson video)

**What this is.** The owner asked (2026-12-31) for the video "Monk 2" in Google Drive to be the main reference for a world-class production style. I studied all of it at 1 frame per second with the spoken words, measured the cuts, pacing, audio and colour, and wrote down every creative and technical decision. This file turns that study into rules that every future Btube video can follow.

**One of three DNAs** (owner, 2026-12-31). The channel has three editing DNAs, and the owner picks one per video:
1. **Main Monk**: `monk1/MAIN_MONK_DNA.md` (the default when no DNA is named);
2. **Monk 2**: this file, the Monk 2 production style on its own;
3. **Merge Monk**: `mergemonk/MERGE_MONK_DNA.md`, Main Monk and Monk 2 combined into one rulebook.

**Always the same in all three (owner's rules):**
- **Brand colours only:** red `#D3161C`, gold `#FFD21F`, green `#0B7A3B` on black `#0A0A0A` with white text (`monk1/MAIN_MONK_DNA.md` §1). Every Monk 2 element below is recoloured into them (§5.5); Monk 2's own palette is never used.
- **Channel items:** the look4 presenter, the small red Subscribe pill top-right, the subscribe + bell prompt about 2 min in, the early disclaimer, the 8 s "Subscribe or Follow / @Abakasika" end card, the beep only for curse words.
- **Production rules:** per-angle renders, never re-rendering the same script, `VOICE_DEFAULTS.md`, and the frame-by-frame QA before sending.

**Monk 2 files:** this DNA (editing and production), `prompts/SCRIPT_PROMPT_MONK2.md` (paste-ready script prompt). **Voice delivery (owner, 2026-12-31): the old delivery stays on every DNA**: `VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md`, normal speed, no slow-down. `monk2/MONK2_DELIVERY.md` is a measured reference only and is not applied to the voice.

**What Monk 2 decides when it is chosen:** the story structure, script formula, chapter system, delivery by angle, fast/slow pacing contrast, the quiet text styles (quote cards, word-by-word captions, statement cards), illustrated and archival b-roll, and music and silence. §8 lists how it differs from the source video.

**About the source (observable)**
- The Drive file "Monk 2.mp4" (created 2026-12-31) is a **screen recording of another creator's YouTube video**, a list video of 8 life lessons. It is 21:20 long; the creator's own video is about 19:04 long, going by the player bar.
- The YouTube player UI and **YouTube ads** were recorded with it: about 5:17–7:00, 11:09–11:18, 15:36–15:42 and 21:08 to the end. All of them are excluded from every number below.
- We copy the **craft**, never the creator's words, stories, likeness, footage or graphics. The creator is not named in our docs.
- Specs of the recording: 2406×1080, variable frame rate averaging 26.2 fps, AAC mono 44.1 kHz at 128 kbps, −19.7 LUFS integrated, LRA 6.9 LU. These describe the **recording**, not the original master. Original specs are estimated where useful and marked *(estimate)*.

**Tools used:** ffmpeg scene detection (threshold 0.25; it can miss punch-ins on the same angle), faster-whisper word timing, librosa audio analysis, 1 fps contact sheets with the spoken words. The scripts are in `monk2/build/`.

---

## 1. Complete analysis

### 1.1 Opening and first frame
- **Observed:** frame 1 is the presenter, already mid-sentence, in a wide shot of a warm living room. There is no logo, no title card and no music intro.
- The first 4 words land as **big kinetic captions** left and right of his head: white caps, with the key nouns turning **gold**. The first line is a full rags-to-riches arc in one breath: humble low point → elite education → CEO → boardrooms.
- **Why it works:** a contrast promise (lowest point → highest point) gives instant authority and curiosity, with no "hi guys".

### 1.2 Hook and retention (0:00–0:39)
The hook runs in four beats:
1. **Credibility arc** (0:00–0:10). One b-roll shot per achievement, about 1 s each: chalkboard → campus aerial → walking legs in suit trousers → elevator "up" button → low-angle towers. One caption word per beat, with the keyword in gold.
2. **Promise** (0:11–0:15): "cheat codes for life", big two-line caption over the presenter.
3. **Benefit stack** (0:16–0:26): 4 benefits, each with its own b-roll and caption (learn faster / move up / most influential person in the room / build wealth that lasts).
4. **Map** (0:27–0:39). An 8-tile numbered grid builds on a collage of every chapter's props. A headline frames it as an "unfair advantage in 2027". The tiles **flip into thumbnails of each chapter**, then back, on "Let's dive in".

Retention devices used across the whole video:
- **Numbered list with a visible map.** The viewer always knows where they are: a chapter badge sits top-left all through each chapter.
- **Open loops:** "the next one is a bit heavy", "a question I wish I'd asked much earlier".
- **Pattern breaks** about every 20–40 s: chapter card, illustration, gradient card, PIP window, old-clip outfit change.
- **Pace contrast.** Fast b-roll lists (about 1 s per shot) alternate with long intimate takes (15–63 s).
- **Emotional escalation:** the lessons go from practical (money, learning, communication) to personal (contentment, skills) to heavy (abuse, forgiveness, father) to transcendent (identity, love, mortality).
- **Callbacks:** the sheet-music metaphor opens and closes lesson 2; the clock motif appears in the child animation and again on the "bag of bricks"; research documents are reused.

### 1.3 Story structure
| Part | Time | Job |
|---|---|---|
| Hook | 0:00–0:39 | credibility arc, promise, benefits, map |
| 1 Two scoreboards | 0:40–2:15 | money: visible vs invisible success (lottery-neighbour study) |
| 2 The fluency illusion | 2:15–5:17 | learning: personal failure story → science → framework (T.R.A.P.) |
| 3 Make the call | 7:00–9:12 | communication: boardroom contrast → framework (3A pyramid) |
| 4 Enough | 9:13–10:31 | contentment: classic parable (book quote) told as a short film |
| 5 One skill that pays forever | 10:33–13:18 | career: his own path → principle on a "receipt" → list |
| 6 Forgiveness | 13:18–16:10 | heavy personal story, illustrated → reconciliation → quote |
| 7 The decisions that make you | 16:11–18:22 | identity: two questions → mentor story → passing the wish on |
| 8 While we're here | 18:23–21:02 | relationships: parable → 80-year study → life montage → film reference → "Thank you, and I love you" |

**Each lesson follows the same five-step loop:**
1. **Bridge** in the current outfit: a relatable question or joke.
2. **Chapter card:** number plus title, read aloud.
3. **Story or evidence** (personal story, study or parable), with b-roll.
4. **Named principle** (framework, quote card or receipt).
5. **Takeaway line**, then a paragraph break (1.0 s).

### 1.4 Script style (observed from the transcript)
- **Pace:** 2,670 words in 1,165 s of the creator's content = **138 words per minute** overall. Median phrase length is 8 words.
- **Pauses:** 176 pauses over 0.5 s, 35 over 1 s and 6 over 2 s (the longest are in the father story).
- **Sentences:** short and spoken. Many lines are 3–6 words ("That's all he needed." / "Go find it." / "Neither.").
- **Second person, often:** "you'll need that", "Your identity is the only continuity".
- **A question before every key idea:** "Why do so many smart people stay broke?" / "What will this decision get me?" → "What will this decision make me?" (a two-question parallel).
- **Concrete specifics:** a named study, a year, a city, a dollar figure, an exact time ("it would be 8 p.m.").
- **Self-deprecation** builds warmth before authority: haircut joke, "I wasn't some insanely brilliant guy", "complete idiot".
- **Metaphors made physical:** notes vs music, a bag of bricks, a receipt that pays you, seeing around the corner.
- **Every chapter ends on a quotable line**, which is then shown as a quote card.

### 1.5 Presenter personality and delivery
- **Persona:** calm elder-mentor. Warm, humble, gently funny, then deeply sincere. Never hypes, never shouts.
- **Posture:** sitting cross-legged on a sofa, relaxed. The body stays square to the camera on the front angle, at about 30–40° on the side angle.
- **Hands:**
  - open palms up for questions and offers;
  - steepled fingers for "here's the principle";
  - palms down and forward for "stop / let silence work";
  - hands to chest for vulnerable lines;
  - hand on chin for "I heard a quip";
  - miming objects (kissing a hand, carrying, shapes).
  - Gestures sit low, in the lap zone, and rise only on emotional peaks.
- **Face:** frequent small smiles and laughs in the light chapters; eyes down and a slower blink before the heavy story; a soft smile on "Thank you, and I love you".
- **Eye contact:** the front angle looks straight into the lens. The side angle looks just off-camera, like an interview. The side angle is used for **setups and questions**, the front angle for **answers and direct address to "you"**.
- **Speed:** brisk (about 150 wpm) in the jokes and lists; slow (about 110 wpm, with long gaps) in the father story; slowest on the closing lines.

### 1.6 Camera
*(Observed framing; the gear is an estimate.)*
- **Two cameras:**
  - **front wide**: full body cross-legged, sofa and wall art in frame, centred;
  - **side 3/4 medium**: from camera left, a darker background with shelves, vases and a purple or blue rim.
- **Punch-ins:** a front **medium** (chest up) and a **close-up** (face fills the frame) for honesty and emotion: "I don't have a lot of experience", "vulnerable human being", "quality of our relationships", the last line. These are digital crops or a second focal length.
- **Movement:** locked off. There is no handheld on the presenter. There are slow digital push-ins on the PIP windows and the last line.
- **Estimate:** 4K or 6K cinema camera, roughly 35–50 mm on the wide and 85 mm on the side, shallow depth of field (f/2–2.8, background soft but readable). Original frame rate 23.976 or 24 fps *(estimate)*.
- **Old clips:** several lessons reuse segments from the creator's earlier videos (different outfits: brown hoodie, gingham shirt, zip jacket, grey quarter-zip, navy sweater). The **same room and framing** keeps them coherent.

### 1.7 Lighting and background
- **Lighting:** a warm practical lamp at frame left, soft key from front-left, cool **teal/blue** wall wash at right (purple in older clips), and a cream sofa with mustard cushions. A painting above and plants on both sides give depth.
- **Measured** (232 frames sampled at 1 per 5 s, ads excluded):
  - mean luma 0.34 (low-key);
  - mean saturation 0.32;
  - blacks at the 2nd percentile 0.05 (lifted, never crushed);
  - highlights at the 98th percentile 0.72 (no clipping);
  - slight overall warmth (R−B +0.027).
- **The look:** warm skin and practicals against a cool background, low contrast, a film-like soft roll-off.

### 1.8 B-roll
1. **Literal, word-level match.** One clause = one shot, about 1 s per list item. Examples: "walking" → legs walking; "elevator" → up button; "hung up" → thumb on the red end-call button.
2. **Story b-roll shot like a short film:** rainy NYC night, yellow cabs, feet on wet asphalt, a hand in a pocket, phone at the ear. Shallow depth of field, cinematic grade, the subject never shows a face.
3. **Real places for his biography:** campus aerial, Wall St sign, Manhattan skyline, ashram aerial.
4. **Anonymous stand-ins for "young me" / "a seeker":** shot from behind or as silhouettes.
5. **Parables told as stylised imagery:** painterly rural fields, a POV run, golden hour → blue hour at the same location (a bookend), dark grass for death.
6. **Archival / home-movie montage** with film borders and sprockets for the "80-year study" and "life".
7. **Illustrated 2D animation** (cream on black, spotlight pool) for trauma. It keeps dignity and distance.
- **Frequency:** b-roll and graphics cover roughly 45–55 % of runtime in the "content" lessons (2, 5, 8) and under 15 % in the intimate passages (6, end) *(estimate from the sheets)*.

### 1.9 Text animation and typography (observed styles)
| Style | Where | Look |
|---|---|---|
| **Hook kinetic caps** | hook | big white bold sans caps, 1–2 words per line beside the head, keyword turns gold |
| **Highlight-box caption** | lessons 1–2 | lower-centre white caps; one keyword on a coloured box (green / orange) |
| **Floating question** | side angle | 1–2 lines of white text beside the head; one keyword on a coloured box |
| **Quiet word-by-word subtitle** | concept terms | small thin white text, bottom centre, words fade from grey to white as spoken |
| **Quote card on b-roll** | metaphors | centred serif or clean sans, 2 lines, word-by-word fade, over shallow-DOF b-roll |
| **Gradient statement card** | lessons 3, 7 | full-screen blue / cyan / magenta aurora gradient; sentence builds word by word; 1 keyword in a white box with purple text |
| **Chapter card** | every lesson | white card on a prop collage; coloured number tile + title strips (pill or ransom-note style), built word by word as spoken |
| **Chapter badge** | whole chapter | small number tile top-left (+ optional sub-label pill) |
| **Framework graphic** | lessons 2, 3 | glass / wireframe 3D object on purple gradient, labels pop one per word, filled tier by tier between presenter cuts |
| **Neon line icons** | lesson 3 | magenta outline icons pop beside the gesturing hands, one per word |
| **Torn-paper quote** | lesson 4 | real book text on a torn paper strip |
| **Receipt / document prop** | lesson 5 | paper prop beside the presenter, keywords highlighted with a yellow marker as spoken |
| **Reference poster** | lesson 8 | small framed film poster top-left, slides in on the title word |

### 1.10 Transitions, cuts, zooms, motion graphics
- **Cuts:** almost all are hard cuts **on the word**.
- **Signature transitions:**
  - paper-tear or collage-shard wipes into and out of chapter cards;
  - a page-turn;
  - a **dip to white or a light-leak flash** (about 3 in the whole video);
  - tiles flipping into thumbnails.
- **Zoom:** slow push-ins (about 3–5 % over the shot) on PIP windows, documents and archival photos. The "camera" dollies across 3D document mockups. There are no whip zooms or shakes.
- **Motion graphics are calm:** ease-in-out, no bouncing. Objects pop with a small overshoot at most.

### 1.11 Music
*(Measured where possible, otherwise estimated.)*
- **Measured level between words:**
  - **−49 dB in the hook** (music essentially off or very low: voice and SFX carry the hook);
  - −36 to −47 dB in lessons 1–4 (a faint bed);
  - **−22 to −27 dB in lessons 6–7** (the bed clearly rises into the pauses during the emotional and gradient-card passages).
  - Speech median is about −20 dB RMS.
  - In other words, the music is about 15–30 dB under the voice and **swells in the silences**.
- **Character** *(estimate)*: soft cinematic / ambient piano and pads, felt-piano for the heavy story, warmer strings for lesson 8. Tempo roughly **90–120 BPM** (librosa on speech-heavy audio gave 96–118 BPM in most sections; treat this as a rough estimate).
- **Arrangement:** a new cue or energy change at each chapter card, and a drop-out before key lines (silence = emphasis).

### 1.12 SFX
*(Observed visually; inferred from the edit.)*
- Whoosh or paper sounds on chapter-card wipes and collage transitions.
- Soft pops on caption keywords, icons and tag pops.
- Film-projector feel on the archival section *(likely)*.
- **No** risers or impacts on the emotional beats: silence is used instead.

### 1.13 Voice processing and mix
*(Estimate from the recording.)*
- A close, dry, warm voice: lav or shotgun close-miked, light compression, no audible reverb, gentle de-ess.
- The recording's integrated loudness is −19.7 LUFS, LRA 6.9 LU. That is a dynamic, natural mix; YouTube's own playback level and the recording chain lower it.
- Speech level is very steady across the old and new clips (median −19 to −23 dB RMS per chapter).

### 1.14 Colour grade
- **Grade:** warm skin and practicals, cool teal or purple background, lifted blacks, soft highlights, moderate saturation (0.32). Skin is natural, not orange.
- **Graphics live in their own colour worlds,** per type:
  - **mint** for documents;
  - **purple-blue gradient** for frameworks;
  - **aurora** for statements;
  - **cream on black** for illustrations;
  - **film-faded** for archival.

### 1.15 Ending and CTA
- **No hard sell and no end card in the source.** It ends on the presenter: a final close-up on the life line → wide → "Thank you, and I love you" → a held beat with hands together.
- YouTube's end-screen elements are laid over the last ~20 s of him talking.
- **The emotional CTA** is the line "build a life that matters to you". It is not "subscribe".

---

## 2. Timestamped breakdown (ads removed; times are the recording's)

| Time | What is said (gist) | On screen | Camera | Editing | Music / SFX | Emotional purpose | Retention purpose |
|---|---|---|---|---|---|---|---|
| 0:00–0:10 | rags-to-riches credentials | kinetic gold/white caps; 1 s b-roll per achievement | front wide → b-roll | cut every ~1 s on each noun | voice-led, pops on words | awe, credibility | instant proof in 10 s |
| 0:11–0:26 | "cheat codes for life" + 4 benefits | big promise caption; b-roll + caption per benefit | front wide / b-roll | caption per benefit | light pulse | desire | value promise |
| 0:27–0:39 | "8 lessons… let's dive in" | 8-tile grid on collage, tiles flip to thumbnails | graphic | build tile by tile | whooshes / flips | anticipation | a map = commitment |
| 0:40–0:51 | relatable salary joke → chapter 1 | chapter card "1 THE TWO SCOREBOARDS" | front wide 8 s | long hold for the joke, card wipe | paper whoosh | warmth, laughter | pattern break |
| 0:52–1:36 | lottery-neighbour study | PIP aside; 3D report on mint; aerial with % tags; two-house photo | PIP / side / front / graphics | props pop per word | soft bed, pops | surprise | data made visual |
| 1:37–2:15 | two scoreboards defined | the house fills with props per word; captions "SCOREBOARD 1 / 2" | front + side (question on side) | cumulative build | bed | clarity | payoff of the setup |
| 2:15–3:25 | his job-interview failure | NYC rain film: phone, feet, end-call thumb | side / front alternating ~2 s | one clause = one shot | tension bed | empathy, suspense | story stakes |
| 3:26–4:18 | notes vs music; fluency illusion | quote card on sheet music; word-by-word terms; left/right contrast | front / side | quiet captions | bed | insight | named concept |
| 4:19–5:16 | the forgetting science → T.R.A.P. | year counter; archival portrait; chart with red arrow; glowing brain framework | graphics / presenter | labels per word | bed, pops | authority | framework = takeaway |
| 7:00–7:25 | joke → chapter 3 | front wide 12 s, side setup, card "3 MAKE THE CALL" | wide → side → card | hold → card wipe | whoosh | humour | reset after ads |
| 7:26–8:33 | CFO explains vs CEO decides | boardroom b-roll; FRAGILE box prop; neon icons by the hands; silhouette quotes #1–#3 | front / side | icons per word, then a quiet contrast | bed | recognition | contrast teaches |
| 8:34–9:12 | 3A pyramid; tweet; "let silence work" | glass pyramid fills tier by tier; aurora statement card; mock tweet | side / front / graphics | graphic returns between cuts | bed drops on "silence" | confidence | framework + example |
| 9:13–10:31 | parable of greed ("Enough") | front wide 16 s; card 4; painterly fields; torn-paper quotes; POV run; sunset → blue hour → dark grass | wide / film b-roll | bookend location, 1.5 s silent beat (source) | rising then falling score | dread → reflection | story pull |
| 10:33–12:52 | his career path (campus → banking → CEO) | long 25 s take; card 5; office, campus, library, Wall St, towers | wide, close-up on the honest line | b-roll per life step | bed | humility | relatability |
| 12:54–13:18 | "Principle #1" receipt; skill list | receipt prop with marker highlight; labelled b-roll per skill; upgrade arrow | front / side | list at ~1.2 s per item | pops | clarity | actionable list |
| 13:19–14:01 | "the next one is a bit heavy" → abuse | card 6; 2D illustration (child, clock, door, scribble, words) | wide → animation | slow, held | felt-piano bed swells | gravity, safety | open loop, emotional peak |
| 14:02–15:47 | monk, then father's visit, "proud of you" | **no graphics for ~1 min**; wide ↔ medium ↔ close | front wide / medium | cut only on emotion | bed under, long pauses | catharsis | trust the performance |
| 15:48–16:10 | bag of bricks → forgive yourself | animation callback; quote word by word; shard transition | animation → wide | callback visual | bed resolves | release | quotable end |
| 16:11–17:20 | two questions: get me vs make me | card 7; 3D app icons; aurora statement cards; floating questions on side; b-roll with quote | side for questions, front for answers | parallel framing | brighter bed | introspection | the pivotal idea on screen |
| 17:21–18:23 | lost youth → old monk's words → "Go find it" | back-of-head stand-ins; monk b-roll + quote; teal caption "you're not lost" | front / side / close | quote repeated as caption | bed swells | hope | passing it on |
| 18:24–19:08 | final lesson; parable; 80-year study | card 8; silhouette parable; home-movie montage, 1 s per word | wide → side close "neither." | montage on the list words | warm strings, projector feel | nostalgia | big-picture proof |
| 19:09–20:07 | relationships predict happiness → invest time | life-stage pairs (same set young/old); tender close-ups; phone-video memories | front / close-up | 1 shot per imperative | bed fuller | love | emotional crescendo |
| 20:08–21:07 | film reference → "our time here is brief" → thanks | small poster top-left; 40 s single take; final close-up; "Thank you, and I love you" | wide → close → wide | no b-roll, no text | bed low, ends | peace | earned ending |

---

## 3. Master scriptwriting system (reusable)

### 3.1 Opening formula: "Arc → Promise → Benefits → Map" (35–45 s)
1. **Arc (1–2 lines):** "I went from [lowest concrete point] to [highest concrete point]." Use real nouns that can each get a 1 s visual.
2. **Promise (1 line):** "[N] [cheat codes / rules / truths] that [big outcome]."
3. **Benefits (3–4 lines),** each one concrete and visual: learn faster, move up, earn more, keep it.
4. **Map (1–2 lines):** "Here are the [N]… and [the last one] is the one that changed everything. Let's dive in." This is the open loop.
- No greeting, no channel name, no "in this video".

### 3.2 Lesson loop (repeat N times)
1. **Bridge** (5–15 s): a relatable question or light joke in "you" language.
2. **Title** (3 s): "Number [n]: [Title]." The title is 2–4 words and concrete ("The Two Scoreboards").
3. **Proof** (40–90 s), one of:
   - a personal story with a moment of failure;
   - a named study (who, when, how many people);
   - a parable or classic text.
4. **Name it** (10–20 s): the principle as a term, a framework (an acronym or 3 tiers) or a one-line rule.
5. **Land it** (5–10 s): one quotable sentence, then silence.

### 3.3 Emotional arc across lessons
Order lessons **practical → personal → heavy → transcendent**. Put the most vulnerable story at about 60–75 % of runtime and the biggest "meaning" lesson last. Warn before the heavy one ("the next one is a bit heavy").

### 3.4 Sentence rhythm
- Average about 8 words per phrase. Mix 3–5 word punches with 12–18 word explanations. Never put two long sentences in a row.
- Put the key word **last** in the sentence ("…that's all he needed").
- Use parallel pairs: "get me / make me", "explain / make the call", "recognising / remembering".
- Repetition for emotion: "congratulations, congratulations, congratulations".

### 3.5 Simplifying complex ideas
**Term → everyday metaphor → number → action.**
- Example: "fluency illusion" → "I learned the notes, not the music" → "70 % forgotten in 24 hours" → "test yourself".
- Always give **one** number per idea, rounded and dramatic.

### 3.6 Analogies
They come from physical life (music, receipts, bricks, corners, scoreboards) and can be **shown**. Write the analogy so its picture is obvious to an editor.

### 3.7 Curiosity
- A question line before every reveal.
- Name the number before the list.
- Tease the heavy story.
- Name the source but hold back its finding for one more sentence ("Harvard researchers started following hundreds of people… One factor stood out again and again").

### 3.8 Emotion
- Specific sensory detail: 8 p.m., the doorbell, "took my hand gently and kissed it".
- Understatement: "And that was the last time I saw him."
- Then a paragraph break (1.0 s, the `VOICE_DEFAULTS.md` maximum; the source holds 1.5–3 s, which needs the owner's OK), then a forward-looking line.

### 3.9 Transitions between ideas
- "Okay, the next one is…", "Our final lesson is a question…", "This leads to the question that splits all performers into two camps."
- The lesson number is always spoken.

### 3.10 Authority without arrogance
- Credentials once, in the hook. After that, self-deprecation ("I wasn't some insanely brilliant guy").
- Cite real studies and books by name.
- Admit a failure in the first third.

### 3.11 Conclusion
The last lesson widens the lens to life and mortality. Close with:
1. one personal answer ("my answer is yes, of course");
2. one universal line ("Our time here is brief");
3. one imperative ("Use what you have to build a life that matters to you");
4. gratitude ("Thank you…").
- **Btube adds** the locked 8 s end card after this.

---

## 4. Presenter delivery system (for the HeyGen avatar)

The avatar cannot improvise gestures, so delivery comes from three things:
- **the script's punctuation** (pauses, per `VOICE_DEFAULTS.md`: expressiveness 0.5, no tags, HeyGen-guideline pauses);
- **the angle the line is assigned to;**
- **the edit:** punch-ins, holds, silence.

| Sentence type | Angle (Btube) | Script / voice treatment | Edit treatment |
|---|---|---|---|
| Hook credential line | FRONT | short clauses, commas between achievements | 1 s b-roll per noun + kinetic caps |
| Relatable question / joke bridge | FRONT wide, held 8–15 s | conversational, a question mark | no cut, no graphics: let it breathe |
| Setup question ("Why do so many…?") | **SIDE** | question, then a full stop and a pause | floating question text beside the head |
| Answer / direct "you" address | FRONT | short declarative | cut to front on the first answer word |
| Honest admission / key takeaway | FRONT **close-up** | short, a full stop, then a pause | punch-in (close-up) for the line only |
| List | VOICEOVER | items separated by commas, last item ends with a full stop | 1 visual per item, ~1–1.5 s |
| Story narration | VO + FRONT alternating | past tense, sensory detail | story b-roll; presenter for reactions |
| Heavy / vulnerable passage | FRONT wide → medium → close | normal sentences, normal pauses | **no graphics**, cuts only between wide and medium |
| Quote or principle | VO | one sentence | quote card / statement card word by word |
| Closing lines | FRONT wide → close-up on the last line | short separate sentences | hold 1.5 s after the last word before the end card |

- **Voice delivery = the owner's **old voice delivery** (`VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md`)**, the same on all three DNAs: Real Acent#1, expressiveness 0.5, speed 1.0, no tags, no slow-down; Monk 1 pace (about 155 wpm), short even pauses (comma 0.25 s, sentence 0.5 s, paragraph 1.0 s), one pointer word per key line, no extra beats before lessons or the closing. Monk 2's slower pace and long silences (`monk2/MONK2_DELIVERY.md`) are **not** used.
- What Monk 2 still decides here is only **which angle carries which line** (table above) and the edit treatment, not how the voice sounds.
- **Eye contact by angle:** front = into the lens (look 76); side = off-camera (look 77). Never use the side angle for a direct "you" line.

---

## 5. Editing and sound-design system (practical)

### 5.1 Rhythm (measured in Monk 2, ads excluded)
- **245 shots. Mean shot 4.7 s, median 2.6 s.**
- **Shot-length distribution:**

  | Shot length | Shots |
  |---|---|
  | under 1 s | 42 |
  | 1–2 s | 49 |
  | 2–3 s | 46 |
  | 3–4 s | 31 |
  | 4–5 s | 18 |
  | 5–8 s | 29 |
  | 8–15 s | 19 |
  | 15 s or more | 11 |

- **By chapter** (mean / median, in seconds):

  | Chapter | Mean | Median | Character |
  |---|---|---|---|
  | Hook | 3.6 | 1.0 | fast |
  | 1 | 4.8 | 3.7 | |
  | 2 | 3.4 | 2.8 | |
  | 3 | 8.3 | 4.4 | |
  | 4 | 8.0 | 3.3 | |
  | 5 | 2.8 | 2.0 | fastest |
  | 6 | 9.6 | 2.7 | contains a **63 s** single shot |
  | 7 | 7.0 | 6.5 | |
  | 8 | 3.7 | 1.9 | |

- **Cuts per minute** swing from 2–5 (intimate) to 23–29 (montages).
- **Rule: alternate fast and slow passages.** After every fast montage (about 1 s shots), give one long held take (15 s or more). Never put two fast or two slow passages in a row for more than about 90 s.

### 5.2 Cutting patterns
- Cut on the word that names the next visual, never mid-word.
- **Question on SIDE, answer on FRONT.**
- Reflective passages alternate side and front about every 2–3 s.
- Punch in to a close-up for 1–2 lines, then back to wide.
- After a punchline, the 1.0 s paragraph break plays on the presenter or the last b-roll (longer only with the owner's OK).

### 5.3 B-roll rules
- Lists: 1 shot per item, 0.8–1.5 s, each with a small label if the item is a word (white text in a dark rounded box, mid-left).
- Stories: shoot-like sequences (an establishing shot, then hands, feet and objects in close-up, then the climax in extreme close-up). Same grade family, rain and night for tension, golden → blue hour for passing time.
- Never show a stand-in's face for "me" or "a person": backs, hands, silhouettes.
- Trauma, abuse or death: stylised illustration or silhouette, never literal stock.
- Studies about "people's lives": archival or home-movie footage with film borders, plus matched young/old pairs.

### 5.4 Text placement and animation
- **Hook only:** big kinetic caps beside the head (white, keyword **gold**).
- **Lessons:** one quiet text style at a time:
  1. a floating question beside the head on SIDE shots (keyword on a **red** box for danger, **green** for gain);
  2. small word-by-word terms bottom centre;
  3. quote cards on b-roll (word-by-word fade, centred, 2 lines max);
  4. statement cards on a gradient (keyword in a white box).
- Words appear **as spoken** (word-level sync, `W()` anchors), fade in over 0.15–0.25 s, and never all at once.
- Keep text off the face. On the front wide, use the left or right third; on b-roll, the centre.

### 5.5 Graphic language (recoloured into the brand colours)
The source's own colours (sampled from the recording, approximate): amber `#FFAD07`, lilac `#B588C5`, blue `#5B97ED`, mint `#73BF9B`, coral `#E06D47`, and an indigo/sky/violet aurora (`#4450DC`, `#5AB9F2`, `#7261E5`). **None of these are used.** They map as follows:
- amber / yellow highlights → **gold** `#FFD21F` (black text);
- mint / green → **green** `#0B7A3B` (white text);
- coral / orange-red → **red** `#D3161C` (white text);
- lilac and blue tiles → the gold / green / red cycle;
- aurora gradients and purple framework backgrounds → black `#0A0A0A` with a soft deep-red or deep-green glow;
- teal keyword text → gold.

| Monk 2 element | Btube version |
|---|---|
| Chapter card: number tile + title strips on a prop collage | white card on a collage of the chapter's props; number tile cycles **gold (black text) → green → red**; title strips in black / white / gold pills; built word by word as the title is spoken; paper-tear wipe in and out (whoosh) |
| Chapter badge top-left | small number tile top-**left** for the whole chapter; the Subscribe pill stays top-right, unchanged |
| Framework (acronym / pyramid) | dark `#0A0A0A` or deep navy card; glass tiers fill one per word; labels white, active tier gold |
| Statement card (aurora gradient) | dark gradient (black → deep green or deep red, low saturation) with white text; keyword in a **gold box with black text** |
| Floating question | white text beside the head on SIDE; keyword box red or green by meaning |
| Receipt / document prop | already in the First $100,000 kit (receipts, source screens); add marker highlight per word |
| Neon icons by the hands | icon carousel (`EL.icons`) or small line icons, one per word |
| 8-tile map | list card / icon overview (`EL.icons` overview) built tile by tile, tiles flip to chapter thumbnails |
| 2D illustration for heavy stories | cream-on-black silhouette illustrations with a spotlight pool (generate or source), slow push |
| Year counter / archival portrait | counter element + portrait with a name lower-third |

### 5.6 Transitions
- Hard cuts by default.
- Paper-tear or collage-shard wipe only into and out of chapter cards.
- Dip to white or a light leak at most 3 times per video, at time jumps.
- Tiles flip only in the hook map.

### 5.7 Music arrangement
- **Hook:** voice and SFX only, or a very low bed (about −30 dB under the voice).
- **New cue or energy shift at each chapter card.**
- **Mood by section:**
  - light lessons: soft ambient piano or pads;
  - stories: a tension pulse;
  - heavy story: felt piano;
  - final lesson: warm strings that grow through the montage, then thin out for the last talk.
- **Bed level:** 18–22 dB under the voice during speech, rising 6–10 dB into paragraph breaks and statement cards. Duck again on the next word (side-chain, 150 ms attack, 400 ms release). **Drop the music completely** for 1–2 s before the most important line of the video.
- **Beat sync:** montage cuts on the beat where the words allow; words win over beats.

### 5.8 SFX placement
- Paper whoosh on chapter-card wipes.
- Soft pop on tiles, icons and tags.
- Light tick on the year counter.
- Projector hum on archival footage (−30 dB).
- The existing Btube SFX (bell, click, card whoosh) stay as they are.
- **No impacts or risers on emotional lines:** silence instead.

### 5.9 Mixing
- Voice: dry and close, light compression (3:1), de-ess, high-pass at 80 Hz. Same chain on every line.
- **Deliver at the locked Btube level** (about −16 to −17 LUFS integrated, true peak −1 dBTP), not the recording's −19.7.

### 5.10 Grade
- Keep look4 (locked).
- Monk 2 adds the targets **lifted blacks (2nd percentile ≈ 0.05), soft highlights (98th percentile ≈ 0.72), warm skin against a cool background, saturation ≈ 0.3**. look4 / True wisdom already sits close to this.
- B-roll: graded towards the same warm/cool split. Archival keeps its faded film colour.

### 5.11 Consistency checklist
- Same room and framing in every presenter shot.
- One text style per beat.
- Chapter badge always visible inside a chapter.
- Every chapter card built word by word with its spoken title.
- Every list item visual within ±0.15 s of its word.

---

## 6. Production workflow (13 stages, mapped to the btube-video pipeline)

| # | Stage | What to do | Deliverable |
|---|---|---|---|
| 1 | Research | gather 1 named study, 1 personal or parable story and 1 number per lesson; real 2026 sources | `research.md` with sources |
| 2 | Idea | an N-lesson promise with an arc-from/arc-to hook; order the lessons practical → transcendent | title + 1-line promise + lesson list |
| 3 | Script | §3 formula: hook (arc / promise / benefits / map) + lesson loops + closing | `script/<Stem>.md` |
| 4 | Refinement | cut to about 8-word phrases; one number and one metaphor per lesson; a question before each reveal; quotable last line per lesson; read aloud at about 155 wpm | final script, timed estimate |
| 5 | Presenter prep | shot split FRONT / close-up / SIDE / VO by §4 (questions on SIDE, answers on FRONT, lists and stories on VO) | `shots.py`, `SHOT_LIST.md` (checkpoint 1) |
| 6 | Recording / AI presenter | voice per `VOICE_DEFAULTS.md`; per-angle HeyGen renders (front = front lines only, side = side lines only); reuse existing renders for the same script | `voice/*.wav`, `renders/front.mp4`, `side.mp4` (checkpoint 2) |
| 7 | Assets | chapter collages, b-roll per word, archival, illustrations for heavy beats, source screens | `clips/`, `assets/`, `build/broll.json` |
| 8 | Editing | timing → scenes (chapter cards, badges, quote and statement cards, frameworks) → base cut with the fast/slow alternation | `build/scenes.json`, base cut |
| 9 | Music / SFX | one cue per chapter, swells into silences, drop before the key line, SFX on wipes and pops | `music.py` CUES, mix stems |
| 10 | Grade | look4 on presenter; b-roll matched warm/cool; archival kept filmic | `work/look/*.mp4` |
| 11 | Mastering | −16 to −17 LUFS, −1 dBTP, voice consistent | final mix wav |
| 12 | QC | `build/qa_sheets.py` 1 fps with words: sync, b-roll matches the story, text off faces, badges, chapter cards, silence beats, plus the existing checks | fixed and re-checked frames |
| 13 | Export | 1080p upload copy (H.264 CRF 21, faststart), 4K when asked; 8 s end card | `out/<Stem>_1080p_upload.mp4` |

---

## 7. Master production prompt (paste-ready)

```
Make a Btube long-form video in the MONK 2 DNA, in the channel's brand colours only (red #D3161C, gold #FFD21F with black text, green #0B7A3B, on black #0A0A0A, white text), with the locked channel items.

SCRIPT
- Topic: <topic>. Format: <N> lessons, 12–20 min, about 155 wpm.
- Hook (35–45 s): Arc ("I went from <low> to <high>"), Promise ("<N> <truths> that <outcome>"), 3–4 visual Benefits, Map ("Here are the <N>… Let's dive in").
- Each lesson: Bridge question or joke → "Number <n>: <2–4 word title>" → Proof (personal failure story, named study, or parable) → Named principle (term, acronym or 3 tiers) → one quotable line + silence.
- Order: practical → personal → heavy (warn first) → transcendent. About 8-word phrases, a question before each reveal, one number and one physical metaphor per lesson, self-deprecation after the hook.
- Close: personal answer → universal line → imperative → "Thank you".

DELIVERY (old voice delivery on every DNA: VOICE_DEFAULTS + monk1/MONK1_DELIVERY.md; Real Acent#1, expressiveness 0.5, speed 1.0, no tags, no slow-down, Monk 1 pace and pauses)
- SIDE (look 77): setup questions only. FRONT (look 76): answers, "you" lines, jokes. FRONT close-up: admissions and takeaways. VOICEOVER: lists, stories, studies, quotes.
- Render each angle from its own cut audio only. Reuse renders for unchanged lines.

VISUALS, SCENE BY SCENE
- Hook: kinetic white caps beside the head, keyword gold; 1 s b-roll per noun; 8-tile map that flips to chapter thumbnails.
- Chapter card per lesson: white card on a prop collage, number tile (gold/green/red cycle), title strips built word by word as spoken; paper-tear wipe + whoosh; chapter badge top-left for the whole chapter.
- Proof: story b-roll shot like a short film (hands, feet, objects, no stand-in faces); real places for biography; named studies as 3D document mockups or source screens; data on real photos (tags and props pop per word).
- Principle: framework graphic (glass tiers fill per word) or a statement card (dark gradient, keyword in a gold box) or a quote card on b-roll (word-by-word fade).
- Heavy story: no graphics on the presenter for up to 60 s; cuts only wide ↔ medium ↔ close; stylised cream-on-black illustration for trauma.
- Life or "people" studies: archival home-movie montage with film borders, 1 shot per listed word.

CAMERA / LOOK
- look4 presenter (locked). Front wide centred; side 3/4. Close-up punch-ins on 1–2 lines per lesson. Slow 3–5 % push-ins on documents, photos and the final line. Lifted blacks, soft highlights, warm skin against a cool background.

EDITING
- Hard cuts on the word. Mean shot about 4–5 s, median about 2.5 s; alternate fast montages (0.8–1.5 s) with long held takes (15 s or more). Question on side → answer on front. A 1.0 s paragraph break after each lesson's line (no longer without the owner's OK). At most 3 light-leak or dip-to-white transitions.

MUSIC / SFX
- Hook voice-led (bed off or about −30 dB). New cue at each chapter card. Bed 18–22 dB under the voice, swelling 6–10 dB into silences; drop it fully before the video's key line. Felt piano for the heavy story; warm strings for the final montage. SFX: paper whoosh on chapter wipes, soft pops on tiles and icons, projector hum on archival. No impacts on emotional lines.

LOCKED BTUBE ITEMS (unchanged)
- Small red Subscribe pill top-right all the time; subscribe + bell prompt on a FRONT shot about 2:00; disclaimer early; beep only for curse words; 8 s "Subscribe or Follow / @Abakasika" end card after "Thank you".

TIMESTAMPS (15-min example)
0:00 hook · 0:40 L1 · 2:20 L2 · 4:10 L3 · 6:00 L4 · 7:40 L5 (fast) · 9:30 L6 heavy (slow) · 11:40 L7 · 13:10 L8 + montage · 14:40 close · +8 s end card

EXPORT
- 1920×1080, 24/25/30 fps matching the renders, H.264 high CRF 21, yuv420p, AAC 48 kHz stereo 192 kbps or more, −16 to −17 LUFS, −1 dBTP, +faststart. 4K master on request.

QC
- 1 fps sheets with words (build/qa_sheets.py): every card element word-synced, b-roll matches the story, text off faces, chapter badge correct, silence beats present, no visual bugs. Fix, re-check, then send.
```

---

## 8. How Btube's Monk 2 differs from the source video

| Topic | The source video does | Btube Monk 2 does |
|---|---|---|
| Brand colours | multi-colour number tiles (yellow, lilac, blue, green, orange), teal/purple accents | brand red / gold / green on black and white; chapter tiles cycle gold → green → red |
| End | no end card; ends on "Thank you, and I love you" | keep the 8 s "Subscribe or Follow / @Abakasika" end card **after** the thank-you line |
| CTA | none in the video | small Subscribe pill top-right all the time + bell prompt about 2:00 |
| Disclaimer | none | early disclaimer bar |
| Presenter | real person, 2 cameras, old clips in other outfits | HeyGen avatar looks 76 (front) and 77 (side), one outfit; look4 |
| Loudness | recording −19.7 LUFS | −16 to −17 LUFS |
| Hook music | essentially none | allowed very low; the voice leads |
| Text in lessons | quiet captions, quote and statement cards | add these styles to the First $100,000 card kit; cards stay word-synced and never blank |

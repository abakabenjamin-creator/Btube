# MAIN MONK: master visual DNA

**This is the main visual DNA for every video I edit for the channel** (set by the channel owner, 2026-12-27).

**How it fits with the older files:**
- It combines the new DNA colours with the editing rules in `editing_style_prompt.md`. Those rules still apply unless something here changes them.
- It adds a measured scale from the Monk 1 video (`angles/angle_pattern.md`): how often he changes angle, what fills the voiceover, and how graphics and data are used.
- Where this file conflicts with `editing_style_prompt.md` or `monk1_visual_dna.md`, **this file wins**.
- **Production layer (2026-12-31):** `monk2/MONK2_DNA.md` adds the story structure, script formula, delivery-by-angle, pacing, chapter cards and badges, quote and statement cards, illustrated and archival b-roll, and music/silence rules learned from the owner's "Monk 2" reference. The colours in §1 still apply: Monk 2 elements are recoloured into red, gold and green.

---

## 1. Colours

These are the only brand colours. They replace every earlier set, including the November red #E10600, white, yellow #FFD400 and green #00A651.

| Colour | Code | Text on it | Contrast |
|---|---|---|---|
| **Red** | `#D3161C` | **White** | 5.4 : 1 |
| **Gold** | `#FFD21F` | **Black** (never white: only 1.5 : 1) | 13.7 : 1 |
| **Green** | `#0B7A3B` | **White** | 5.4 : 1 |

**Base colours**, used for backgrounds and plain text, not as brand colours:
- **Black `#0A0A0A`:** card and graphic backgrounds.
- **White `#FFFFFF`:** all ordinary text.
- On black, gold text is very readable (13.7 : 1).
- Red or green *text* on black is only 3.7 : 1. Use it for big bold numbers only (24 px or larger), never for body text.

**Each colour has one job,** so viewers learn what it means:

| Colour | Job | Examples |
|---|---|---|
| **Gold** | The **one** key word or number on a card, or in a thought on the side view | "they sell **feelings**", "**$1,700**" |
| **Green** | Money growing, gains, the right move, the winner | Compounding curves, the winning saver's total, Solomon |
| **Red** | Money shrinking, losses, fees, debt, warnings, the wrong move | Fee numbers, a crashing line, Simon's overtime |

The job column is a suggestion: change any job you don't like.

**Colour rules:**
- **One gold item per card or thought.** Never two.
- **Never colour a word green or red just for decoration.** Use them only when the line is about gain or loss.
- **Red is for warnings, not for branding the frame.** There are no red borders or red bars on every shot. The ABAKA SIKA mark and the Subscribe button keep their own design.

**Fonts (unchanged):**
- **Poppins Bold or ExtraBold:** titles, numbers and framework cards.
- **Inter:** everything else.

---

## 1b. Presenter look: one studio, best crew (always)

> **LOCKED (owner, Dec 2026): The First $100,000 is the editing DNA.** The presenter look is **look4**: skin **smoothness** from the Main Monk look below (band smoothing, real pores kept, blotches evened) combined with the **room colours and skin tone of the owner's "True wisdom.mp4" reference** (fitted in `first100k/build/tw_look.json`). No sharpening, no grain. (Censor beep: only in videos whose script has curse words.) Script: `first100k/build/look4.py`, run with `look_run.sh`. Reference result: `first100k/out/First100K_1080p_upload.mp4`. This note overrides the room-colour (room photo / room LUT) and grain lines in Rule 0 below; the smoothness lines still apply.

> **Rule 0, from the owner: match the look reference clip `suit/assets/ref/look_ref.mp4`.** It sets the skin texture, skin colour, smoothness and room colours.
> - **Skin colour and tone range:** matched to the owner's own skin in `suit/assets/ref/look_ref3.mp4` (red polo close-up, real camera): natural, deeper brown, never lighter or orange. The owner said the earlier copper version was "too light". Done with L/a/b quantile curves on face skin (`suit/build/skincurves.py`), applied to all visible skin. Lips get a lighter touch; eyes are excluded.
> - **Skin smoothness:** set band by band to the reference's measured level:
>   - Fine pores toned down to the reference.
>   - Dark marks and creases lifted out, at both the small and the larger scale.
>   - Blotches evened.
> - **Dark marks:** lifted smoothly at the mid and large detail sizes. Never filled with flat patches, which reads as paint or artwork.
> - **Texture, smoothness, softness:** matched to the owner's close-up clip `suit/assets/ref/look_ref3.mp4` (real camera footage) at 6 detail sizes, from pores to broad patches (`suit/build/bandmatch.py`). Faces are scaled to the same width before measuring. Every frame is measured and each detail size is set to the reference level, smoothed over time. Colour blotches are evened. The crisp-detail sharpen stays off the skin, so skin is soft like the clips while room, clothes and eyes stay crisp.
> - **Never touched:** glasses, eyes, brows and beard. Lips get a lighter warm shift.
> - **Presenter voice (no echo):** never use the avatar render's own soundtrack; it is band-limited and smeared and sounds hollow or echoey. Re-voice his lines with the same HeyGen voice and settings as clean TTS, then time-warp each syllable onto his lips (MFCC DTW + WSOLA, `suit/build/cleanvoice.py`). No big EQ boosts: the clarity pass is a gentle polish only (at most +4 dB).
> - **Hard cuts everywhere:** full-screen cards cut in and out (their contents still animate). The side view starts already framed, with no zoom after the cut.
> - **Avatar-scene words (Monk 1 motion):** 86 px Inter ExtraBold. Each word appears at full size about 0.6 em below the line at 35% opacity, then rises and brightens onto the line over 0.45 s (ease-out). No flying letters. Only these words got bigger; every other card keeps its size.
> - **Stock must show the exact words spoken** (no women for "he", no novels for "retirement packet"). Real people mentioned by name get their **real photo FULL SCREEN** while the name is said (whole photo at full height, the same photo blurred behind it so every pixel is covered, slow push-in, name pill bottom-left). Low-res photos are AI-upscaled first (Ronald Read 4x).
> - **Monk 1 objects:** each framework part gets a soft-3D object on black with a dark red glow (measuring tape = Measure, needle and gold thread = Stitch, suit on hanger = Wear, coin hourglass = time), with text on the left and a slow push-in, like his brain and glowing-figure shots.
> - **Room colour and brightness:** matched object by object to the owner's room photo `suit/assets/ref/brightness_ref.jpg`. That means a cream wall, beige curtains, deep amber wood, bright warm lamp shades and evening blue through the blinds. Wall, curtain, wood frame, slats, sky light, lamp shade, lamp base and table legs are paired between the photo and the cameras. The fit uses a smooth curve, so it never looks blotchy or posterised (`suit/build/roomlut.py`). It affects room pixels only; the skin is not touched. The side camera is then matched to the finished front room, object by object (the owner chose the front view), using `room_lut_side.npy`.
> - **Real-footage feel (owner: "like a human being, not artwork"):**
>   - Soften the AI brush-stroke micro-structure (finest two detail sizes at 35%).
>   - Add real pore and fine-mottling texture locked to the face, tracked with landmarks so it moves with the face (`PA` = 1.5).
>   - Add a fine, soft camera grain over the whole frame.
>   - **No sharpening anywhere:** sharpening makes AI footage look painted.
> - Measured by `suit/build/refmatch.py`; applied by `suit/build/look2.py`. The same settings are used on front and side.
> This rule overrides the smoothing, rim and background lines below.

Every avatar video, on both front and side view, gets this finish before any graphics go on. The goal: it looks like one shoot in one room, lit by a professional crew on a cinema camera, not like two separate AI renders.

**Skin (always on):**
- **Smooth the facial skin texture on every frame.**
  - Mask the skin: face oval minus eyes, brows, lips, beard, glasses and hairline.
  - Inside the mask, soften blotches, pores and AI noise.
  - Keep enough fine detail that it still reads as real skin, never plastic or blurred.
- **Even out the tone.** Take down redness, shine and patchy colour, and keep the natural warm skin colour.
- **Same skin on both cameras.** Front and side get the same strength, so his face doesn't change between cuts.
- **Hands and neck** get a lighter pass, so they match the face.

**Light (built in the grade):**
- **Key light:** soft, warm-neutral light on his face from the side he faces, about 45° off camera, so one side is a touch brighter. The face is the brightest thing in frame.
- **Rim light:** a thin, cool-to-neutral edge of light on the hair, shoulders and the back edge of the jaw, separating him from the background. It's subtle and never a glowing halo.
- **Fill:** low, so the shadow side keeps shape (about a 3 : 1 key-to-fill look). The shadows stay soft, never muddy.
- **Background:** about 1–1.5 stops darker than his face, with a gentle vignette. Practical lamps can glow warm.
- **Same set-up on both cameras:**
  - Key from the same side of the room.
  - The same rim colour.
  - The same background brightness.
  - Cutting FRONT ↔ SIDE must feel like two cameras in one lit room.

**Camera finish:**
- **One colour grade for both views.** Match the side view to the front: skin tone, contrast, black level and white balance.
  - Warm highlights, deep but not crushed blacks, natural skin.
  - The b-roll is graded to the same look.
- **Cinema-camera feel:**
  - Gentle highlight roll-off, with no clipped white on the forehead.
  - A slight shallow-depth look on the background.
  - A fine, even grain over everything, so the AI render and the stock footage sit together.
- **Sharpness:** clean eyes and hairline, with a light local-contrast boost on the eyes only. No over-sharpening halos.
- **Steady frame:** the punch-ins and push-ins from the style prompt are smooth, eased camera moves, like a dolly or slider.

**Audio to match:** a clear, broadcast voice on both views, with the same EQ, the same level and the same room feel, so the voice doesn't jump at a cut.

**Tools already built:** these are in `ahead/build/` and can be reused for every video:
- `skin.py`: face-mesh skin mask and retouch.
- `skin2.py`: skin texture and colour matched to a reference.
- `match_lut3.py`: matches one camera's grade to another or to a reference.
- `clarity.py`: the broadcast voice pass.

The key light, rim light and vignette are added as soft, masked light passes in the same grade.

> Note: this is a relight in post. It can shape and balance light convincingly, but it can't add light that the render never had, such as filling a fully black side. If a HeyGen look is very flat or badly lit, re-shoot or replace that avatar look rather than push the grade until it breaks.

---

## 2. The Main Monk scale: targets for every long-form video

These numbers come from measuring the Monk 1 video (331 shots, 18 min). The target band is what to aim for in a 10–20 minute video.

### 2a. Shares of the edit

| What | Monk 1 measured | **Target band** |
|---|---|---|
| FRONT view (presenter facing camera) | 44 % of runtime | **40–50 %** |
| SIDE view (presenter at an angle) | 16 % | **12–20 %** |
| VOICEOVER (presenter off screen) | 40 % | **35–45 %** |
| Inside the voiceover: moving footage (luxury b-roll plus archive) | 54 % | **50–60 %** |
| Inside the voiceover: designed visuals (graphic cards plus real screens) | 46 % | **40–50 %** |
| Real screen captures (source pages, documents) | 6 % of voiceover | **5–10 %** (every quoted source gets one) |
| Number and data visuals | about 50 s in 18 min | **at least one per proof number** (the style prompt calls for this, and Monk 1 is too light on charts) |

### 2b. Shot length

| Shot type | Monk 1 average | **Target** |
|---|---|---|
| FRONT | 4.5 s (median 3.7) | **3–6 s**. Takeaway lines may run 6–14 s. |
| SIDE | 2.9 s (never more than 6.6) | **1.5–4 s**. Never more than 7 s. |
| Graphic card | 4.6 s | **3–6 s**, long enough to read. Up to 20 s for a quiz or a list that builds. |
| B-roll clip | 1.9 s | **1.5–4 s, about 2 s typical** (Monk 1 pace; see §6) |
| Whole video | 3.3 s per shot | **3–4 s per shot** |
| Angle changes | 14 per minute, steady | **10–15 per minute**, with no slow middle |

### 2c. Rhythm

- **The main rhythm is FRONT and VOICEOVER taking turns.** Together they make up more than half of all angle changes.
- **SIDE is a short break inside FRONT stretches:** FRONT → SIDE → FRONT.
- **After b-roll, come back on FRONT.** Voiceover hands back to FRONT 3 times out of 4.
- **Change angle about once per sentence.** About 4 in 5 cuts land in the middle of a sentence, at a phrase break, on "and", "so", "but" or "because". The voice carries straight across the cut.
- **Pace through the video:**
  - **Hook:** fastest. About 2 s per shot, mostly b-roll. All three angles within the first 15 s.
  - **Middle:** steady.
  - **Close:** slowest. The last 30–40 s is one long FRONT shot with no b-roll.

### 2d. Which angle carries which kind of line

| Kind of line | Goes on | Monk 1 measured |
|---|---|---|
| **Hook** | Mostly VOICEOVER, with quick FRONT and SIDE shots between | VO 46 % |
| **New point** (framework name, list item, "First…") | **A VOICEOVER graphic card names it**, then cut to FRONT to explain | VO 79 % |
| **Principle or takeaway** | **FRONT**, held longer. Can be followed by the principle card. | FRONT 66 % |
| **Personal story** | Switch FRONT, SIDE and VO every phrase. The key moments get the longest FRONT shots. | about 3.5 s a shot |
| **Famous-person story** | Archive footage, cut on each detail | VO 78 % |
| **Number** | VOICEOVER graphic (counter, bar, curve, calculator) | VO 60 % |
| **Joke or aside** | Setup on b-roll is fine. **The punchline lands on FRONT or SIDE** so we see his face. | FR 40 %, SI 25 % |
| **Transition** ("Now let's go to…") | **SIDE or a chapter-map card.** FRONT is saved for content. | SI 28 %, VO 57 % |
| **Ending** | **FRONT**, one long take | FRONT 71 % |

---

## 3. The graphics system, learned from Monk 1 and recoloured

Monk 1 uses a small set of graphics that come back again and again. Each one is used here in the Main Monk colours.

| Graphic | When it's used | How it looks in Main Monk |
|---|---|---|
| **Chapter map** (three bubbles on a dashed orbit, such as Self / Others / Reality) | Every section change. The camera pushes into the active bubble. | Black field. Active bubble red with a white label. The others white at 10 %. |
| **Framework card** ("2 / 5", with progress marks) | Each framework | Black. Number in Poppins. The active mark gold. Different entrance each time. |
| **List card** (pyramid levels, Personal / Permanent / Pervasive, cheat codes 1–3, C-A-R-E) | Each list item, as he says it | Black. Items appear one by one. The current item gold, the earlier ones white at 50 %. |
| **Icon trio** (attention, credit, ownership) | Lists of three actions | White line icons in red circles on black. The active icon's label gold. |
| **Principle card** | The takeaway line | Black. White text. One gold word. A subtle hit sound. Same design every time. |
| **Quiz or clipboard card** | Questions he reads out | A clean card on black. Questions in white. Answers appear in green (right) or red (wrong). |
| **Data callout beside the presenter** (donut, counter, "$3B → $160B") | A number said on camera | Beside him, never on his face. Growth green, loss red, the key number gold. |
| **Counter, bar or curve** (full screen) | Proof numbers, compounding | Black. Growth green, loss red. Source in small white text at the bottom. |
| **Phone calculator** | Any sum in the script | He moves to the side, and a calculator types out the sum. Result in gold. |
| **Real source scroll** | Every quoted study or source | A real screen capture of the source page, with the quoted line highlighted in gold at about 35 %. |

### 3b. Reference video: Monk 1 is the visual model

**The Monk 1 video** (`monk 1.mp4`, Nov 18 copy) **is the reference for how graphics, stock footage and data look and move.** Match its feel, not its colours: everything is recoloured to the Main Monk palette (§1).

**Graphics:**
- **Look:**
  - Soft, premium 3D objects: a glossy brain, a see-through layered pyramid, a glowing neon human figure, rounded icon discs.
  - Frosted-glass cards with a soft blur behind them.
  - Smooth gradient fields and a lot of empty space.
  - One idea on screen at a time.
- **Motion:**
  - The camera drifts or pushes slowly through the graphic, with gentle depth between layers.
  - List items light up one at a time, while the other items dim or blur back.
  - Nothing snaps; every move eases in and out.
- **Type:**
  - Clean rounded sans serif with generous spacing.
  - Short labels: one to four words per item, never sentences on a card.
- **Recolour:**
  - Pastel lilac, pink and blue fields become black `#0A0A0A`, with a faint red radial glow.
  - Glass cards become frosted black.
  - The active item turns red (white text) or gold (black text).
  - Gains are green, losses red.

**Stock footage:**
- **Literal match.** The clip shows exactly what the line says: an elevator button for "walked me out to the elevator", a subway carriage for "train ride home", a firefighter for "firefighter".
- **Cinematic real moments:** shallow focus, warm or moody light, often slow motion, people not posing.
- **Fast inside a beat:** two to five quick clips can cover one voiceover sentence.

**Words over footage:** when a line is a quote or the hook payoff:
- A short phrase is set small and centred over darkened footage.
- It fades in word by word.
- One word turns gold.

**Real people:**
- Archive clips or photos of the actual person (Ed Sheeran, Buffett, Bill Campbell), held 2–3 s each.
- Book covers and real photos sit on a clean card with a slow Ken Burns move.

**Sources:** the real document or web page scrolls slowly, with the quoted sentence highlighted (gold at about 35 %).

**Data:**
- Big numbers sit on a glass pill.
- Rings fill to show a percentage.
- A clipboard or quiz card shows questions, with the answers appearing in colour.
- Counters run up to the number as it's said.

**These rules from the style prompt still apply:**
- Text on a card appears with the card, already set (no typing).
- Letters that fly from his mouth are only for the side view.
- Words over footage and name tags follow §6 (the Monk 1 way).

---

## 4. Section-by-section map (use with §2)

1. **Cold open:**
   - About 2 s per shot.
   - The dream number on a counter.
   - One cinematic metaphor shot.
   - N small markers for the N frameworks.
   - Suspense music underneath.
2. **Chapter map:** at every new section.
3. **Each framework:**
   - Framework card (voiceover).
   - FRONT explains.
   - Proof number on a graphic, with a source scroll if one is quoted.
   - Examples on luxury b-roll, switching FR / SI / VO every phrase.
   - Takeaway line on FRONT, held.
   - Principle card.
4. **Lists inside a framework:** each item named on a card (voiceover), then explained on FRONT, with SIDE for the short bridging lines.
5. **Peak framework:**
   - Split-screen comparison, with the winner going green and the loser red.
   - About 1 s of silence before the reveal.
   - The story on archive footage, cutting back to FRONT for his reactions.
6. **Recap:** the principle cards come back and stack.
7. **Close:**
   - FRONT, with a slow push-in and one long take.
   - The comment question as a still bubble above his shoulder.

---

## 5. Paste-ready prompt (for the Monk 1 project and video agents)

> **MAIN MONK DNA (master visual style).** Brand colours: red `#D3161C`, gold `#FFD21F`, green `#0B7A3B`, on a black `#0A0A0A` base, with white for plain text. White text on red and green; black text on gold (never white on gold). These replace all earlier brand colours. Gold = the one key word or number per card or thought. Green = money growing, gains, the winner. Red = money shrinking, losses, warnings, the loser. Fonts: Poppins Bold for titles and numbers, Inter for the rest.
> **Edit scale:** FRONT 40–50 % of runtime, SIDE 12–20 %, VOICEOVER 35–45 %. Voiceover is about 55 % luxury or archive footage and 45 % graphics or real screens. Change angle about once per sentence, cutting mid-sentence on "and / so / but / because". Average 3–4 s per shot, 10–15 angle changes a minute. FRONT shots 3–6 s, with takeaways up to 14 s. SIDE 1.5–4 s, never more than 7 s. Cards 3–6 s.
> **Who carries what:** each new point is named on a voiceover graphic card, then explained on FRONT. Takeaways go on FRONT, held, then the principle card. Transitions go on SIDE or a chapter-map card. Numbers go on graphics (counter, bar, curve, calculator), with real source scrolls for quoted studies. Punchlines land on his face. After b-roll, return to FRONT. Hook: fastest, about 2 s per shot. Close: one long FRONT take with no b-roll.
> **Presenter look (always):** a real person with real skin texture, never artwork. Keep pores and fine texture; only gently even out the tone (frequency separation, no beauty blur, no cut-out relight, no fake rim). Grade front and side view as one studio shoot: soft warm key light from the side he faces, a subtle rim light on hair and shoulders, low fill (about 3 : 1), background 1–1.5 stops under the face, the same white balance, contrast and blacks on both cameras, gentle highlight roll-off, fine grain, and eased camera moves. Grade the b-roll to match. Same voice EQ and level on both views.
> **Recurring graphics:** chapter map (three bubbles, active one red), framework card "N / 5" with a gold mark, list cards that build item by item with the current item gold, icon trios in red circles, principle card (black, white text, one gold word), quiz card with green and red answers, data callouts beside the presenter, phone calculator, real source scroll. Card text appears with the card, already set. Side-view text flies from his mouth. Monk 1 visual style: quick literal b-roll (~2 s a clip), small word-by-word quotes over darkened footage for the hook and quotes, glass name pills on real people.

---

## 6. Settled: Monk 1 wins on visuals (2026-12-27)

The channel owner confirmed that the Monk 1 video pulled from Google Drive is **the** visual style for Main Monk. Where the older written style prompt disagreed, the visuals now follow Monk 1:

1. **B-roll pace:** quick, as in Monk 1. About 2 s per clip, 2–5 clips inside one voiceover sentence (range 1.5–4 s). This overrides the older 3–6 s rule.
2. **Words over footage:** allowed in the Monk 1 way. A short phrase or quote is set small and centred over darkened footage and fades in word by word, with one gold word. Use it for the hook and for quotes, not on every clip.
3. **Name tags on real people:** allowed. A small frosted-glass pill, lower left, gives the name and a one-line role (e.g. "Warren Buffett · Investor").
4. **Numbers:** shown the Monk 1 way, on cards: big number pills, rings, counters, the clipboard quiz and simple bars. Charts stay simple, one idea each. Every proof number still gets a visual.
5. **Footage choice:** cinematic and an exact match to the line comes first, as in Monk 1. Use luxury footage where the line is about wealth or the good life. Struggle scenes stay true to the story.

Colours stay Main Monk (§1). The presenter look stays §1b.

## 7. Final check (added to the style prompt's checklist)

1. Are only `#D3161C`, `#FFD21F` and `#0B7A3B` used as brand colours, with no leftover November colours?
2. Is all text on gold black, and all text on red and green white?
3. Is there exactly one gold item per card or thought, and is green or red used only for gain or loss?
4. Are FRONT, SIDE and VO shares and shot lengths inside the §2 bands?
5. Is each new point named on a card, each takeaway on FRONT, and each transition on SIDE or the map?
6. Is the hook fast and the close one long FRONT take?
7. Does he look like a real person on camera, with pores and texture visible and nothing painterly, plastic or cut-out, the same on both views?
8. Do FRONT and SIDE cut together like one lit room: the same key side, the same rim, the same white balance and black level?
9. Are there no clipped highlights on the face, no sharpening halos, and is the b-roll graded to the same look?

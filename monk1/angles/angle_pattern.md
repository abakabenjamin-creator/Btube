# Monk 1: how he switches camera angles

**Source:** `monk 1.mp4`, the Nov 18 copy from Drive (`src/monk1_nov18.mp4`, 19:05). I measured on the clean cut: the same video with the ads, his plug for another video and the phone screens taken out, and the intro moved to the front, as listed in `../cut_list.md`. That cut runs 18:01. `angle_map.csv` gives every shot's time in both the clean cut and the original file.

**How it was made:**
- **Cuts:** FFmpeg scene detection (`select='gt(scene,0.25)'`). Cuts less than 0.4 s apart were merged, leaving **331 shots**.
- **Labels:** I took one frame from the middle of each shot and checked all 331 by eye. A face detector and a background match backed this up.
- **Words:** faster-whisper (small.en) with word timestamps, 2,858 words in all. A word belongs to the shot its midpoint falls in. Whisper's timing is off by about ±0.2 s.

**What the labels mean:**
- **FRONT:** the camera facing him straight on, with the sofa behind him. It covers both the wide shot and the tight close-up from the same angle.
- **SIDE:** the second camera, off to one side. He sits in the chair facing frame right, with shelves behind him.
- **VOICEOVER:** he is off screen. You see stock b-roll, the pink and blue graphic cards, archive clips (Ed Sheeran, Steve Jobs, Buffett, Bill Campbell) or screen recordings.
- Shots of him with text over them still count as FRONT or SIDE.

---

## 1. Share of runtime and shot length

| Angle | Shots | % of runtime | Avg shot | Median shot | Shots under 2 s | Shots of 10 s or more | Avg time before the angle changes |
|---|---|---|---|---|---|---|---|
| **FRONT** | 106 | **44 %** | **4.5 s** | 3.7 s | 16 | 3 | 4.5 s |
| **SIDE** | 60 | **16 %** | **2.9 s** | 2.5 s | 16 | 0 (longest 6.6 s) | 3.0 s |
| **VOICEOVER** | 165 | **40 %** | **2.6 s** | 2.0 s | 81 | 3 | 4.8 s |

- The whole video averages **3.3 s per shot**.
- The angle changes about **14 times a minute**, and that rate holds from start to finish (22–34 changes in every 2-minute block).
- **A voiceover stretch often has several shots in a row.** That happens in 31 of its 89 stretches, so b-roll cuts quickly inside one voiceover beat. FRONT and SIDE are almost always a single shot before the angle changes.
- **On FRONT he talks; SIDE is a short insert.** FRONT is the longest presenter shot. SIDE never runs longer than 6.6 s.

## 1b. What fills the voiceover

I sorted all 165 voiceover shots by what is on screen. Voiceover takes 7:11 in all, 40 % of the video.

| Type | Shots | Time | % of voiceover | % of whole video | Avg shot |
|---|---|---|---|---|---|
| **Stock b-roll clips** (people, offices, sport, nature; includes 5 clips framed in a card in the intro) | 95 | 3:04 | **43 %** | 17 % | 1.9 s |
| **Archive footage of real people** (Ed Sheeran, Steve Jobs, Buffett, Bill Campbell, Seligman) | 20 | 0:48 | **11 %** | 4 % | 2.4 s |
| **Graphic cards** (pyramid, brain, circle map, CARE, cheat-code cards, icon cards, quiz clipboard, AI list) | 38 | 2:54 | **40 %** | 16 % | 4.6 s |
| **Screen recordings / documents** (Google study page, job listings, AI chat, code) | 12 | 0:26 | **6 %** | 2 % | 2.2 s |

- **Moving footage is 54 % of the voiceover** (stock plus archive). **Designed visuals are 46 %** (graphics plus screens).
- **Real data or charts are rare.** Only about 50 s of the whole video shows numbers: the 3-question quiz clipboard (about 43 s), Buffett's "$3 Billion", and one stock close-up of a receipt. There are no bar or line charts.
- **Graphics stay on screen about 2.5× longer than footage** (4.6 s against 1.9 s). Footage is cut fast for energy; cards are held long enough to read.
- **About 32 s of the stock has a word or quote over it**, mostly in the hook.
- The `voiceover_type` column in `angle_map.csv` gives the type for each voiceover shot.

## 2. Which angle carries which kind of line

These figures are the share of spoken words in each category that fall on each angle.

| Content | FRONT | SIDE | VOICEOVER | Rule |
|---|---|---|---|---|
| **Hook** (0:00–0:47) | 28 % | 26 % | **46 %** | Fastest part of the video: 25 shots averaging **1.9 s**. Mostly b-roll with a word on screen, with very short FRONT and SIDE shots between. All three angles appear within 15 s. |
| **Main points** (framework names, list items such as "C is curiosity", "First, give attention") | 16 % | 6 % | **79 %** | **Each new point is said over a graphic card (voiceover).** Then he cuts back to his face to explain it. |
| **Principle / takeaway lines** ("Life is about selling", "Trust takes years to build and seconds to destroy") | **66 %** | 10 % | 23 % | **The line he wants you to remember is said to camera, on FRONT.** This is where his longer FRONT shots go. |
| **Stories / examples** (getting fired, Ed Sheeran, Bill Campbell, the genius CEO, Buffett, Steve Jobs, the Google study) | 41 % | 17 % | 41 % | **Personal stories switch FRONT → SIDE → VO almost every phrase** (the firing story: 35 shots, average 3.5 s). **Stories about famous people are mostly archive footage** (Ed Sheeran: 7 of 9 shots are voiceover). |
| **Numbers** ($100 at 2 %, 98 %, $3 billion, 180 teams, 85 %) | 26 % | 14 % | **60 %** | Numbers usually go on a graphic or a clipboard card. When he says a number on camera, it gets a text graphic beside him (98 % on SIDE, "76 / $3 Billion"). The longest card shots (17–23 s) are the quiz questions. |
| **Jokes / light asides** (teenage daughter, "punch you in the face", restless chickens, "Sometimes all three.") | 40 % | 25 % | 36 % | The **punchline goes on a presenter angle** (FRONT or SIDE), so you see his face. The setup can be b-roll. SIDE appears more here than anywhere else except transitions. |
| **Transitions** ("That's where we go next", "Now let's go to the second level") | 15 % | **28 %** | **57 %** | **The connecting line goes on SIDE or a voiceover card**, usually the circle map (Self, Others, Reality) showing where we are. FRONT is saved for content. |
| **Ending** (16:48 to end) | **71 %** | 14 % | 15 % | **It slows right down.** Shots average 6.7 s, and the last shot is **one FRONT take of 39 s** (the teacher lesson to the end), with no cuts. |

## 3. Order and timing

**Which angle comes next** (counted every time the angle changes):

| From \ to | FRONT | SIDE | VOICEOVER |
|---|---|---|---|
| **FRONT** | – | 37 | **67** |
| **SIDE** | **35** | – | 22 |
| **VOICEOVER** | **69** | 20 | – |

- **The main rhythm is FRONT ↔ VOICEOVER.** It accounts for 136 of 251 angle changes. The two most common three-step runs are FRONT → VO → FRONT (51) and VO → FRONT → VO (44).
- **SIDE is mostly a short insert next to FRONT.** It comes from FRONT or goes back to it 72 times, against 42 times next to a voiceover. FRONT → SIDE → FRONT happens 20 times.
- **Voiceover almost always hands back to FRONT** (69 vs 20 to SIDE). After a b-roll stretch he comes back looking straight at you.

**How long he stays on one angle:**
- The median is **1 sentence**: FRONT averages 0.9, SIDE 0.6 and voiceover 1.1 sentences before the angle changes.
- **About 4 in 5 cuts land in the middle of a sentence** (260 of 330), at a phrase break. The new shot most often starts on "and", "so", "but", "because" or "now". The sentence carries on across the cut.
- **He stays longer on FRONT** only for takeaway lists and the close: the 13.8 s "Tell them what you believe in…" shot, and the final 39 s.

## 4. The rules in short

1. **Name it on a card, explain it on his face.** Each framework, list item or new point starts as a voiceover over a graphic, then cuts to FRONT for the explanation.
2. **The takeaway line goes on FRONT,** and it's allowed to run longer (5–14 s).
3. **SIDE is a 1–3 s insert** for connecting lines, set-ups and asides ("and he…", "That's where we go next", "Sometimes all three."). It is never used for a main point and never runs past 7 s.
4. **Change angle about every sentence, cutting mid-sentence on "and", "so", "but" or "because".** The voice runs straight across the cut.
5. **Personal stories switch all three angles every phrase.** Famous-people examples sit on archive footage. Numbers go on a card.
6. **The hook is fastest** (about 1.9 s per shot, mostly b-roll with a word on screen). **The ending is slowest** (one long FRONT take, with no b-roll).
7. **After b-roll, come back on FRONT.**

## 5. Three example passages

**A. Teaching a framework: the proof pyramid (1:10–1:57, shots 36–52)**

| Shot | Angle | Words |
|---|---|---|
| 36 | VO (pyramid card) | "So here's our first framework. I call it the proof pyramid." |
| 37 | FRONT | "You need three kinds of proofs to build that confidence, that self-trust." |
| 38 | VO (card) | "The base of the pyramid is proof of action." |
| 39 | FRONT | "Do one small hard thing that you've been avoiding." |
| 40 | VO (card) | "The middle of the pyramid is proof of integrity." |
| 41–43 | SIDE | "Make one small promise to yourself and keep it every day." |
| 44 | VO (card) | "And finally the top of the pyramid is the proof of recovery." |
| 45 | FRONT | "When you come back…" |
| 46–48 | VO (b-roll) | "…after failure or rejection or embarrassment…" |
| 49 | SIDE | "…your brain gets rewired…" |
| 50 | FRONT (6.1 s) | "…because self-trust only becomes real after we fail and recover." |
| 51 | SIDE | "That's where we go next." |
| 52 | VO (circle map) | "The important skill of failing without becoming a failure." |

- Each level of the pyramid is named on a card, and the explanation is on his face.
- The takeaway line is the longest FRONT shot here (shot 50).
- SIDE carries the bridge line (shot 51).

**B. A personal story: getting fired (2:07–2:59, shots 55–70)**

| Shot | Angle | Words |
|---|---|---|
| 55 | FRONT | "So I was serving…" |
| 56–57 | VO | "…as a chief revenue officer at this tech company in New York City" |
| 58 | SIDE | "and our new product was…" |
| 59 | FRONT | "…not doing well. It was delayed dramatically." |
| 60 | SIDE | "Our customers were very angry. They were leaving. Revenue was tanking" |
| 61 | VO (boardroom) | "and there was a board meeting and after the board meeting," |
| 62 | FRONT | "the CEO called me into the boardroom" |
| 63 | SIDE (1 s) | "and he…" |
| 64 | FRONT (7.9 s) | "…said, you know, we've decided to let you go. I have to ask you to give me the access keys…" |
| 65 | SIDE | "We'll send you our things in boxes later." |
| 66 | VO (elevator) | "Literally he walked me out to the elevator" |
| 67 | FRONT | "and waited there until I left" |
| 68 | SIDE (0.9 s) | "and that was…" |
| 69 | VO (subway) | "…it. And on the train ride home" |
| 70 | FRONT (8.6 s) | "I just kept thinking about how I was gonna tell my wife…" |

- The angle changes on almost every phrase, often in the middle of a sentence ("and he… / said").
- SIDE holds the 1 s connecting bits.
- The key moments (being fired, the train ride home) get the longer FRONT shots.

**C. List item, then takeaway, then close: CARE (8:38–9:03) and the ending (16:40 to end)**

| Shot | Angle | Words |
|---|---|---|
| 181 | VO (CARE card) | "R is reliability." |
| 182 | SIDE | "Just tell the truth, you don't have to sell." |
| 183 | FRONT close-up (13.8 s, bullets beside him) | "Tell them what you believe in. Tell them why you believe in it. Tell them what your product cannot do… So trust takes years to build and seconds to destroy." |
| 184 | VO (card) | "And finally E for emotion." |
| 185 | FRONT | "Make them feel the future version of themselves." |
| … | | |
| 318 | VO (chickens) | "…like restless chickens running around in your barn." |
| 319 | SIDE | "You have to constantly keep chasing them." |
| 320 | FRONT | "Otherwise, they'll run away from you." |
| 321–323 | SIDE / FRONT / SIDE | "So the most… important meta skill… is learning how to learn these skills." |
| 329 | FRONT (8.1 s) | "…And I see this as a great gift…" |
| 330 | VO (coffee) | "Empty your cup once again so a fresh brew can…" |
| 331 | FRONT (39.3 s) | "…fill it. You know, I always remember a lesson my teacher taught me… Some things cannot be taught. They must be remembered…" (to the end) |

- The list item is on a card, the aside on SIDE, and the takeaway on a long FRONT close-up.
- The joke (chickens) sets up on b-roll and lands on SIDE and FRONT.
- The video ends on one unbroken FRONT take.

---

### Caveats
- **Joins in the clean cut:** at 0:47.5, 5:54, 10:26 and 16:07, two separate pieces of the source were joined. Each join counts as a cut, which can add an angle change that wasn't in his edit.
- **Missing footage:** the recording never captured the stretch between the end of the intro and "What gets built is your self-trust", so that part can't be measured.
- **Content tags are mine:** the categories (story, joke and so on) were tagged by reading the transcript. The phrase lists are in `tools/categories.py`.

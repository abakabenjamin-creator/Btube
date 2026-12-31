# Monk 2: how he talks (measured from the reference video)

> **Reference only (owner, 2026-12-31): the old voice delivery stays on every DNA**, Main Monk, Monk 2 and Merge Monk alike: `VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md`, normal speed, no slow-down. Nothing in this file is applied to the voice. The 85 % slow-down from the audio test (`monk2/audio_test/`) is not used.

This is the delivery reference for the **Monk 2** DNA, the partner to `monk1/MONK1_DELIVERY.md` for Main Monk. The editing style is in `monk2/MONK2_DNA.md` §5, and the delivery by angle in §4.

**How it was measured:**
- **Words:** faster-whisper word timings over all 2,670 words of the creator's content (1,165 s), with the YouTube ads cut out.
- **Pitch and loudness:** tracked per word with librosa.

**Limits:**
- The source is a screen recording (mono, 128 kbps) with a music bed under parts of it, so pitch figures are approximate.
- Like Monk 1, it is edited with jump cuts, so some breaths are already removed. The long pauses that remain were kept on purpose.

## Pace
- **138 words/min overall, 166 while actually speaking** (3.8 syllables/sec). That is calmer than Monk 1 (156 / 175).
- **Pace by chapter (wpm):**

  | Chapter | wpm | Note |
  |---|---|---|
  | Hook | 138 | |
  | 1 | 138 | |
  | 2 | 150 | |
  | 3 | 152 | |
  | 4 | 129 | parable |
  | 5 | 143 | |
  | 6 | 124 | heavy story |
  | 7 | 158 | |
  | 8 | 108 | the ending |

  He gets **slower as the video gets more personal**. The last chapter is about 30 % slower than the middle.
- **Fastest lines (6.5–7 syl/s):** quoted dialogue, quick asides and set-ups ("Margins will be a third lower." / "See the difference?" / "Every evening I would look at the clock.").
- **Slowest lines (1.9–2.5 syl/s, about half speed):** the lines that land a story or a lesson:
  - "His servant digs him a grave, six feet land."
  - "It's about our deep wounds and forgiveness."
  - "And the wise man says, neither."
  - "We never talked a lot."
  - "Roughly 70% of what we learn disappears within 24 hours."
  - "Because money has two scoreboards and most people watched the wrong one."
  - "Thank you, and I love you."

## Pauses
- **Frequent and a little longer than Monk 1:** about 18 per minute. Median 0.50 s; 75 % are under 0.70 s and 90 % under 0.97 s.
- After a comma: median 0.36 s. After a sentence: median 0.52 s.
- **Long pauses (1.4–10 s) only after a story's punchline, a reveal or an emotional line.** About 35 pauses over 1 s in 19 minutes, and **11 of them in the last chapter**:
  - after "I'm so proud of you." → 9.8 s (the longest pause, the emotional peak);
  - after "So spend your money upgrading those." → 2.6 s (end of a chapter, before "Okay, the next one is a bit heavy");
  - after "Create the moment that becomes a story." → 2.3 s;
  - after "…that's all you're going to remember later." → 2.2 s;
  - after "…build a life that matters to you." → 1.8 s, then "Thank you, and I love you.";
  - after "Done." → 1.5 s, then "See the difference?";
  - after "…he collapses and he dies." → 1.5 s, and after "That's all he needed." → 1.4 s.
- **The pattern:** short pauses keep the flow; a long pause follows a story's end, a chapter's last line or the emotional peak. The ending is built pause by pause.

## Emphasis (pitch and loudness)
- **Voice range:** about 80–160 Hz, one octave (12 semitones), around 108 Hz. That is similar to Monk 1's range, but used more evenly.
- **Strong stresses are rare:** only about 1 in 6 sentences has a word that jumps 5 or more semitones and 3 dB or more above its neighbours (Monk 1 hits a word almost every key line). He stays calm and lets **slowing down and pausing** do most of the emphasis.
- **When he does stress a word,** it is the payoff noun or number, or a "now / first / best / key" pointer:
  - "the **quality** of our relationships" (+10 st, +14 dB, the loudest stress in the video);
  - "satisfied in their relationships at **50**";
  - "But **now**, your life skills.";
  - "The **best** skills don't pay you once.";
  - "And the **key** principle here is this.";
  - "He runs **feverishly**.";
  - "You just can't see around the **corner** yet."

## Sentence shape
- **Median sentence 9 words; 32 % are 6 words or fewer.** Short punch lines follow longer set-ups ("Done." / "Neither." / "Go find it." / "That's all he needed.").
- **51 % of sentences end falling** (about 4 semitones down): certain and settled. 21 % rise, mostly the questions.
- **Questions:** about 1 sentence in 14, used to open an idea ("What's enough?" / "What matters more in life, the journey or the destination?").
- **Repetition for feeling:** "congratulations, congratulations, congratulations".
- **Parallel pairs:** "What will this decision get me? … make me?"
- **Story voice:** past tense, exact details (a time, a place, an object), and quoted speech delivered faster, like acting it out.
- **Warmth:** self-deprecating asides, soft laughs, and closing on "I love you".

## Compared with Monk 1
| | Monk 1 | Monk 2 |
|---|---|---|
| Pace overall / speaking | 156 / 175 wpm | **138 / 166 wpm** |
| Pauses | about 13/min, 0.3–0.4 s | **about 18/min, about 0.5 s** |
| Long pauses | 0.8–2.6 s, only in the close | **1.4–10 s, after stories, chapters and the peak** |
| Emphasis | strong pitch jumps (8–13 st) on one pointer word per key line | **few jumps (about 1 in 6 sentences); slows down instead** |
| Tone | brisk teacher | **calm mentor, gets slower and more personal** |

## Applying it to the avatar voice (Monk 2 DNA)
**`VOICE_DEFAULTS.md` still rules:**
- Real Acent#1 voice, expressiveness 0.5, **no tags**.
- Pauses are added in the edit: comma about 0.25 s, sentence 0.5 s, paragraph 1.0 s.
- "No extra beats before lesson lines or the closing."

What Monk 2 changes inside those rules:
1. **Pace comes from the script, not the settings.** Write shorter sentences and more full stops in the story landings, the heavy chapter and the ending. A full stop gets 0.5 s, so the delivery naturally slows. Aim for a finished cut of about 135–145 wpm.
2. **Emphasis by position:** put the payoff word last in its sentence, and make the landing line its own short sentence ("That's all he needed."). The voice falls on it naturally at 0.5 expressiveness, with no tags.
3. **Paragraph breaks** (1.0 s) after a story's punchline, a chapter's last line and the emotional peak. That is Monk 2's long-pause pattern, kept within the default pause table.
4. **Quoted dialogue** as its own short sentences inside the story, so it reads quicker and livelier.
5. **The longer Monk 2 silences** (1.5–10 s after the big lines) are *not* used, because `VOICE_DEFAULTS.md` says no extra beats. They need the owner's OK before any video uses them. If approved, they go in the edit (voice silent, picture held, music swelling), never as voice settings.

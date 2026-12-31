# Btube

- For any avatar video or voiceover, follow `VOICE_DEFAULTS.md` (voice, expressiveness 0.5, no tags, HeyGen-guideline pauses, clean-up).
- Default visual style (Main Monk): `monk1/MAIN_MONK_DNA.md`. Delivery reference: `monk1/MONK1_DELIVERY.md`.
- Three editing DNAs; the owner picks one per video (default **Main Monk** when none is named). Each has editing + script files; **voice delivery is the same old delivery on all three** (`VOICE_DEFAULTS.md` + `monk1/MONK1_DELIVERY.md`, normal speed, no slow-down):
  - **Main Monk**: `monk1/MAIN_MONK_DNA.md`, `monk1/MONK1_DELIVERY.md`, `prompts/SCRIPT_PROMPT.md`
  - **Monk 2**: `monk2/MONK2_DNA.md`, `prompts/SCRIPT_PROMPT_MONK2.md` (`monk2/MONK2_DELIVERY.md` = reference only)
  - **Merge Monk**: `mergemonk/MERGE_MONK_DNA.md`, `prompts/SCRIPT_PROMPT_MERGE_MONK.md`
  All three use only the brand colours (red #D3161C, gold #FFD21F with black text, green #0B7A3B, black, white), follow `VOICE_DEFAULTS.md` (no extra beats beyond its pause table unless the owner OKs it) and keep the locked channel items below.
- To make a video from a script (or any stage of it), use the `btube-video` skill in `.claude/skills/btube-video/` (template project: `first100k/`).
- Avatar renders: render the side-view script alone on side and the front-view script alone on front; never the full script on an angle. Front (look 76) gets only FRONT/close-up lines, side (look 77) only SIDE lines, each from its own cut audio (`build/angle_cut.py`, `angle_expand.py`). VO lines are never rendered. If the owner says not to render, render nothing until told.
- Same script: never make new HeyGen renders. Re-edit from the existing `renders/*.mp4` (look, colour, cut, graphics, music are all local). Only new or reworded lines may be rendered, only on the angle that uses them.
- Editing DNA is locked to "The First $100,000" (`first100k/`): presenter look4 (Main Monk skin smoothness + True wisdom room/skin colour), its graphics, b-roll, music and mix, the original small Subscribe pill top-right (unchanged), an 8 s "Subscribe or Follow / @Abakasika" end card, subscribe + bell prompt ~2 min in, a disclaimer near the start, TV censor beep only in videos whose script has curse words (none otherwise). Match `first100k/out/First100K_1080p_upload.mp4` unless the owner asks for a change.
- Before sending any video: inspect the whole finished file frame by frame (1 frame/s with the spoken words, `build/qa_sheets.py`): word-for-word sync of every card element, b-roll matching the story being told at that moment, and any visual bug. Fix everything, re-check the fixed frames, then send.

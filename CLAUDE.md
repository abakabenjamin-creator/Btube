# Btube

- For any avatar video or voiceover, follow `VOICE_DEFAULTS.md` (voice, expressiveness 0.5, no tags, HeyGen-guideline pauses, clean-up).
- Visual style: `monk1/MAIN_MONK_DNA.md`. Delivery reference: `monk1/MONK1_DELIVERY.md`.
- To make a video from a script (or any stage of it), use the `btube-video` skill in `.claude/skills/btube-video/` (template project: `car/`).
- Avatar renders: never render the full script on an angle. Front (look 76) gets only FRONT/close-up lines, side (look 77) only SIDE lines, each from its own cut audio (`build/angle_cut.py`, `angle_expand.py`). VO lines are never rendered. If the owner says not to render, render nothing until told.
- Same script: never make new HeyGen renders. Re-edit from the existing `renders/*.mp4` (look, colour, cut, graphics, music are all local). Only new or reworded lines may be rendered, only on the angle that uses them.

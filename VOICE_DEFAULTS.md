# Default voice settings for avatar videos

Use these every time an avatar video or voiceover is made for this channel, unless the request says otherwise.

## Voice
- Voice: **Real Acent#1** (HeyGen instant clone), voice_id `da717a882e2e40a7a6d0010f69cc8d37`
- Engine: HeyGen Voice (`heygen_voice`, model `heygen-voice-1`)
- Expressiveness: **0.5** (natural, not exaggerated)
- Speed: **1.0** (never stretch or speed up the voice in the edit)
- Pitch / inflection: unchanged (0 / 1.0)
- Audio tags: **none** (no emotion tags, no [pause], no [slowly])
- Script: the user's exact words, split into parts of 5,000 characters or fewer, at paragraph breaks

## Pauses (HeyGen professional-voice guideline, 0.5 s break unit), added in the edit
- Comma: about 0.25 s
- End of sentence: 0.5 s (one break)
- New paragraph / where the listener would answer: 1.0 s (two breaks)
- Mid-phrase gaps: kept, max 0.15 s
- No extra beats before lesson lines or the closing

## Clean-up
- HeyGen word timestamps run early: shift starts +0.10 s and ends +0.17 s, then find cut points from the audio energy (step over dips shorter than 0.1 s so word endings like "-ch", "-ng" are kept)
- Fill pauses with seamless room tone (shaped noise, no spliced slices), 20 ms crossfades at every join
- Repair sample-level clicks; high-pass 70 Hz, light denoise (afftdn nr=6), gentle de-ess, loudnorm -16 LUFS / -1.5 dBTP, 48 kHz
- Verify: click scan = 0 and a transcript check against the script
- Reference build: `catchup/real1b/build.py`

## Making the avatar video
- Lip-sync the finished, edited audio (upload it and pass `audioAssetId`), so the pauses and clean-up are kept.
  A script sent straight to the avatar cannot get these pauses (instant voices don't take break tags).
- If a script is sent to the avatar instead: `voiceSettings.engine_settings = {engine_type: heygen_voice, model: heygen-voice-1, expressiveness: 0.5}`, speed 1.0.
- Confirm the avatar look and the credit cost before rendering.

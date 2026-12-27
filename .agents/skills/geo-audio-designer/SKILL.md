---
name: geo-audio-designer
description: Audio mastering for Channel 2 geopolitics explainers (-14.0 LUFS / <= -1.0 dBTP, clear voice-first BGM ducking, crisp layered SFX from audio_library/ plus on-the-go royalty-free BGM fetch if missing).
---
# Geo Audio Designer (Channel 2)

Uses `mix_audio.py` and `index_library.py` in `.agents/skills/geo-audio-designer/scripts/`.
- Voiceover anchor: `0 dB` (single-pass natural conversational `Elio` `hi-IN` narration; never stitch multi-voice chunks)
- BGM bed under speech: **`-20.0 dB`** (range `-19.0` to `-22.0 dB`; `open_db: -14.5 dB`; **`-4.0 dB`** vocal-presence dip at `2200 Hz`), brief `0.4s` drops before key receipts/punchlines. Music must stay subtle and never compete with the voiceover.
- **Local-First + On-The-Go BGM:** Always pull from `audio_library/` (`audio_library/manifest.json`) first (skip comedy/meme SFX like `failhorn`, `metal-clang-meme`, laughs, screams on serious or casualty/injury stories — set `"gear": 4` in `audio_plan.json` `meta` to hard-block them in `mix_audio.py`). If a video needs a specific mood/regional bed not in `audio_library/`, fetch a verified royalty-free track on the go into `audio_library/music/` and log its source/license in `audio_library/licenses/`.
- **3-Layer Motion SFX:** Pair major transitions/reveals with low sub-hit + clean air whoosh + crisp tick/paper swipe locked to `words.json` via `tools/anchor_words.py`.
- Master output: **`-14.0 ± 0.5 LUFS`**, true peak **`<= -1.0 dBTP`** (use `loudnorm TP=-1.5` ceiling).
- Verify local tracks exist: `python .agents/skills/geo-audio-designer/scripts/mix_audio.py --check-assets`
- **Frame-0 Audio Punch:** Start BGM immediately (`in_fade: 0.0-0.05s`) paired with a crisp impact SFX synced to the `0.00-0.50s` cold-open hit.
- **Mandatory Silence Drops (`silence_drops`):** Include **1-2 hard `silence_drops` (`0.3-0.8s`)** cutting BGM/ambience cleanly right before the midpoint twist or final punchline.
- **Dynamic Mood-Matched BGM Switching:** Switch BGM tracks with a `0.30-0.40s` crossfade (or right after a `silence_drops` beat) when the act pivots (**1-2 tracks Shorts, 4-6 tracks Long-Form**).

# Channel 2 JSON Schemas (`docs/SCHEMAS.md`)

Canonical JSON structures consumed across the streamlined Channel 2 geopolitics explainer pipeline. All rules defer to `GEMINI.md`, `voice_style.md`, and `visual_style.md`.

---

## 1. `projects/<slug>/words.json` (Whisper + Script-Aligned Word Timestamps)

Produced by `tools/run_whisper.py` -> `engine/animlib.py align-words`:

```json
{
  "language": "hi",
  "text": "India paid $41B extra.",
  "words": [
    {"word": "India", "start": 0.10, "end": 0.40, "speaker": "host"},
    {"word": "paid", "start": 0.40, "end": 0.70, "speaker": "host"},
    {"word": "$41B", "start": 0.70, "end": 1.38, "speaker": "host"},
    {"word": "extra.", "start": 1.40, "end": 1.80, "speaker": "host"}
  ]
}
```

---

## 2. `projects/<slug>/geo_blueprint.json` (Main Renderer Input)

Consumed by `tools/anchor_words.py --strict` -> `engine/render_geo.py`.
Supported `scenes[].type` values: `"image"`, `"map"`, `"article"`, `"split"`, `"continuous"`.
(**`"clip"`, `"ai_loop"`, and `"cutout"` are hard-banned / removed.**)

```json
{
  "meta": {
    "size": [1920, 1080],
    "fps": 30,
    "runtime_s": 10.0
  },
  "scenes": [
    {
      "id": "s01",
      "at_word": "India",
      "end_word": "extra",
      "type": "map",
      "headline": "HORMUZ CHOKEPOINT",
      "bbox_start": [35, 5, 105, 45],
      "bbox_end": [50, 8, 95, 38],
      "highlights": {"IND": "#F59E0B", "IRN": "#EF4444"},
      "routes": [{"waypoints": [[56.3, 26.6], [66.0, 22.0], [72.8, 19.0]], "color": "#2563EB", "label": "CRUDE LANE"}],
      "pins": [{"lon": 56.3, "lat": 26.6, "label": "Hormuz"}],
      "transition_out": {"type": "blur_cut", "dur": 0.20}
    },
    {
      "id": "s02",
      "start": 2.5,
      "end": 6.0,
      "type": "image",
      "camera_angle": "eye_level",
      "plate": "projects/<slug>/plates/01_hormuz_tanker.png",
      "plate_blur": 0,
      "camera": {
        "keys": [
          {"t": 0.0, "zoom": 1.0, "pan": [0.5, 0.5]},
          {"t": 2.8, "zoom": 1.32, "pan": [0.52, 0.46], "ease": "ease_in_out_cubic"}
        ],
        "handheld": false
      },
      "stat_card": {"value": "+$41B", "label": "IMPORT BILL", "anchor": "top-right"},
      "fx": [
        {"kind": "pointer_label", "text": "BACKUP ROUTE", "label_pos": [0.60, 0.25], "target_pos": [0.46, 0.48], "start": 0.4, "end": 2.6}
      ],
      "transition_out": {"type": "whip_pan", "dur": 0.18}
    },
    {
      "id": "s03",
      "start": 6.0,
      "end": 8.0,
      "type": "article",
      "source": "Reuters",
      "date": "Dec 20, 2026",
      "screenshot_path": "projects/<slug>/articles/reuters_shipping.png",
      "highlight_box": [0.12, 0.34, 0.78, 0.42],
      "transition_out": {"type": "paper_rip", "dur": 0.22}
    },
    {
      "id": "s04",
      "start": 8.0,
      "end": 10.0,
      "type": "continuous",
      "clip_path": "projects/<slug>/inserts/rewind_1987.mp4"
    }
  ],
  "subtitles": []
}
```

### Key Guardrails Enforced by `render_geo.py --validate-only`
- `meta.size`: even integers `>= 160x120`; `meta.fps`: `1..60`.
- `style`: optional `"default"` (default) or `"ink"`.
- **Hard Anti-Repetition & Blank-Grid Caps:** Max 2 uses per plate in Shorts (`<= 65s`), max 3 per plate in long-form (`> 65s`) — **including `split.left/right.plate`**; zero back-to-back duplicate `(plate, camera_angle)`; max 1 plate-less `image` scene per episode (`>= 4` scenes).
- **Mandatory `2.0s` / `4.0s` / `6.0s` Pacing:** Static `image`/`split` scenes `> 2.0s` without active motion are rejected; any `image`/`split` scene `> 4.0s` is rejected; `map`/`article` scenes `> 6.0s` are rejected.
- **Hard `<= 20.0s` Total Article Cap & Real Screenshots:** Total combined `type: "article"` duration MUST be `<= 20.0s`. Every `type: "article"` scene requires a real Playwright `screenshot_path`; CLI `--validate-only` verifies referenced files exist on disk.
- `stat_card.anchor`: strictly `"top-right"` or `"bottom-right"` (never center); rendered in screen space AFTER camera crop.
- `transition_out.type`: `cut`, `crossfade`, `blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`.

---

## 3. `continuous_spec.json` (HyperFrames/GSAP Insert Renderer)

Consumed by `engine/render_continuous.py`.
Supported templates (`TEMPLATES`): `red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`, `quote_vs_calendar`.

---

## 4. `projects/<slug>/audio_plan.json` (Master Audio Mix Plan)

Consumed by `.agents/skills/geo-audio-designer/scripts/mix_audio.py` (hard-blocks comedy/meme SFX on serious or casualty/injury episodes when `meta.gear == 4` — legacy schema key kept for `mix_audio.py` compatibility):

```json
{
  "meta": {"vo_path": "projects/<slug>/voiceover.wav", "format": "B", "gear": 2, "runtime_s": 480.0, "tail_s": 0.4},
  "music": [
    {"file": "audio_library/music/educational-presentation-music.mp3", "start": 0.0, "end": 480.0, "bed_db": -20.0, "open_db": -14.5, "eq_dip_db": -4.0, "duck": true}
  ],
  "ambience": [],
  "sfx": [
    {"file": "audio_library/whooshes/fast-swoosh.mp3", "t": 2.15, "gain_db": -8.0, "align": "peak"}
  ],
  "silence_drops": [
    {"start": 42.10, "end": 42.50}
  ]
}
```

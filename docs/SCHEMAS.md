# Channel 2 JSON Schemas (`docs/SCHEMAS.md`)

Canonical JSON structures produced and consumed across the Channel 2 Colored 2D Ink Explainer pipeline. All rules and thresholds defer to `GEMINI.md`, `voice_style.md`, and `visual_style.md`.

---

## 1. Cast Manifests (`cast/narrator/cast_manifest.json` & `projects/<slug>/cast/cast_manifest.json`)

- **Permanent Recurring Narrator:** `cast/narrator/cast_manifest.json` (reused in every video, poses in `cast/narrator/ink/<pose>.png`).
- **Per-Video Dynamic Cast:** `projects/<slug>/cast/cast_manifest.json` (episode-specific characters in `projects/<slug>/cast/<leader>/ink/<pose>.png`).

```json
{
  "leaders": {
    "envoy_a": {
      "display_name": "Indian Trade Envoy",
      "outfit_lock": "charcoal Nehru jacket over crisp white kurta",
      "appearance_lock": "colored 2D ink explainer style, bold #111111 outlines, short salt-and-pepper hair, thin glasses"
    }
  }
}
```

---

## 2. `projects/<slug>/words.json` (Whisper + Script-Aligned Word Timestamps)

Produced by `tools/run_whisper.py` -> `engine/animlib.py align-words`:

```json
{
  "language": "en",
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

## 3. `projects/<slug>/geo_blueprint.json` (Main Renderer Input)

Consumed by `tools/anchor_words.py` -> `engine/render_geo.py`.
Supported `scenes[].type` values: `"map"`, `"article"`, `"cutout"`, `"split"`, `"continuous"`, `"ai_loop"`.
(**`"clip"` is hard-banned.**)

```json
{
  "meta": {
    "size": [1920, 1080],
    "fps": 30,
    "runtime_s": 10.0,
    "cast_dir": "projects/<slug>/cast"
  },
  "scenes": [
    {
      "id": "s01",
      "at_word": "India",
      "end_word": "extra",
      "type": "map",
      "style": "ink",
      "headline": "HORMUZ CHOKEPOINT",
      "bbox_start": [35, 5, 105, 45],
      "bbox_end": [50, 8, 95, 38],
      "highlights": {"IND": "#F59E0B", "IRN": "#EF4444"},
      "routes": [{"from": [77.2, 28.6], "to": [56.3, 26.6], "color": "#2563EB"}],
      "pins": [{"lon": 56.3, "lat": 26.6, "label": "Hormuz"}],
      "transition_out": {"type": "blur_cut", "dur": 0.20}
    },
    {
      "id": "s02",
      "start": 2.5,
      "end": 6.0,
      "type": "cutout",
      "style": "ink",
      "camera_angle": "eye_level",
      "plate": "projects/<slug>/plates/port_ink.png",
      "plate_blur": "auto",
      "camera": {
        "keys": [
          {"t": 0.0, "zoom": 1.0, "pan": [0.5, 0.5]},
          {"t": 2.8, "zoom": 1.45, "focus_target": "narrator:head", "ease": "ease_in_out_cubic"}
        ],
        "handheld": false
      },
      "actors": [
        {
          "id": "narrator",
          "leader": "narrator",
          "x": 0.30,
          "y": 0.96,
          "height_frac": 0.74,
          "enter": "slide_left",
          "shadow": true,
          "pose_cycle": {"poses": ["explaining", "pointing", "smirk"], "interval_s": 0.50}
        }
      ],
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
      "style": "ink",
      "source": "Reuters",
      "date": "Dec 20, 2026",
      "headline": "Shipping Risk Premiums Surge",
      "body": "Refiners paid $41B in extra transit and insurance costs.",
      "highlight": "$41B in extra transit",
      "transition_out": {"type": "paper_rip", "dur": 0.22}
    },
    {
      "id": "s04",
      "start": 8.0,
      "end": 10.0,
      "type": "continuous",
      "style": "style3",
      "clip_path": "projects/<slug>/inserts/rewind_1987.mp4"
    }
  ],
  "subtitles": []
}
```

### Key Guardrails Enforced by `render_geo.py --validate-only`
- `meta.size`: even integers `>= 160x120`; `meta.fps`: `1..60`.
- `style`: `"ink"` (default), `"style1"`, or `"style3"`; zero `style1`/`style3` mixing inside the same frame.
- **Mandatory `2.0s` / `4.0s` Pacing:** Static `cutout`/`split` scenes `> 2.0s` without active motion (`camera.keys`, `pose_cycle`/`poses`, `path_move`, `fx`, `stat_card`, or `living_plate`) are rejected; any `cutout`/`split` scene `> 4.0s` is rejected unless explicitly flagged.
- `stat_card.anchor`: strictly `"top-right"` or `"bottom-right"` (never center).
- `transition_out.type`: `cut`, `crossfade`, `blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`.
- `ai_loop`: requires `clip_path` pointing to a targeted `3s` `360p` `1 take` `Omni 1.2 Flash` loop (zero living-leader deepfakes).

---

## 4. `continuous_spec.json` (HyperFrames/GSAP Insert Renderer)

Consumed by `engine/render_continuous.py`.
Supported templates (`TEMPLATES`): `red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`, `cameo_bubble`, `quote_vs_calendar`.

---

## 5. `projects/<slug>/audio_plan.json` (Master Audio Mix Plan)

Consumed by `.agents/skills/geo-audio-designer/scripts/mix_audio.py`:

```json
{
  "meta": {"vo_path": "projects/<slug>/voiceover.wav", "format": "B", "runtime_s": 480.0, "tail_s": 0.4},
  "music": [
    {"file": "audio_library/music/educational-presentation-music.mp3", "start": 0.0, "end": 480.0, "bed_db": -11.5, "open_db": -8.0, "eq_dip_db": -2.8, "duck": true}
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

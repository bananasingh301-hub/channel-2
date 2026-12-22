# Channel 2 JSON Schemas (`docs/SCHEMAS.md`)

Canonical JSON structures produced and consumed across the Channel 2 Colored 2D Ink Explainer pipeline. All rules and thresholds defer to `GEMINI.md`, `voice_style.md`, and `visual_style.md`.

---

## 1. Cast Manifests (`cast/narrator/cast_manifest.json` & `projects/<slug>/cast/cast_manifest.json`)

- **Permanent Recurring Narrator:** `cast/narrator/cast_manifest.json` (reused in every video; **60-pose library** = 20 base poses × 3 pixel-locked states `base`, `<pose>_talk`, `<pose>_blink` in `cast/narrator/ink/<pose>.png`).
- **Per-Video Dynamic Cast:** `projects/<slug>/cast/cast_manifest.json` (episode-specific characters in `projects/<slug>/cast/<leader>/ink/<pose>.png`).

```json
{
  "leaders": {
    "envoy_a": {
      "display_name": "Indian Trade Envoy",
      "outfit_lock": "charcoal Nehru jacket over crisp white kurta",
      "appearance_lock": "colored 2D ink explainer style, bold black ink outlines, short salt-and-pepper hair, thin glasses"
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

Consumed by `tools/anchor_words.py --strict` -> `engine/render_geo.py`.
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
      "routes": [{"waypoints": [[56.3, 26.6], [66.0, 22.0], [72.8, 19.0]], "color": "#2563EB", "label": "CRUDE LANE"}],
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
          "pose": "explaining",
          "talk_pose": "explaining_talk",
          "blink_pose": "explaining_blink",
          "blink_interval_s": 3.2,
          "lip_sync": true,
          "lip_open_s": 0.22,
          "lip_gap_s": 0.28,
          "pose_settle_gap_s": 0.25,
          "torso_emphasis": true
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
      "screenshot_path": "projects/<slug>/articles/reuters_shipping.png",
      "highlight_box": [0.12, 0.34, 0.78, 0.42],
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

### Lightweight Acting Fields on `scenes[].actors[]` (All Optional, Strict Same-Stance)
- `lip_sync`: `true` (default for `leader: "narrator"` when `subtitles[]` exist) — locks open-mouth swaps strictly to active Whisper words matching `speaker` (default `"host"` for narrator).
- `speaking_windows`: `[[t0, t1], ...]` — explicit local scene-second windows for lip-sync (overrides subtitle auto-sync).
- `lip_open_s` (default `0.22`), `lip_gap_s` (default `0.28`), `pose_settle_gap_s` (default `0.25`) — spaced conversational rhythm with a clean closed-mouth gap between flaps and after pose swaps.
- `talk_pose` / `blink_pose`: **MUST match the exact same body stance** (e.g., `explaining` -> `explaining_talk` / `explaining_blink`). Auto-checks `<cur_pose>_talk` and `<cur_pose>_blink` ONLY (zero cross-stance fallback; falls back cleanly to `<cur_pose>` if PNG doesn't exist).
- `blink_times`: `[1.4, 3.6]` or `blink_interval_s`: `3.2` (`blink_dur: 0.12s`).
- `torso_emphasis`: `true` (default) — subtle `1.5%` feet-locked vertical emphasis pulse on active spoken word beats.

### Optional Creative Intent Fields on `scenes[]` (Soft Guidance Only, NOT Validator-Blocked)
- `hero_subject`: brief note naming who/what owns the frame (`"truck_driver"`, `"benapole_gate"`, `"hormuz_map"`, `"isro_article"`).
- `intro_beat`: `true` on a key character's first appearance.
- `reaction_note`: optional beat intent (`"skeptical -> shocked on 'wait what?'"`) matched to the episode Gear (skip goofy reactions on Gear 4).

### Key Guardrails Enforced by `render_geo.py --validate-only`
- `meta.size`: even integers `>= 160x120`; `meta.fps`: `1..60`.
- `style`: `"ink"` (default), `"style1"`, or `"style3"`; zero `style1`/`style3` mixing inside the same frame. *(Use `"style3"` on plate-only / map / article / connector beats unless matching `style3` actor cutouts exist.)*
- **Compulsory `<= 20%` Narrator Cap:** On `>= 5` scenes, `leader: "narrator"` may appear in at most `floor(0.20 * len(scenes))` scenes (including `split` panels).
- **Hard Anti-Repetition & Blank-Grid Caps:** Max 2 uses per plate in Shorts (`<= 65s`), max 3 per plate in long-form (`> 65s`) — **including `split.left/right.plate`**; zero back-to-back duplicate `(plate, camera_angle)`; max 1 blank-grid `cutout` scene without a `plate` per episode (`>= 4` scenes).
- **Mandatory `2.0s` / `4.0s` / `6.0s` Pacing:** Static `cutout`/`split` scenes `> 2.0s` without active motion are rejected; any `cutout`/`split` scene `> 4.0s` is rejected; `map`/`article` scenes `> 6.0s` are rejected.
- **Hard `<= 20.0s` Total Article Cap & Real Screenshots:** Total combined `type: "article"` duration across the entire video MUST be `<= 20.0s`. Every `type: "article"` scene requires a real Playwright `screenshot_path`; CLI `--validate-only` verifies every `plate`, `screenshot_path`, and `clip_path` exists on disk.
- **Mandatory `ai_loop` Floor:** Every episode (`runtime_s >= 30s`) MUST include at least **`1`** `type: "ai_loop"` scene in Shorts (`<= 65s`) and at least **`2`** in long-form (`> 65s`), each pointing to a `3s` `360p` `1 take` `Omni 1.2 Flash` loop `clip_path` (zero living-leader deepfakes).
- `stat_card.anchor`: strictly `"top-right"` or `"bottom-right"` (never center); rendered in screen space AFTER camera crop so zooms never clip right-edge text.
- `transition_out.type`: `cut`, `crossfade`, `blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`.

---

## 4. `continuous_spec.json` (HyperFrames/GSAP Insert Renderer)

Consumed by `engine/render_continuous.py`.
Supported templates (`TEMPLATES`): `red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`, `cameo_bubble`, `quote_vs_calendar`.

---

## 5. `projects/<slug>/audio_plan.json` (Master Audio Mix Plan)

Consumed by `.agents/skills/geo-audio-designer/scripts/mix_audio.py` (hard-blocks comedy/meme SFX when `meta.gear == 4`):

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

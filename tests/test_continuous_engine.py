#!/usr/bin/env python3
"""Tests for Channel 2 modular continuous engine (india_map.py, render_continuous.py, render_geo integration, mix_audio TP)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "geo-audio-designer" / "scripts"))

import india_map  # noqa: E402
import mix_audio  # noqa: E402
import render_continuous  # noqa: E402
import render_geo  # noqa: E402


class TestIndiaMapAndContinuousEngine(unittest.TestCase):
    def test_mix_audio_true_peak_ceiling_safe(self):
        self.assertEqual(mix_audio.TARGET_TP, -1.5)

    def test_india_map_sovereignty_and_svg_bundle(self):
        ver = india_map.verify_india_sovereignty()
        self.assertTrue(ver["ok"], f"Sovereignty check failed: {ver}")
        self.assertEqual(ver["checked"], 9)
        self.assertEqual(ver["missing"], [])

        bundle = india_map.build_map_svg_bundle(
            [30, 0, 98, 40],
            width=1280,
            height=720,
            highlights={"IND": "#f59e0b", "IRN": "#ef4444"},
            routes=[{"from": [56.3, 26.6], "to": [69.8, 22.5], "color": "#ffe619", "id": "r1"}],
            pins=[{"lon": 56.3, "lat": 26.6, "label": "Hormuz"}, {"lon": 77.2, "lat": 28.6, "label": "New Delhi"}],
            style="style3",
        )
        self.assertIn('data-iso="IND"', bundle["svg"])
        self.assertIn('id="r1"', bundle["svg"])
        self.assertIn("HORMUZ", bundle["svg"])
        self.assertIn("NEW DELHI", bundle["svg"])
        self.assertNotIn("feTurbulence", bundle["svg"])
        self.assertNotIn("feGaussianBlur", bundle["svg"])
        self.assertEqual(len(bundle["pins_xy"]), 2)
        self.assertEqual(len(bundle["routes_xy"]), 1)
        self.assertGreater(bundle["ind_xy"][0], 0)
        self.assertGreater(bundle["ind_xy"][1], 0)

    def test_india_map_edge_cases(self):
        # Empty highlights/routes/pins still highlights IND by default
        b = india_map.build_map_svg_bundle([50, 0, 100, 40], width=640, height=360, style="style1")
        self.assertIn('data-iso="IND"', b["svg"])
        self.assertEqual(b["routes_xy"], [])
        self.assertEqual(b["pins_xy"], [])

        with self.assertRaises(ValueError):
            india_map.validate_bbox([90, 10, 50, 30])  # lon1 <= lon0
        with self.assertRaises(ValueError):
            india_map.validate_bbox([10, 40, 50, 10])  # lat1 <= lat0
        with self.assertRaises(ValueError):
            india_map.validate_bbox([0, 0, 200, 10])   # out of bounds
        with self.assertRaises(ValueError):
            india_map.build_map_svg_bundle([50, 0, 100, 40], style="bad_style")

    def test_templates_registry_has_all_7_required(self):
        expected = {
            "red_bar_slit",
            "orb_color_flood",
            "portal_rewind",
            "line_to_route",
            "india_map_camera",
            "cameo_bubble",
            "quote_vs_calendar",
        }
        self.assertEqual(set(render_continuous.TEMPLATES.keys()), expected)
        self.assertNotIn("vox_paper_receipt", render_continuous.TEMPLATES)

    def test_validator_blocks_policy_violations_and_bad_inputs(self):
        bad_cases = [
            ("empty", {}),
            ("lower_third", {"template": "lt-clean-bar", "duration_s": 2.0}),
            ("lower_third_slash", {"template": "lt/lower-third", "duration_s": 2.0}),
            ("leader_clip", {"template": "clip", "duration_s": 2.0}),
            ("leader_audio", {"template": "leader_audio", "duration_s": 2.0}),
            ("unknown", {"template": "magic_spin", "duration_s": 2.0}),
            ("bad_style", {"template": "red_bar_slit", "style": "style9", "duration_s": 2.0}),
            ("style_none", {"template": "red_bar_slit", "style": None, "duration_s": 2.0}),
            ("style_mix", {"template": "red_bar_slit", "style": "style1", "actor_style": "style3", "duration_s": 2.0}),
            ("dropped_vox_receipt", {"template": "vox_paper_receipt", "source": "Reuters", "headline": "X", "duration_s": 2.0}),
            ("center_card_anchor", {"template": "india_map_camera", "card_anchor": "center", "duration_s": 2.0}),
            ("qvc_missing_fields", {"template": "quote_vs_calendar", "quote_source": "Reuters", "duration_s": 2.0}),
            ("gear4_gag", {"template": "cameo_bubble", "gear": 4, "gag": True, "speaker": "skeptic", "text": "Oops!", "duration_s": 2.0}),
            ("gear_str", {"meta": {"gear": "four"}, "template": "cameo_bubble", "speaker": "skeptic", "text": "x", "duration_s": 2.0}),
            ("gear_none", {"meta": {"gear": None}, "template": "cameo_bubble", "speaker": "skeptic", "text": "x", "duration_s": 2.0}),
            ("beat_gear_str", {"template": "cameo_bubble", "gear": "high", "speaker": "skeptic", "text": "x", "duration_s": 2.0}),
            ("deepfake_speaker", {"template": "cameo_bubble", "speaker": "deepfake_pm", "text": "Hi", "duration_s": 2.0}),
            ("real_leader_audio", {"template": "cameo_bubble", "speaker": "real_leader_audio", "text": "Hi", "duration_s": 2.0}),
            ("rewind_same_year", {"template": "portal_rewind", "from_year": 2026, "to_year": 2026, "duration_s": 2.0}),
            ("rewind_none_year", {"template": "portal_rewind", "from_year": None, "to_year": 1990, "duration_s": 2.0}),
            ("odd_size", {"meta": {"size": [641, 360]}, "template": "red_bar_slit", "duration_s": 2.0}),
            ("bool_fps", {"meta": {"fps": True}, "template": "red_bar_slit", "duration_s": 2.0}),
            ("bad_runtime_s", {"meta": {"runtime_s": -5}, "template": "red_bar_slit", "duration_s": 2.0}),
            ("zero_dur", {"template": "red_bar_slit", "duration_s": 0.0}),
            ("dur_str", {"template": "red_bar_slit", "duration_s": "abc"}),
            ("dur_nan", {"template": "red_bar_slit", "duration_s": float("nan")}),
            ("dur_inf", {"template": "red_bar_slit", "duration_s": float("inf")}),
            ("neg_start", {"beats": [{"template": "red_bar_slit", "start": -1.0, "end": 1.0}]}),
            ("bad_pin_lat", {"template": "india_map_camera", "duration_s": 2.0, "pins": [{"lon": 56, "lat": "bad", "label": "X"}]}),
            ("bad_route_nan", {"template": "india_map_camera", "duration_s": 2.0, "routes": [{"from": [float("nan"), 20], "to": [70, 20]}]}),
            ("bad_hud_val", {"template": "india_map_camera", "duration_s": 2.0, "hud": {"value": "forty"}}),
            ("bad_trans_origin", {"template": "orb_color_flood", "duration_s": 2.0, "transition_origin": [100]}),
        ]
        for label, sp in bad_cases:
            errs = render_continuous.validate_spec(sp)
            self.assertTrue(len(errs) > 0, f"Expected validation error for '{label}', got none.")

        with self.assertRaises(ValueError):
            render_continuous.build_html({"template": "red_bar_slit", "duration_s": 1.0}, width=641, height=360)

    def test_sanitization_initials_centroid_and_graticule(self):
        self.assertEqual(render_continuous._speaker_initials("viewer_skeptic"), "VS")
        self.assertEqual(render_continuous._speaker_initials("skeptic"), "SK")
        self.assertEqual(render_continuous._speaker_initials("host"), "HO")

        # Non-finite route coords raise ValueError instead of emitting Mnan SVG
        with self.assertRaises(ValueError):
            india_map.build_map_svg_bundle([50, 0, 90, 30], routes=[{"from": [float("nan"), 20], "to": [70, 20]}])

        # Malicious/spaced route ID is sanitized consistently in SVG and JS
        h, _ = render_continuous.build_html({
            "meta": {"size": [640, 360], "fps": 15, "style": "style3"},
            "template": "india_map_camera",
            "duration_s": 1.5,
            "routes": [{"id": 'a");alert(1);//', "from": [56.3, 26.6], "to": [70.0, 22.5]}],
        })
        self.assertNotIn("alert(1)", h.split("<script>", 1)[1])
        self.assertIn('id="a_alert_1"', h)

        # Tight regional J&K bbox gets adaptive graticule lines & sharp IND centroid
        jk = india_map.build_map_svg_bundle([71, 31, 82, 38], width=1280, height=720, highlights={"IND": "#f59e0b", "CHN": "#ef4444", "PAK": "#3b82f6"})
        self.assertGreaterEqual(jk["svg"].count("<line "), 4)
        self.assertIn('data-iso="IND"', jk["svg"])

    def test_corrupt_cache_recovery_gap_rejection_and_quote_path(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            cache = base / "cache"
            cache.mkdir()
            sp = {"meta": {"size": [320, 180], "fps": 10, "style": "style1"}, "template": "cameo_bubble", "speaker": "viewer_skeptic", "text": "Hi", "duration_s": 0.3}
            ck = render_continuous._cache_key({"spec": sp, "w": 320, "h": 180, "fps": 10, "q": 92})
            corrupt = cache / f"seq_{ck}.mp4"
            corrupt.write_bytes(b"GARBAGE" * 300)
            out = base / "recovered.mp4"
            stats = render_continuous.render_spec(sp, out, cache_dir=cache, use_cache=True, chunked=False)
            self.assertEqual(stats["cache_misses"], 1)
            self.assertEqual(stats["cache_hits"], 0)
            self.assertTrue(render_continuous._is_valid_mp4(out))
            self.assertTrue(render_continuous._is_valid_mp4(corrupt))

            # Single-quote path works in chunked FFmpeg concat
            qdir = base / "india's_clip"
            qdir.mkdir()
            qout = qdir / "out.mp4"
            render_continuous.render_spec(sp, qout, cache_dir=qdir / "cache", use_cache=True, chunked=True)
            self.assertTrue(render_continuous._is_valid_mp4(qout))

            # Non-contiguous gap rejected cleanly in chunked mode
            sp_gap = {
                "meta": {"size": [320, 180], "fps": 10, "style": "style1"},
                "beats": [
                    {"id": "a", "template": "cameo_bubble", "start": 0.0, "end": 0.4, "speaker": "s", "text": "A"},
                    {"id": "b", "template": "cameo_bubble", "start": 1.4, "end": 1.8, "speaker": "s", "text": "B"},
                ],
            }
            with self.assertRaises(ValueError):
                render_continuous.render_spec(sp_gap, base / "gap.mp4", cache_dir=None, use_cache=False, chunked=True)

    def test_mix_audio_real_loudnorm_stays_below_ceiling(self):
        import numpy as np
        import soundfile as sf

        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            sr = 48000
            t = np.linspace(0, 3.0, sr * 3, endpoint=False)
            env = 0.5 + 0.5 * np.sin(2 * np.pi * 2.5 * t)
            vo = (0.45 * np.sin(2 * np.pi * 220 * t) * env + 0.25 * np.sin(2 * np.pi * 880 * t) * (np.sin(2 * np.pi * 4 * t) > 0.7)).astype(np.float32)
            vo_path = p / "vo.wav"
            sf.write(vo_path, vo, sr, subtype="PCM_16")
            res = mix_audio.master(str(vo_path), str(p / "master.wav"))
            self.assertGreaterEqual(res["integrated_lufs"], -14.5)
            self.assertLessEqual(res["integrated_lufs"], -13.5)
            self.assertLessEqual(res["true_peak_dbtp"], -1.0)

    def test_build_html_is_offline_and_escapes_user_text(self):
        spec = {
            "meta": {"size": [1280, 720], "fps": 30, "style": "style3"},
            "beats": [
                {
                    "id": "b1", "template": "red_bar_slit", "duration_s": 2.0, "style": "style3",
                    "kicker": "TEST <TAG>", "hero": "HORMUZ & OIL", "strike_text": "CLOSED?", "payoff_text": "OPEN.",
                },
                {
                    "id": "b2", "template": "india_map_camera", "duration_s": 2.5, "style": "style3",
                    "transition": "red_bar_slit", "bbox": [32, 2, 96, 38],
                    "highlights": {"IND": "#f59e0b", "IRN": "#ef4444"},
                    "pins": [{"lon": 56.3, "lat": 26.6, "label": "Hormuz"}],
                    "hud": {"prefix": "+$", "value": 41, "suffix": "B", "label": "A & B"},
                },
                {
                    "id": "b3", "template": "cameo_bubble", "duration_s": 2.0, "style": "style1",
                    "transition": "orb_color_flood", "speaker": "viewer_skeptic", "text": "Wait — <really>?",
                    "variant": "thought", "gear": 2,
                },
                {
                    "id": "b4", "template": "quote_vs_calendar", "duration_s": 2.5, "style": "style1",
                    "transition": "fade",
                    "quote_date": "JAN 2025", "quote_text": "Prices will fall.", "quote_source": "Official Briefing",
                    "reality_date": "DEC 2026", "reality_stat": "+$41B", "reality_text": "Extra import bill paid.",
                    "highlight": "Extra import bill", "verdict": "REVERSED",
                },
            ],
            "subtitles": [
                {"start": 0.1, "end": 1.5, "words": [{"word": "Test", "start": 0.1, "end": 0.8, "speaker": "host"}]},
            ],
        }
        html_doc, runtime_s = render_continuous.build_html(spec)
        self.assertAlmostEqual(runtime_s, 9.0, places=2)
        self.assertNotIn("https://cdn.jsdelivr.net", html_doc)
        self.assertNotIn("fonts.googleapis.com", html_doc)
        self.assertNotIn("<feTurbulence", html_doc)
        self.assertNotIn("<feGaussianBlur", html_doc)
        self.assertIn("gsap-3.14.2.min.js", html_doc)
        self.assertIn("grain_tile.png", html_doc)
        self.assertIn("window.__seekFrame", html_doc)
        self.assertIn("window.__hyperframes", html_doc)
        self.assertIn("TEST &lt;TAG&gt;", html_doc)
        self.assertIn("Wait — &lt;really&gt;?", html_doc)
        self.assertIn('data-iso="IND"', html_doc)

    def test_end_to_end_playwright_render_cache_and_render_geo_integration(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            cache = td / "cache"
            out1 = td / "insert_1.mp4"
            out2 = td / "insert_2.mp4"
            spec = {
                "meta": {"size": [640, 360], "fps": 15, "style": "style1"},
                "beats": [
                    {
                        "id": "cb", "template": "cameo_bubble", "duration_s": 0.6, "style": "style1",
                        "speaker": "viewer_skeptic", "tone": "puzzled", "text": "Wait, who pays?",
                        "variant": "speech", "gear": 2,
                    },
                    {
                        "id": "oc", "template": "orb_color_flood", "duration_s": 0.6, "style": "style1",
                        "kicker": "TEST RECORD", "headline": "Shipping Risk Tax",
                        "body": "Crude jumped +$38B on risk.", "highlight": "Shipping Risk Tax",
                    },
                ],
            }
            # Chunked render pass 1 (cache miss)
            s1 = render_continuous.render_spec(spec, out1, cache_dir=cache, use_cache=True, chunked=True)
            self.assertEqual(s1["cache_misses"], 2)
            self.assertEqual(s1["cache_hits"], 0)
            self.assertTrue(out1.is_file())
            self.assertGreater(out1.stat().st_size, 3000)

            # Verify ffprobe stream metadata
            pr = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height,r_frame_rate", "-of", "json", str(out1)],
                capture_output=True, text=True, check=True,
            )
            info = json.loads(pr.stdout)["streams"][0]
            self.assertEqual(info["codec_name"], "h264")
            self.assertEqual(info["width"], 640)
            self.assertEqual(info["height"], 360)

            # Chunked render pass 2 (100% cache hit!)
            s2 = render_continuous.render_spec(spec, out2, cache_dir=cache, use_cache=True, chunked=True)
            self.assertEqual(s2["cache_hits"], 2)
            self.assertEqual(s2["cache_misses"], 0)

            # Validate + render inside render_geo.py ("type": "continuous")
            bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 1.2},
                "scenes": [
                    {"id": "c1", "start": 0.0, "end": 1.2, "type": "continuous", "style": "style1", "clip_path": str(out1)},
                ],
                "subtitles": [
                    {"start": 0.05, "end": 1.1, "words": [{"word": "WHO", "start": 0.05, "end": 0.5, "speaker": "viewer_skeptic"}, {"word": "PAYS?", "start": 0.5, "end": 1.1, "speaker": "viewer_skeptic"}]},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(bp), [])
            merged = td / "geo_with_continuous.mp4"
            render_geo.render_video(bp, merged)
            self.assertTrue(merged.is_file())
            self.assertGreater(merged.stat().st_size, 3000)

            # Missing continuous clip_path & continuous_spec fails validation
            bad_bp = {"meta": {"size": [640, 360], "fps": 15}, "scenes": [{"id": "c2", "start": 0.0, "end": 1.0, "type": "continuous", "style": "style1"}]}
            self.assertTrue(len(render_geo.validate_blueprint(bad_bp)) > 0)


if __name__ == "__main__":
    unittest.main()

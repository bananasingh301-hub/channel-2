#!/usr/bin/env python3
"""End-to-end smoke tests for Channel 2 Colored 2D Ink Geopolitics Motion Explainer."""
from __future__ import annotations

import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "geo-topic-radar" / "scripts"))

import anchor_words  # noqa: E402
import animlib  # noqa: E402
import article_clip  # noqa: E402
import asset_qc  # noqa: E402
import build_subtitles  # noqa: E402
import cast_manager  # noqa: E402
import competitor_radar  # noqa: E402
import map_engine  # noqa: E402
import news_radar  # noqa: E402
import render_geo  # noqa: E402
import run_whisper  # noqa: E402
import tts_scrub  # noqa: E402


class TestChannel2Pipeline(unittest.TestCase):
    def test_tts_scrub_strips_cues_and_expands_terms(self):
        src = (
            "[STYLE: ink]\n"
            "[MAP: highlight=IND:#F59E0B,USA:#3B82F6]\n"
            "[HOST] India signed a $50B trade deal with the US — boosting exports by 14% under NATO and RBI rules in 1987–2026.\n"
            "[VOICE: foreign_banker — nervous, quick] Wait... do you even have ₹50B?\n"
        )
        out = tts_scrub.scrub_for_tts(src)
        self.assertNotIn("[MAP:", out)
        self.assertNotIn("[STYLE:", out)
        self.assertIn("[HOST]", out)
        self.assertIn("[VOICE: foreign_banker — nervous, quick]", out)
        self.assertIn("50 billion dollars", out)
        self.assertIn("50 billion rupees", out)
        self.assertIn("14 percent", out)
        self.assertIn("U S", out)
        self.assertIn("Nay-toe", out)
        self.assertIn("R B I", out)
        self.assertIn("1987 to 2026", out)

    def test_competitor_radar_velocity_and_cluster(self):
        now = dt.datetime(2026, 12, 20, 4, 0, tzinfo=dt.timezone.utc)
        cfg = {"name": "TestCh", "handle": "@test", "language": "hi-en", "weight": 1.2}
        entries = [
            {"id": "v1", "title": "India USA $50B Trade Deal Signed", "view_count": 500000, "duration": 720, "timestamp": (now - dt.timedelta(hours=5)).timestamp()},
            {"id": "v2", "title": "Minor Bilateral Meeting Summary", "view_count": 50000, "duration": 600, "timestamp": (now - dt.timedelta(hours=10)).timestamp()},
            {"id": "v3", "title": "Weekly Economic Review Episode", "view_count": 60000, "duration": 650, "timestamp": (now - dt.timedelta(hours=12)).timestamp()},
        ]
        scored = competitor_radar.score_channel_entries(cfg, entries, now, covered=[], max_age_hours=48, outlier_mult=1.6)
        v1 = next(x for x in scored if x["video_id"] == "v1")
        self.assertTrue(v1["is_outlier"])
        self.assertGreater(v1["velocity_ratio"], 10.0)

    def test_news_radar_parse_and_2source_verify(self):
        xml_a = b"""<rss><channel><item><title>India US Announce Major Tariff Trade Deal</title><link>https://a.example/1</link><description>Major tariff shift</description></item></channel></rss>"""
        xml_b = b"""<rss><channel><item><title>US and India Reach Major Tariff Trade Deal</title><link>https://b.example/2</link><description>Official announcement</description></item></channel></rss>"""
        items = news_radar.parse_feed_xml(xml_a, "SourceA") + news_radar.parse_feed_xml(xml_b, "SourceB")
        clusters = news_radar.cluster_and_verify(items, min_overlap=3)
        self.assertEqual(len(clusters), 1)
        self.assertTrue(clusters[0]["verified_2_sources"])
        self.assertGreater(clusters[0]["severity_score"], 0)

    def test_cast_manager_permanent_narrator_and_dynamic_per_video_cast(self):
        global_m = cast_manager.load_manifest()
        self.assertIn("narrator", global_m["leaders"])

        # Narrator acting prompts include talk & blink reference locks
        pr_talk = cast_manager.build_flow_prompt("narrator", global_m["leaders"]["narrator"], "ink", "explaining_talk", "white")
        pr_blink = cast_manager.build_flow_prompt("narrator", global_m["leaders"]["narrator"], "ink", "neutral_blink", "white")
        self.assertIn("mouth cleanly open mid-speech", pr_talk)
        self.assertIn("eyes gently closed in a natural blink", pr_blink)

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            cdir = td / "project_slug" / "cast"
            cast_manager.register_leader(
                "envoy_a",
                "Generic Envoy A",
                "navy suit, red tie",
                "short dark hair, round glasses",
                cast_dir=cdir,
            )
            manifest = cast_manager.load_manifest(cast_dir=cdir)
            self.assertIn("narrator", manifest["leaders"])
            self.assertIn("envoy_a", manifest["leaders"])
            pr_ink = cast_manager.build_flow_prompt("envoy_a", manifest["leaders"]["envoy_a"], "ink", "pointing", "white")
            pr3 = cast_manager.build_flow_prompt("envoy_a", manifest["leaders"]["envoy_a"], "style3", "stern", "white")
            self.assertIn("Colored 2D ink explainer", pr_ink)
            self.assertIn("navy suit, red tie", pr_ink)
            self.assertNotEqual(pr_ink, pr3)

            raw = td / "raw.png"
            im = Image.new("RGB", (200, 300), (255, 255, 255))
            d = ImageDraw.Draw(im)
            d.rectangle([70, 50, 130, 260], fill=(30, 60, 120), outline=(0, 0, 0), width=4)
            im.save(raw)
            keyed = cast_manager.import_cutout(raw, "envoy_a", "ink", "neutral", "white", cast_dir=cdir)
            rgba = Image.open(keyed)
            self.assertEqual(rgba.mode, "RGBA")
            self.assertEqual(rgba.getpixel((0, 0))[3], 0)

            # allow_fallback=False returns None for missing acting variants
            self.assertIsNone(cast_manager.resolve_pose_path("envoy_a", "ink", "explaining_talk", cast_dir=cdir, allow_fallback=False))
            self.assertIsNotNone(cast_manager.resolve_pose_path("envoy_a", "ink", "neutral", cast_dir=cdir, allow_fallback=False))

            qc_rep = asset_qc.build_qc_sheets(None, str(td / "project_slug"), str(td / "qc"))
            self.assertEqual(qc_rep["cutouts_count"], 1)
            self.assertTrue(Path(qc_rep["qc_cutouts"]).is_file())

    def test_acting_lip_sync_blink_and_torso_emphasis(self):
        subs = [
            {
                "start": 0.1,
                "end": 1.4,
                "words": [
                    {"word": "INDIA", "start": 0.1, "end": 0.5, "speaker": "host"},
                    {"word": "WAIT", "start": 0.8, "end": 1.3, "speaker": "viewer_skeptic"},
                ],
            }
        ]
        narr = {"leader": "narrator", "pose": "explaining", "blink_times": [1.5]}
        # Narrator mouth opens during host word, closes during pause & cameo word
        sp_on, open_on, _ = render_geo._is_actor_speaking(narr, 0.20, 0.20, subs)
        sp_pause, open_pause, _ = render_geo._is_actor_speaking(narr, 0.65, 0.65, subs)
        sp_cameo, open_cameo, _ = render_geo._is_actor_speaking(narr, 0.95, 0.95, subs)
        self.assertTrue(sp_on and open_on)
        self.assertFalse(sp_pause or open_pause)
        self.assertFalse(sp_cameo or open_cameo)

        # Explicit speaking_windows overrides subtitle sync
        win_act = {"leader": "envoy_a", "speaking_windows": [[0.2, 1.0]]}
        self.assertTrue(render_geo._is_actor_speaking(win_act, 0.25, 0.25, None)[0])
        self.assertFalse(render_geo._is_actor_speaking(win_act, 1.25, 1.25, None)[0])

        # Blink timing (explicit & periodic)
        self.assertTrue(render_geo._is_blinking(narr, 1.55))
        self.assertFalse(render_geo._is_blinking(narr, 0.20))
        auto_b = {"leader": "narrator", "blink_interval_s": 3.0}
        self.assertFalse(render_geo._is_blinking(auto_b, 0.10))
        self.assertTrue(render_geo._is_blinking(auto_b, 1.35))

        # Acting pose resolver swaps to talk/blink PNGs when present, falls back cleanly when absent
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            p_base = td / "base.png"
            p_talk = td / "talk.png"
            p_blink = td / "blink.png"
            for p in (p_base, p_talk, p_blink):
                Image.new("RGBA", (60, 100), (200, 150, 80, 255)).save(p)
            act = {
                "leader": "narrator",
                "pose": "explaining",
                "talk_pose": "explaining_talk",
                "blink_pose": "neutral_blink",
                "pose_paths": {
                    "explaining": str(p_base),
                    "explaining_talk": str(p_talk),
                    "neutral_blink": str(p_blink),
                },
            }
            self.assertEqual(render_geo._resolve_acting_pose_path(act, "explaining", "ink", None, mouth_open=False, blinking=False), p_base)
            self.assertEqual(render_geo._resolve_acting_pose_path(act, "explaining", "ink", None, mouth_open=True, blinking=False), p_talk)
            self.assertEqual(render_geo._resolve_acting_pose_path(act, "explaining", "ink", None, mouth_open=True, blinking=True), p_blink)

    def test_india_map_includes_aksai_chin_and_pok(self):
        countries = map_engine.load_countries(high_res=True)
        ind = next(c for c in countries if "IND" in c["names"])

        def inside_any(lon: float, lat: float, polys) -> bool:
            for ring in polys:
                inside = False
                n = len(ring)
                j = n - 1
                for i in range(n):
                    xi, yi = float(ring[i][0]), float(ring[i][1])
                    xj, yj = float(ring[j][0]), float(ring[j][1])
                    if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi):
                        inside = not inside
                    j = i
                if inside:
                    return True
            return False

        must_be_india = {
            "AksaiChin": (79.0, 35.0),
            "Shaksgam": (76.2, 36.2),
            "Gilgit": (74.3, 35.9),
            "Skardu": (75.6, 35.3),
            "Muzaffarabad": (73.47, 34.37),
            "Mirpur": (73.75, 33.15),
            "Siachen": (77.1, 35.5),
            "Srinagar": (74.8, 34.1),
            "Leh": (77.6, 34.15),
        }
        for place, (lon, lat) in must_be_india.items():
            self.assertTrue(inside_any(lon, lat, ind["polys"]), f"{place} must be inside IND polygon")

    def test_map_article_and_render_geo_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            fr = map_engine.render_map_frame(
                640, 360, [50, -5, 115, 42],
                highlights={"IND": "#F59E0B", "CHN": "#EF4444"},
                routes=[{
                    "waypoints": [[56.3, 26.6], [72.0, 12.0], [95.0, 6.0], [103.8, 1.3]],
                    "color": "#2563EB",
                    "label": "MALACCA LANE",
                }],
                pins=[{"lon": 77.2, "lat": 28.6, "label": "New Delhi"}, {"lon": 103.8, "lat": 1.3, "label": "Singapore"}],
                style="ink", progress=0.8, title="INDO-PACIFIC TEST",
            )
            self.assertEqual(fr.shape, (360, 640, 3))

            art = article_clip.render_article_card(
                640, 360,
                source="Reuters",
                headline="Test Trade Framework Signed",
                body="Officials announced a landmark fifty billion dollar framework covering energy and manufacturing.",
                date_str="Dec 20, 2026",
                highlight_phrase="fifty billion dollar",
                progress=0.85,
                style="style1",
            )
            self.assertEqual(art.shape, (360, 640, 3))

            bad_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 20.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "style1", "plate": "p1.png", "actors": [{"leader": "a", "style": "style3"}]},
                    {"id": "s2", "start": 2.0, "end": 4.5, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "a"}]},
                    {"id": "s3", "start": 4.5, "end": 6.0, "type": "cutout", "style": "ink", "plate": "p1.png", "camera_angle": "OTS", "actors": [{"leader": "a"}]},
                    {"id": "s4", "start": 6.0, "end": 11.0, "type": "cutout", "style": "ink", "actors": [{"leader": "a", "pose_cycle": {"poses": ["a", "b"]}}]},
                    {"id": "s5", "start": 11.0, "end": 13.0, "type": "clip", "style": "style3", "clip_path": "missing.mp4"},
                ],
            }
            errs = render_geo.validate_blueprint(bad_bp)
            self.assertTrue(any("2.0s" in e for e in errs))
            self.assertTrue(any("4.0s" in e for e in errs))
            self.assertTrue(any("disabled" in e.lower() for e in errs))
            self.assertTrue(any("anti-repetition" in e.lower() for e in errs))
            self.assertTrue(any("back-to-back duplicate" in e.lower() for e in errs))

            cut_png = td / "actor.png"
            cim = Image.new("RGBA", (120, 220), (0, 0, 0, 0))
            ImageDraw.Draw(cim).rounded_rectangle([15, 10, 105, 210], radius=16, fill=(240, 190, 80, 255), outline=(17, 17, 17, 255), width=4)
            cim.save(cut_png)

            bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 3.0},
                "scenes": [
                    {
                        "id": "s01", "start": 0.0, "end": 1.0, "type": "map", "style": "ink",
                        "headline": "HOTSPOT", "bbox_start": [35, 5, 105, 45], "bbox_end": [50, 8, 95, 38],
                        "highlights": {"IND": "#F59E0B", "IRN": "#EF4444"},
                        "routes": [{"from": [77.2, 28.6], "to": [56.3, 26.6], "color": "#2563EB"}],
                        "pins": [{"lon": 56.3, "lat": 26.6, "label": "Hormuz"}],
                        "transition_out": {"type": "blur_cut", "dur": 0.2},
                    },
                    {
                        "id": "s02", "start": 1.0, "end": 2.0, "type": "article", "style": "ink",
                        "source": "UN NEWS", "date": "Dec 20, 2026",
                        "headline": "Joint Statement Issued", "body": "Officials confirmed talks resume next week.",
                        "highlight": "talks resume",
                        "transition_out": {"type": "whip_pan", "dur": 0.2},
                    },
                    {
                        "id": "s03", "start": 2.0, "end": 3.0, "type": "cutout", "style": "ink",
                        "headline": "KEY SHIFT",
                        "camera": {"keys": [{"t": 0.0, "zoom": 1.0, "pan": [0.5, 0.5]}, {"t": 0.9, "zoom": 1.6, "focus_target": "narrator:head"}]},
                        "actors": [{"id": "narrator", "leader": "narrator", "image_path": str(cut_png), "x": 0.3, "y": 0.96, "height_frac": 0.72, "enter": "slide_left", "label": "HOST", "speaking_windows": [[0.1, 0.9]], "blink_times": [0.5]}],
                        "stat_card": {"value": "$50B", "label": "TRADE DEAL", "anchor": "top-right"},
                        "fx": [{"kind": "pointer_label", "text": "KEY POINT", "label_pos": [0.22, 0.28], "target_pos": [0.35, 0.45], "start": 0.1, "end": 0.9}],
                    },
                ],
                "subtitles": [
                    {"start": 0.1, "end": 1.9, "text": "BIG SHIFT", "words": [{"word": "BIG", "start": 0.1, "end": 0.9}, {"word": "SHIFT", "start": 0.9, "end": 1.9}]},
                ],
            }
            out_mp4 = td / "smoke.mp4"
            rendered = render_geo.render_video(bp, out_mp4)
            self.assertTrue(rendered.is_file())
            self.assertGreater(rendered.stat().st_size, 5000)

    def test_whisper_align_speaker_tags_and_word_anchors(self):
        script = (
            "[HOST] India paid $41B extra.\n"
            "[VOICE: viewer_skeptic — puzzled] Wait who pockets it?\n"
            "[HOST] Rewind to 1987."
        )
        raw_words = [
            {"word": "India", "start": 0.1, "end": 0.4},
            {"word": "paid", "start": 0.4, "end": 0.7},
            {"word": "41", "start": 0.7, "end": 1.0},
            {"word": "billion", "start": 1.0, "end": 1.4},
            {"word": "extra.", "start": 1.4, "end": 1.8},
            {"word": "Wait", "start": 2.0, "end": 2.3},
            {"word": "who", "start": 2.3, "end": 2.5},
            {"word": "pockets", "start": 2.5, "end": 2.9},
            {"word": "it?", "start": 2.9, "end": 3.2},
            {"word": "Rewind", "start": 3.4, "end": 3.8},
            {"word": "to", "start": 3.8, "end": 4.0},
            {"word": "1987.", "start": 4.0, "end": 4.6},
        ]
        aligned = animlib.align_words_to_script(raw_words, script)
        self.assertTrue(any(w["word"] == "$41B" for w in aligned))
        wait_tok = next(w for w in aligned if w["word"] == "Wait")
        rewind_tok = next(w for w in aligned if w["word"] == "Rewind")
        self.assertEqual(wait_tok["speaker"], "viewer_skeptic")
        self.assertEqual(rewind_tok["speaker"], "host")

        cues = build_subtitles.build_cues(aligned, portrait=False, max_words=4, max_chars=36)
        self.assertTrue(any(w.get("speaker") == "viewer_skeptic" for c in cues for w in c["words"]))

        bp = {
            "scenes": [
                {"id": "s1", "at_word": "India", "end_word": "extra"},
                {"id": "s2", "at_word": "1987", "offset_s": -0.05, "sfx": [{"at_phrase": "who pockets"}]},
            ]
        }
        resolved, warnings = anchor_words.resolve_anchors(bp, aligned)
        self.assertEqual(warnings, [])
        self.assertAlmostEqual(resolved["scenes"][0]["start"], 0.1, places=2)
        self.assertAlmostEqual(resolved["scenes"][1]["start"], 3.95, places=2)
        self.assertAlmostEqual(resolved["scenes"][1]["sfx"][0]["at"], 2.3, places=2)

    def test_whisper_glossary_prompt_extracts_proper_nouns(self):
        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "script.txt"
            sp.write_text("[MAP: IND] Strait of Hormuz, Aksai Chin, NATO and IMF COFER rules.", encoding="utf-8")
            prompt = run_whisper.build_glossary_prompt(str(sp))
            self.assertIsNotNone(prompt)
            self.assertIn("Hormuz", prompt)
            self.assertIn("NATO", prompt)
            self.assertIn("COFER", prompt)

    def test_pose_cycle_and_ai_loop_validation(self):
        actor = {"pose_cycle": {"poses": ["p_a", "p_b", "p_c"], "interval_s": 0.4}}
        p0, tau0 = render_geo._resolve_actor_pose(actor, 0.05)
        p1, tau1 = render_geo._resolve_actor_pose(actor, 0.45)
        p2, tau2 = render_geo._resolve_actor_pose(actor, 0.82)
        p3, _ = render_geo._resolve_actor_pose(actor, 1.25)
        self.assertEqual([p0, p1, p2, p3], ["p_a", "p_b", "p_c", "p_a"])
        self.assertLessEqual(tau0, 0.10)
        self.assertLessEqual(tau1, 0.10)
        self.assertLessEqual(tau2, 0.10)

        bp_ok = {
            "scenes": [
                {"id": "s1", "start": 0.0, "end": 3.8, "type": "cutout", "style": "ink", "actors": [actor]},
                {"id": "s2", "start": 3.8, "end": 6.8, "type": "ai_loop", "style": "ink", "clip_path": "loop_360p.mp4"},
            ]
        }
        self.assertEqual(render_geo.validate_blueprint(bp_ok), [])

        bp_bad = {"scenes": [{"id": "s1", "start": 0.0, "end": 3.0, "type": "ai_loop", "style": "ink"}]}
        errs = render_geo.validate_blueprint(bp_bad)
        self.assertEqual(len(errs), 1)
        self.assertIn("clip_path", errs[0])

        bp_center = {"scenes": [{"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "ink", "stat_card": {"value": "10", "x": 0.50, "y": 0.50}}]}
        self.assertTrue(any("center" in e.lower() for e in render_geo.validate_blueprint(bp_center)))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""End-to-end smoke tests for Channel 2 Colored 2D Ink Geopolitics Motion Explainer."""
from __future__ import annotations

import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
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

    def test_cast_manager_permanent_narrator_and_pixel_locked_acting(self):
        global_m = cast_manager.load_manifest()
        self.assertIn("narrator", global_m["leaders"])

        pr_talk = cast_manager.build_flow_prompt("narrator", global_m["leaders"]["narrator"], "ink", "explaining_talk", "white")
        pr_blink = cast_manager.build_flow_prompt("narrator", global_m["leaders"]["narrator"], "ink", "neutral_blink", "white")
        self.assertIn("ZERO hand movement", pr_talk)
        self.assertIn("ZERO hand movement", pr_blink)

        # lock_acting_variant freezes 100% of pixels below neck from base pose
        base = np.zeros((100, 60, 4), dtype=np.uint8)
        base[:, :] = (10, 20, 30, 255)
        var = np.zeros((100, 60, 4), dtype=np.uint8)
        var[:, :] = (200, 100, 50, 255)
        locked = cast_manager.lock_acting_variant(base, var, face_cutoff_frac=0.36)
        self.assertTrue(np.array_equal(locked[:36], var[:36]))
        self.assertTrue(np.array_equal(locked[36:], base[36:]))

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
            raw = td / "raw.png"
            im = Image.new("RGB", (200, 300), (255, 255, 255))
            d = ImageDraw.Draw(im)
            d.rectangle([70, 50, 130, 260], fill=(30, 60, 120), outline=(0, 0, 0), width=4)
            im.save(raw)
            keyed = cast_manager.import_cutout(raw, "envoy_a", "ink", "neutral", "white", cast_dir=cdir)
            rgba = Image.open(keyed)
            self.assertEqual(rgba.mode, "RGBA")
            self.assertEqual(rgba.getpixel((0, 0))[3], 0)

            qc_rep = asset_qc.build_qc_sheets(None, str(td / "project_slug"), str(td / "qc"))
            self.assertEqual(qc_rep["cutouts_count"], 1)
            self.assertTrue(Path(qc_rep["qc_cutouts"]).is_file())

    def test_acting_lip_sync_strict_same_stance_no_hand_jump(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            p_point = td / "pointing.png"
            p_exp_talk = td / "explaining_talk.png"
            p_point_talk = td / "pointing_talk.png"
            for p in (p_point, p_exp_talk):
                Image.new("RGBA", (60, 100), (200, 150, 80, 255)).save(p)
            # When base pose is 'pointing' and 'pointing_talk' does NOT exist, MUST stay on 'pointing' (never jump to explaining_talk!)
            act = {
                "leader": "narrator",
                "pose": "pointing",
                "pose_paths": {
                    "pointing": str(p_point),
                    "explaining_talk": str(p_exp_talk),
                },
            }
            self.assertEqual(
                render_geo._resolve_acting_pose_path(act, "pointing", "ink", None, mouth_open=True, blinking=False),
                p_point,
            )
            # When exact 'pointing_talk' DOES exist, swaps cleanly to it
            Image.new("RGBA", (60, 100), (210, 150, 80, 255)).save(p_point_talk)
            act["pose_paths"]["pointing_talk"] = str(p_point_talk)
            self.assertEqual(
                render_geo._resolve_acting_pose_path(act, "pointing", "ink", None, mouth_open=True, blinking=False),
                p_point_talk,
            )

    def test_india_map_sovereignty_and_domestic_route_never_enters_pakistan(self):
        countries = map_engine.load_countries(high_res=True)
        # Domestic route: New Delhi (77.2, 28.6) -> Kargil (76.1, 34.55)
        fit = map_engine._fit_bbox([66, 22, 84, 38], 1280, 720)
        pts = map_engine._sample_route_points(
            {"from": [77.2, 28.6], "to": [76.1, 34.55], "curve": "arc", "arc_height": 0.25},
            fit, 1280, 720, countries=countries, n_samples=40,
        )
        lon0, lat0, lon1, lat1 = fit
        # Verify zero sampled points fall inside PAK
        for px, py in pts:
            glon = lon0 + (px / 1280.0) * (lon1 - lon0)
            glat = lat1 - (py / 720.0) * (lat1 - lat0)
            self.assertFalse(map_engine._point_in_country(glon, glat, "PAK", countries), f"Route leaked into PAK at ({glon:.2f},{glat:.2f})")

    def test_map_real_article_screenshot_and_render_geo_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1) Offline Colored 2D Ink map frame with straight domestic route + curved sea lane
            fr = map_engine.render_map_frame(
                640, 360, [50, -5, 115, 42],
                highlights={"IND": "#F59E0B", "CHN": "#EF4444"},
                routes=[
                    {"from": [77.2, 28.6], "to": [76.1, 34.55], "color": "#2563EB", "label": "KARGIL"},
                    {"waypoints": [[56.3, 26.6], [72.0, 12.0], [95.0, 6.0], [103.8, 1.3]], "color": "#EF4444"},
                ],
                pins=[{"lon": 77.2, "lat": 28.6, "label": "New Delhi"}],
                style="ink", progress=0.8, title="INDO-PACIFIC TEST",
            )
            self.assertEqual(fr.shape, (360, 640, 3))

            # 2) Fake text-only article box is rejected; real screenshot_path renders cleanly
            with self.assertRaises(FileNotFoundError):
                article_clip.render_article_card(640, 360, source="Reuters", headline="Fake", body="Fake")

            real_shot = td / "isro_real.png"
            Image.new("RGB", (800, 500), (245, 245, 245)).save(real_shot)
            art = article_clip.render_article_card(
                640, 360, source="ISRO", date_str="May 29, 2023",
                screenshot_path=str(real_shot), highlight_box=[0.1, 0.3, 0.8, 0.4], progress=0.85, style="ink",
            )
            self.assertEqual(art.shape, (360, 640, 3))

            # 3) Validator blocks missing article screenshot_path, style mix, static > 2s, hold > 4s, clip, AND plate repetition
            bad_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 20.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "style1", "plate": "p1.png", "actors": [{"leader": "a", "style": "style3"}]},
                    {"id": "s2", "start": 2.0, "end": 4.5, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "a"}]},
                    {"id": "s3", "start": 4.5, "end": 6.0, "type": "cutout", "style": "ink", "plate": "p1.png", "camera_angle": "OTS", "actors": [{"leader": "a"}]},
                    {"id": "s4", "start": 6.0, "end": 11.0, "type": "cutout", "style": "ink", "actors": [{"leader": "a", "pose_cycle": {"poses": ["a", "b"]}}]},
                    {"id": "s5", "start": 11.0, "end": 13.0, "type": "article", "style": "ink", "source": "ISRO"},
                    {"id": "s6", "start": 13.0, "end": 15.0, "type": "clip", "style": "style3", "clip_path": "missing.mp4"},
                ],
            }
            errs = render_geo.validate_blueprint(bad_bp)
            self.assertTrue(any("2.0s" in e for e in errs))
            self.assertTrue(any("4.0s" in e for e in errs))
            self.assertTrue(any("screenshot_path" in e for e in errs))
            self.assertTrue(any("disabled" in e.lower() for e in errs))
            self.assertTrue(any("anti-repetition" in e.lower() for e in errs))
            self.assertTrue(any("back-to-back duplicate" in e.lower() for e in errs))

            # 4) Valid multi-scene MP4 render with real article screenshot
            cut_png = td / "actor.png"
            cim = Image.new("RGBA", (120, 220), (0, 0, 0, 0))
            ImageDraw.Draw(cim).rounded_rectangle([15, 10, 105, 210], radius=16, fill=(240, 190, 80, 255), outline=(17, 17, 17, 255), width=4)
            cim.save(cut_png)

            bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 3.0},
                "scenes": [
                    {
                        "id": "s01", "start": 0.0, "end": 1.0, "type": "map", "style": "ink",
                        "headline": "HOTSPOT", "bbox_start": [66, 22, 84, 38], "bbox_end": [68, 24, 82, 37],
                        "highlights": {"IND": "#F59E0B", "PAK": "#EF4444"},
                        "routes": [{"from": [77.2, 28.6], "to": [76.1, 34.55], "color": "#2563EB"}],
                        "pins": [{"lon": 76.1, "lat": 34.55, "label": "Kargil"}],
                        "transition_out": {"type": "blur_cut", "dur": 0.2},
                    },
                    {
                        "id": "s02", "start": 1.0, "end": 2.0, "type": "article", "style": "ink",
                        "source": "ISRO", "date": "May 29, 2023",
                        "screenshot_path": str(real_shot), "highlight_box": [0.1, 0.3, 0.8, 0.4],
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


if __name__ == "__main__":
    unittest.main()

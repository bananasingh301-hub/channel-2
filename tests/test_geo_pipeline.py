#!/usr/bin/env python3
"""End-to-end smoke tests for Channel 2 Colored 2D Ink Geopolitics Motion Explainer."""
from __future__ import annotations

import datetime as dt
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
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "geo-audio-designer" / "scripts"))

import anchor_words  # noqa: E402
import animlib  # noqa: E402
import article_clip  # noqa: E402
import asset_qc  # noqa: E402
import build_subtitles  # noqa: E402
import cast_manager  # noqa: E402
import competitor_radar  # noqa: E402
import india_map  # noqa: E402
import lint_script  # noqa: E402
import map_engine  # noqa: E402
import mix_audio  # noqa: E402
import news_radar  # noqa: E402
import procedural_fx  # noqa: E402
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

    def test_script_linter_enforces_anti_fact_dump_and_2_sources(self):
        good_script = (
            "[HOST] India just paid 41 billion extra dollars for the exact same oil.\n"
            "[ARTICLE: Reuters | Dec 20, 2026]\n"
            "[HOST] Hold onto that question — we are coming right back to it.\n"
        )
        good_sources = "- https://source-a.example/world/oil-bill\n- https://source-b.example/business/oil-bill\n"
        self.assertEqual(lint_script.lint_script_text(good_script, good_sources), [])

        stats = lint_script.estimate_runtime_stats(good_script, wpm=155.0)
        self.assertEqual(stats["spoken_words"], 22)
        self.assertGreater(stats["estimated_runtime_s"], 5.0)
        self.assertGreaterEqual(stats["suggested_plates_min"], 10)

        long_script = "[HOST] " + " ".join(["word"] * 850) + ".\n"
        long_stats = lint_script.estimate_runtime_stats(long_script, wpm=155.0)
        self.assertAlmostEqual(long_stats["estimated_runtime_s"], 329.0, delta=2.0)
        self.assertGreaterEqual(long_stats["suggested_plates_min"], 32)
        self.assertGreater(long_stats["suggested_plates_target"], long_stats["suggested_plates_min"])

        bad_script = (
            "[CLIP: leader_speech.mp4]\n"
            "[HOST] Imagine in Dec 17, 2026 when 8 tankers paid $38B and $9.1B rose to $12.1B.\n"
        )
        bad_sources = "- https://only-one.example/story\n"
        errs = lint_script.lint_script_text(bad_script, bad_sources)
        self.assertTrue(any("[CLIP:]" in e for e in errs))
        self.assertTrue(any("Banned opener" in e for e in errs))
        self.assertTrue(any("Anti-Fact-Dump" in e for e in errs))
        self.assertTrue(any("2-Source Accuracy" in e for e in errs))

    def test_gear4_comedy_sfx_blocked_in_mix_audio(self):
        plan_bad = {
            "meta": {"gear": 4},
            "sfx": [{"file": "audio_library/foley/failhorn.mp3", "t": 1.0}],
        }
        errs = mix_audio.validate_gear4_sfx(plan_bad, manifest_path=str(ROOT / "audio_library" / "manifest.json"))
        self.assertTrue(any("Gear 4" in e for e in errs))

        plan_ok = {
            "meta": {"gear": 4},
            "sfx": [{"file": "audio_library/whooshes/fast-swoosh.mp3", "t": 1.0}],
        }
        self.assertEqual(mix_audio.validate_gear4_sfx(plan_ok, manifest_path=str(ROOT / "audio_library" / "manifest.json")), [])

    def test_competitor_radar_youtube_api_dotenv_and_velocity(self):
        with tempfile.TemporaryDirectory() as tmp:
            envf = Path(tmp) / ".env"
            envf.write_text('YOUTUBE_API_KEY_shivansh="TEST_KEY_123"\n', encoding="utf-8")
            key, src = competitor_radar.load_youtube_api_key(cli_key=None, env_paths=[envf])
            self.assertEqual(key, "TEST_KEY_123")
            self.assertIn("YOUTUBE_API_KEY_shivansh", src)

        self.assertEqual(competitor_radar._parse_iso8601_duration("PT12M34S"), 754)
        self.assertEqual(competitor_radar._parse_iso8601_duration("PT1H2M5S"), 3725)

        now = dt.datetime(2026, 12, 20, 4, 0, tzinfo=dt.timezone.utc)
        cfg = {"name": "TestCh", "handle": "@test", "language": "hi-en", "weight": 1.2}
        entries = [
            {"id": "v1", "title": "India USA $50B Trade Deal Signed", "view_count": 500000, "duration": 720, "published_at": (now - dt.timedelta(hours=5)).isoformat()},
            {"id": "v2", "title": "Minor Bilateral Meeting Summary", "view_count": 50000, "duration": 600, "published_at": (now - dt.timedelta(hours=10)).isoformat()},
            {"id": "v3", "title": "Weekly Economic Review Episode", "view_count": 60000, "duration": 650, "published_at": (now - dt.timedelta(hours=12)).isoformat()},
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
        self.assertNotIn("#111111", pr_talk)
        self.assertNotIn("#FFFFFF", pr_talk)

        # Explicit fixed cutoff still works
        base = np.zeros((100, 60, 4), dtype=np.uint8)
        base[:, :] = (10, 20, 30, 255)
        var = np.zeros((100, 60, 4), dtype=np.uint8)
        var[:, :] = (200, 100, 50, 255)
        locked = cast_manager.lock_acting_variant(base, var, face_cutoff_frac=0.36)
        self.assertTrue(np.array_equal(locked[:36], var[:36]))
        self.assertTrue(np.array_equal(locked[36:], base[36:]))

        # Auto head-box lock: scarfed character keeps mouth animated & scarf/torso frozen
        scarf_base = np.zeros((200, 120, 4), dtype=np.uint8)
        scarf_base[10:56, 44:76] = (10, 20, 30, 255)   # head
        scarf_base[56:72, 34:86] = (245, 158, 11, 255) # wide amber scarf
        scarf_base[72:190, 36:84] = (30, 50, 80, 255)  # torso + legs
        scarf_var = scarf_base.copy()
        scarf_var[10:56, 44:76] = (220, 120, 80, 255)  # changed face/mouth
        scarf_var[72:190, 36:84] = (255, 0, 0, 255)    # unwanted body shift
        scarf_locked = cast_manager.lock_acting_variant(scarf_base, scarf_var)
        self.assertEqual(tuple(scarf_locked[44, 60]), (220, 120, 80, 255))  # mouth band updated
        self.assertEqual(tuple(scarf_locked[100, 60]), (30, 50, 80, 255))   # torso frozen

        # Auto head-box lock: raised-hand pose freezes raised hand while updating face/mouth
        arm_base = np.zeros((200, 120, 4), dtype=np.uint8)
        arm_base[24:68, 46:74] = (10, 20, 30, 255)     # head
        arm_base[68:76, 54:66] = (10, 20, 30, 255)     # neck pinch
        arm_base[76:192, 38:82] = (30, 50, 80, 255)    # torso + legs
        arm_base[8:96, 12:22] = (90, 140, 200, 255)    # raised arm higher than head!
        arm_var = arm_base.copy()
        arm_var[24:68, 46:74] = (210, 110, 70, 255)    # face/mouth change
        arm_var[8:96, 12:22] = (255, 50, 50, 255)      # unwanted raised-hand twitch
        arm_locked = cast_manager.lock_acting_variant(arm_base, arm_var)
        self.assertEqual(tuple(arm_locked[52, 60]), (210, 110, 70, 255))    # mouth updated
        self.assertEqual(tuple(arm_locked[18, 16]), (90, 140, 200, 255))    # raised hand 100% frozen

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

    def test_acting_spaced_lip_sync_pose_settle_and_auto_dof_blur(self):
        act = {"leader": "narrator", "speaking_windows": [[0.0, 2.0]], "lip_open_s": 0.22, "lip_gap_s": 0.28, "pose_settle_gap_s": 0.25}
        self.assertTrue(render_geo._is_actor_speaking(act, 0.10, 0.10, None, pose_tau=1.0)[1])
        self.assertFalse(render_geo._is_actor_speaking(act, 0.35, 0.35, None, pose_tau=1.0)[1])
        self.assertTrue(render_geo._is_actor_speaking(act, 0.55, 0.55, None, pose_tau=1.0)[1])
        self.assertFalse(render_geo._is_actor_speaking(act, 0.55, 0.55, None, pose_tau=0.10)[1])

        # Verify plate_blur="auto" actually blurs when Channel 2 leader actor is present
        sharp = np.zeros((64, 64, 3), dtype=np.uint8)
        sharp[:, 32:] = 255
        blurred = procedural_fx.apply_subject_dof_blur(sharp, {"plate_blur": "auto"}, [{"leader": "narrator"}])
        self.assertFalse(np.array_equal(sharp, blurred))

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            p_point = td / "pointing.png"
            p_exp_talk = td / "explaining_talk.png"
            p_point_talk = td / "pointing_talk.png"
            for p in (p_point, p_exp_talk):
                Image.new("RGBA", (60, 100), (200, 150, 80, 255)).save(p)
            a2 = {
                "leader": "narrator",
                "pose": "pointing",
                "pose_paths": {"pointing": str(p_point), "explaining_talk": str(p_exp_talk)},
            }
            self.assertEqual(render_geo._resolve_acting_pose_path(a2, "pointing", "ink", None, mouth_open=True, blinking=False), p_point)
            Image.new("RGBA", (60, 100), (210, 150, 80, 255)).save(p_point_talk)
            a2["pose_paths"]["pointing_talk"] = str(p_point_talk)
            self.assertEqual(render_geo._resolve_acting_pose_path(a2, "pointing", "ink", None, mouth_open=True, blinking=False), p_point_talk)

    def test_india_map_ink_theme_sovereignty_and_domestic_route_never_enters_pakistan(self):
        ink_bundle = india_map.build_map_svg_bundle(
            [66, 22, 84, 38],
            width=1280,
            height=720,
            highlights={"IND": "#f59e0b"},
            routes=[{"from": [77.2, 28.6], "to": [76.1, 34.55], "color": "#2563EB"}],
            style="ink",
        )
        self.assertIn('data-iso="IND"', ink_bundle["svg"])
        self.assertEqual(len(ink_bundle["routes_xy"]), 1)

        countries = map_engine.load_countries(high_res=True)
        fit = map_engine._fit_bbox([66, 22, 84, 38], 1280, 720)
        pts = map_engine._sample_route_points(
            {"from": [77.2, 28.6], "to": [76.1, 34.55], "curve": "arc", "arc_height": 0.25},
            fit, 1280, 720, countries=countries, n_samples=40,
        )
        lon0, lat0, lon1, lat1 = fit
        for px, py in pts:
            glon = lon0 + (px / 1280.0) * (lon1 - lon0)
            glat = lat1 - (py / 720.0) * (lat1 - lat0)
            self.assertFalse(map_engine._point_in_country(glon, glat, "PAK", countries), f"Route leaked into PAK at ({glon:.2f},{glat:.2f})")

    def test_map_real_article_screenshot_and_render_geo_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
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

            with self.assertRaises(FileNotFoundError):
                article_clip.render_article_card(640, 360, source="Reuters", headline="Fake", body="Fake")

            real_shot = td / "isro_real.png"
            Image.new("RGB", (800, 500), (245, 245, 245)).save(real_shot)
            art = article_clip.render_article_card(
                640, 360, source="ISRO", date_str="May 29, 2023",
                screenshot_path=str(real_shot), highlight_box=[0.1, 0.3, 0.8, 0.4], progress=0.85, style="ink",
            )
            self.assertEqual(art.shape, (360, 640, 3))

            bad_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 20.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "style1", "plate": "p1.png", "actors": [{"leader": "a", "style": "style3"}]},
                    {"id": "s2", "start": 2.0, "end": 4.5, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "a"}]},
                    {"id": "s3", "start": 4.5, "end": 6.0, "type": "cutout", "style": "ink", "plate": "p1.png", "camera_angle": "OTS", "actors": [{"leader": "a"}]},
                    {"id": "s4", "start": 6.0, "end": 11.0, "type": "cutout", "style": "ink", "actors": [{"leader": "a", "pose_cycle": {"poses": ["a", "b"]}}]},
                    {"id": "s4b", "start": 11.0, "end": 12.5, "type": "cutout", "style": "ink", "actors": [{"leader": "a"}]},
                    {"id": "s5", "start": 12.5, "end": 14.5, "type": "article", "style": "ink", "source": "ISRO"},
                    {"id": "s6", "start": 14.5, "end": 16.5, "type": "clip", "style": "style3", "clip_path": "missing.mp4"},
                ],
            }
            errs = render_geo.validate_blueprint(bad_bp, check_files=True)
            self.assertTrue(any("2.0s" in e for e in errs))
            self.assertTrue(any("4.0s" in e for e in errs))
            self.assertTrue(any("screenshot_path" in e for e in errs))
            self.assertTrue(any("disabled" in e.lower() for e in errs))
            self.assertTrue(any("anti-repetition" in e.lower() for e in errs))
            self.assertTrue(any("back-to-back duplicate" in e.lower() for e in errs))
            self.assertTrue(any("blank-grid cap" in e.lower() for e in errs))
            self.assertTrue(any("missing plate file" in e.lower() for e in errs))

            # Hard <= 20.0s total combined Playwright article cap
            art_over_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 22.0},
                "scenes": [
                    {"id": "a1", "start": 0.0, "end": 5.5, "type": "article", "style": "ink", "source": "S1", "screenshot_path": str(real_shot)},
                    {"id": "a2", "start": 5.5, "end": 11.0, "type": "article", "style": "ink", "source": "S2", "screenshot_path": str(real_shot)},
                    {"id": "a3", "start": 11.0, "end": 16.5, "type": "article", "style": "ink", "source": "S3", "screenshot_path": str(real_shot)},
                    {"id": "a4", "start": 16.5, "end": 22.0, "type": "article", "style": "ink", "source": "S4", "screenshot_path": str(real_shot)},
                ],
            }
            art_over_errs = render_geo.validate_blueprint(art_over_bp)
            self.assertTrue(any("article screen-time cap" in e.lower() for e in art_over_errs), f"Missing article cap err: {art_over_errs}")

            art_ok_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 20.0},
                "scenes": [
                    {"id": "a1", "start": 0.0, "end": 5.0, "type": "article", "style": "ink", "source": "S1", "screenshot_path": str(real_shot)},
                    {"id": "a2", "start": 5.0, "end": 10.0, "type": "article", "style": "ink", "source": "S2", "screenshot_path": str(real_shot)},
                    {"id": "a3", "start": 10.0, "end": 15.0, "type": "article", "style": "ink", "source": "S3", "screenshot_path": str(real_shot)},
                    {"id": "a4", "start": 15.0, "end": 20.0, "type": "article", "style": "ink", "source": "S4", "screenshot_path": str(real_shot)},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(art_ok_bp), [])

            # Mandatory ai_loop floor (>= 1 for Shorts <= 65s, >= 2 for long-form > 65s)
            short_no_loop = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 45.0},
                "scenes": [
                    {"id": "m1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "ink", "plate": "p1.png"},
                ],
            }
            self.assertTrue(any("mandatory ai_loop floor" in e.lower() for e in render_geo.validate_blueprint(short_no_loop)))

            long_one_loop = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 120.0},
                "scenes": [
                    {"id": "l1", "start": 0.0, "end": 3.0, "type": "ai_loop", "style": "ink", "clip_path": "loop1.mp4"},
                ],
            }
            self.assertTrue(any("mandatory ai_loop floor" in e.lower() for e in render_geo.validate_blueprint(long_one_loop)))

            long_two_loops = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 120.0},
                "scenes": [
                    {"id": "l1", "start": 0.0, "end": 3.0, "type": "ai_loop", "style": "ink", "clip_path": "loop1.mp4"},
                    {"id": "l2", "start": 3.0, "end": 6.0, "type": "ai_loop", "style": "ink", "clip_path": "loop2.mp4"},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(long_two_loops), [])

            cap_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 12.0},
                "scenes": [
                    {"id": "c1", "start": 0.0, "end": 1.8, "type": "cutout", "style": "ink", "plate": "sp1.png", "actors": [{"leader": "narrator"}]},
                    {"id": "c2", "start": 1.8, "end": 3.6, "type": "cutout", "style": "ink", "plate": "sp1.png", "camera_angle": "OTS", "actors": [{"leader": "narrator"}]},
                    {"id": "c3", "start": 3.6, "end": 5.4, "type": "split", "style": "ink", "left": {"plate": "sp1.png"}, "right": {"plate": "sp2.png"}},
                    {"id": "c4", "start": 5.4, "end": 7.2, "type": "map", "style": "ink"},
                    {"id": "c5", "start": 7.2, "end": 9.0, "type": "article", "style": "ink", "source": "ISRO", "screenshot_path": str(real_shot)},
                ],
            }
            cap_errs = render_geo.validate_blueprint(cap_bp)
            self.assertTrue(any("narrator screen-time cap" in e.lower() for e in cap_errs), f"Missing narrator cap err: {cap_errs}")
            self.assertTrue(any("including split panels" in e.lower() for e in cap_errs), f"Missing split plate err: {cap_errs}")
            self.assertEqual(len(cast_manager.NARRATOR_ACTING_POSES), 60)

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
                        "fx": [
                            {"kind": "pointer_label", "text": "KEY POINT", "label_pos": [0.22, 0.28], "target_pos": [0.35, 0.45], "start": 0.1, "end": 0.9},
                            {"kind": "sweat_drops", "attach_to": {"id": "narrator"}, "start": 0.2, "end": 0.8},
                        ],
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


if __name__ == "__main__":
    unittest.main()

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
        self.assertEqual(stats["spoken_words"], 23)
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

    def test_competitor_radar_builtin_youtube_velocity(self):
        now = dt.datetime(2026, 12, 20, 4, 0, tzinfo=dt.timezone.utc)
        cfg = {
            "max_age_hours": 48,
            "outlier_vph_multiplier": 1.6,
            "channels": [{"name": "TestCh", "handle": "@test", "language": "hi-en", "weight": 1.2}],
        }
        raw = {
            "channels": {
                "@test": [
                    {"videoId": "v1", "title": "India USA $50B Trade Deal Signed", "viewCount": "500000", "durationMs": "720000", "publishTime": (now - dt.timedelta(hours=5)).isoformat()},
                    {"videoId": "v2", "title": "Minor Bilateral Meeting Summary", "viewCount": "50000", "durationMs": "600000", "publishTime": (now - dt.timedelta(hours=10)).isoformat()},
                    {"videoId": "v3", "title": "Weekly Economic Review Episode", "viewCount": "60000", "durationMs": "650000", "publishTime": (now - dt.timedelta(hours=12)).isoformat()},
                ]
            }
        }
        report = competitor_radar.score_builtin_youtube_payload(raw, cfg, covered=[], now=now)
        self.assertEqual(report["backend"], "builtin_youtube")
        self.assertEqual(report["total_scanned"], 3)
        v1 = next(x for x in report["all_videos"] if x["video_id"] == "v1")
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

            # No mandatory ai_loop floor in v2: Shorts and long-form validate cleanly with zero ai_loop scenes
            short_no_loop = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 45.0},
                "scenes": [
                    {"id": "m1", "start": 0.0, "end": 2.0, "type": "map", "style": "ink"},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(short_no_loop), [])

            long_no_loop = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 120.0},
                "scenes": [
                    {"id": "l1", "start": 0.0, "end": 3.0, "type": "map", "style": "ink"},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(long_no_loop), [])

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

    def test_quality_upgrade_opener_cutout_ratio_portrait_article_and_bgm_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1) Boring Short narrator opener blocked at t0=0.0 and t0=2.0, allowed at t0=2.5 or override
            short_opener_0 = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "narrator"}]},
                    {"id": "s2", "start": 2.0, "end": 5.0, "type": "map", "style": "ink"},
                ],
            }
            errs_0 = render_geo.validate_blueprint(short_opener_0)
            self.assertTrue(any("boring short opener" in e.lower() for e in errs_0), errs_0)

            short_opener_2 = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "ink", "plate": "p1.png"},
                    {"id": "s2", "start": 2.0, "end": 4.0, "type": "cutout", "style": "ink", "plate": "p2.png", "actors": [{"leader": "narrator"}]},
                    {"id": "s3", "start": 4.0, "end": 7.0, "type": "map", "style": "ink"},
                ],
            }
            errs_2 = render_geo.validate_blueprint(short_opener_2)
            self.assertTrue(any("boring short opener" in e.lower() for e in errs_2), errs_2)

            short_opener_25 = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.5, "type": "map", "style": "ink"},
                    {"id": "s2", "start": 2.5, "end": 4.5, "type": "cutout", "style": "ink", "plate": "p2.png", "actors": [{"leader": "narrator"}]},
                    {"id": "s3", "start": 4.5, "end": 7.5, "type": "map", "style": "ink"},
                    {"id": "s4", "start": 7.5, "end": 10.5, "type": "map", "style": "ink"},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(short_opener_25), [])

            short_opener_override = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0, "allow_narrator_opener": True},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "narrator"}]},
                    {"id": "s2", "start": 2.0, "end": 5.0, "type": "map", "style": "ink"},
                ],
            }
            self.assertFalse(any("boring short opener" in e.lower() for e in render_geo.validate_blueprint(short_opener_override)))

            # Tiny 1-scene Short with narrator at s_idx == 0 is still blocked, and portrait Short at s_idx == 1 is blocked too
            tiny_opener = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 2.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "narrator"}]},
                ],
            }
            self.assertTrue(any("boring short opener" in e.lower() for e in render_geo.validate_blueprint(tiny_opener)))
            tiny_portrait_s2 = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 3.0},
                "scenes": [
                    {"id": "s1", "start": 0.0, "end": 1.0, "type": "map", "style": "ink"},
                    {"id": "s2", "start": 1.0, "end": 3.0, "type": "cutout", "style": "ink", "plate": "p1.png", "actors": [{"leader": "narrator"}]},
                ],
            }
            self.assertTrue(any("boring short opener" in e.lower() for e in render_geo.validate_blueprint(tiny_portrait_s2)))

            # 2) Unified visual-gag ratio cap (<= 40% cutout-actor scenes, incl. split panel actors)
            def _make_ratio_bp(n_actor: int, use_split_actor: bool = False, override: bool = False):
                scenes = []
                for i in range(6):
                    t0, t1 = i * 2.0, (i + 1) * 2.0
                    if i == 0:
                        scenes.append({"id": f"s{i}", "start": t0, "end": t1, "type": "map", "style": "ink"})
                    elif i <= n_actor and use_split_actor and i == 1:
                        scenes.append({
                            "id": f"s{i}", "start": t0, "end": t1, "type": "split", "style": "ink",
                            "left": {"plate": f"p{i}l.png", "actors": [{"leader": "envoy"}]},
                            "right": {"plate": f"p{i}r.png"},
                        })
                    elif i <= n_actor:
                        scenes.append({"id": f"s{i}", "start": t0, "end": t1, "type": "cutout", "style": "ink", "plate": f"p{i}.png", "actors": [{"leader": "envoy"}]})
                    else:
                        scenes.append({"id": f"s{i}", "start": t0, "end": t1, "type": "cutout", "style": "ink", "plate": f"p{i}.png"})
                meta = {"size": [1080, 1920], "fps": 30, "runtime_s": 12.0}
                if override:
                    meta["allow_high_cutout_ratio"] = True
                return {"meta": meta, "scenes": scenes}

            ratio_fail = render_geo.validate_blueprint(_make_ratio_bp(3, use_split_actor=True))
            self.assertTrue(any("unified visual-gag ratio" in e.lower() for e in ratio_fail), ratio_fail)
            self.assertEqual(render_geo.validate_blueprint(_make_ratio_bp(2, use_split_actor=True)), [])
            self.assertEqual(render_geo.validate_blueprint(_make_ratio_bp(3, override=True)), [])
            # Malformed non-dict entries in actors must not inflate cutout ratio
            malformed_bp = _make_ratio_bp(2)
            malformed_bp["scenes"][3]["actors"] = [None]
            self.assertEqual(render_geo.validate_blueprint(malformed_bp), [])

            # 3) Portrait article card tight-crop, sidecar, edge cases & landscape backdrop check
            wide_shot = td / "wide.png"
            wimg = Image.new("RGB", (1280, 800), (250, 250, 250))
            ImageDraw.Draw(wimg).rectangle([120, 240, 760, 300], fill=(20, 20, 20))
            wimg.save(wide_shot)
            wide_shot.with_suffix(".json").write_text('{"highlight_box": [0.1, 0.3, 0.6, 0.38]}', encoding="utf-8")

            p_card_0 = article_clip.render_article_card(1080, 1920, source="Reuters", date_str="Dec 2026", screenshot_path=str(wide_shot), progress=0.0, style="ink")
            p_card_1 = article_clip.render_article_card(1080, 1920, source="Reuters", date_str="Dec 2026", screenshot_path=str(wide_shot), progress=1.0, style="ink")
            self.assertEqual(p_card_0.shape, (1920, 1080, 3))
            self.assertEqual(p_card_1.shape, (1920, 1080, 3))
            # Dark-slate backdrop on portrait top-left corner pixel
            self.assertEqual(tuple(int(x) for x in p_card_0[1, 1]), (18, 24, 36))
            # Push-in / highlighter sweep must change rendered pixels between progress 0.0 and 1.0
            self.assertFalse(np.array_equal(p_card_0, p_card_1))

            # Degenerate highlight_box, corner highlight_box, missing highlight_box, and malformed sidecar
            wide_shot.with_suffix(".json").write_text("{bad json", encoding="utf-8")
            p_no_hb = article_clip.render_article_card(1080, 1920, source="ISRO", screenshot_path=str(wide_shot), progress=0.5, style="ink")
            p_inv_hb = article_clip.render_article_card(1080, 1920, source="ISRO", screenshot_path=str(wide_shot), highlight_box=[0.8, 0.4, 0.2, 0.3], progress=0.5, style="ink")
            p_cor_hb = article_clip.render_article_card(1080, 1920, source="ISRO", screenshot_path=str(wide_shot), highlight_box=[0.7, 0.85, 0.98, 0.95], progress=0.8, style="ink")
            for arr in (p_no_hb, p_inv_hb, p_cor_hb):
                self.assertEqual(arr.shape, (1920, 1080, 3))

            # Already-portrait mobile capture crops cleanly to fill ~90% of portrait frame width
            mob_shot = td / "mobile.png"
            Image.new("RGB", (430, 932), (245, 245, 245)).save(mob_shot)
            p_mob = article_clip.render_article_card(1080, 1920, source="PIB", screenshot_path=str(mob_shot), progress=0.6, style="ink")
            self.assertEqual(p_mob.shape, (1920, 1080, 3))
            mob_white = np.where((p_mob[900, :, 0] > 235) & (p_mob[900, :, 1] > 235) & (p_mob[900, :, 2] > 235))[0]
            mob_width_pct = (mob_white[-1] - mob_white[0] + 1) / 1080.0 * 100.0
            self.assertGreaterEqual(mob_width_pct, 85.0, f"Mobile portrait card too narrow: {mob_width_pct:.1f}%")

            # Wide 1600x700 at progress=1.0 + very long source pill must stay inside frame (no edge clip)
            wide_1600 = td / "wide_1600.png"
            Image.new("RGB", (1600, 700), (255, 255, 255)).save(wide_1600)
            p_long = article_clip.render_article_card(
                1080, 1920,
                source="VERY LONG OFFICIAL GOVERNMENT AGENCY PRESS RELEASE",
                date_str="DECEMBER 22, 2026",
                screenshot_path=str(wide_1600),
                highlight_box=[0.1, 0.2, 0.9, 0.4],
                progress=1.0,
                style="ink",
            )
            # Rightmost column stays clean dark-slate background (shadow/border not clipped)
            self.assertEqual(tuple(int(x) for x in p_long[850, 1079]), (18, 24, 36))
            blue_mask = (p_long[:, :, 2] > 200) & (p_long[:, :, 0] < 80)
            self.assertTrue(blue_mask.any())
            _, bx = np.where(blue_mask)
            self.assertLess(int(bx.max()), 1070)

            # Out-of-bounds highlight_box must draw zero yellow stub pixels
            p_oob = article_clip.render_article_card(
                1080, 1920, source="TEST", screenshot_path=str(wide_shot),
                highlight_box=[1.2, 0.3, 1.3, 0.4], progress=0.8, style="ink",
            )
            yellow_stub = (p_oob[:, :, 0] > 230) & (p_oob[:, :, 1] > 200) & (p_oob[:, :, 2] < 120)
            self.assertEqual(int(yellow_stub.sum()), 0)

            # Chromium fallback path invokes --no-sandbox / --disable-dev-shm-usage and chains primary error
            from unittest import mock
            launch_calls = []

            class _FakePage:
                def goto(self, *a, **kw): pass
                def wait_for_timeout(self, *a): pass
                def evaluate(self, *a): return None
                def screenshot(self, path=None, **kw):
                    if path:
                        Image.new("RGB", (430, 932), (255, 255, 255)).save(path)
                    return b""

            class _FakeBrowser:
                def new_context(self, **kw):
                    return mock.MagicMock(new_page=lambda: _FakePage())
                def close(self): pass

            class _FakeChromium:
                def launch(self, **kw):
                    launch_calls.append(kw)
                    if len(launch_calls) == 1:
                        raise RuntimeError("primary launch failed")
                    return _FakeBrowser()

            class _FakePW:
                def __init__(self): self.chromium = _FakeChromium()
                def __enter__(self): return self
                def __exit__(self, *a): return False

            with mock.patch("playwright.sync_api.sync_playwright", _FakePW), mock.patch(
                "os.path.exists", side_effect=lambda p: p == "/usr/bin/google-chrome"
            ):
                article_clip.capture_article_screenshot("https://example.com", td / "fb.png", viewport_w=430, viewport_h=932)
            self.assertEqual(len(launch_calls), 2)
            self.assertEqual(launch_calls[1].get("executable_path"), "/usr/bin/google-chrome")
            self.assertIn("--no-sandbox", launch_calls[1].get("args", []))

            # If fallback also fails, original exception is chained via __cause__
            class _AlwaysFailChromium:
                def launch(self, **kw):
                    if "args" not in kw:
                        raise RuntimeError("root_primary_err")
                    raise RuntimeError("fallback_err")

            class _FailPW:
                def __init__(self): self.chromium = _AlwaysFailChromium()
                def __enter__(self): return self
                def __exit__(self, *a): return False

            with mock.patch("playwright.sync_api.sync_playwright", _FailPW):
                with self.assertRaises(RuntimeError) as ctx:
                    article_clip.capture_article_screenshot("https://example.com", td / "fb2.png")
                self.assertIn("root_primary_err", str(ctx.exception.__cause__))

            # Landscape ink backdrop remains warm cream
            l_card = article_clip.render_article_card(1280, 720, source="Reuters", screenshot_path=str(wide_shot), progress=0.5, style="ink")
            self.assertEqual(l_card.shape, (720, 1280, 3))
            self.assertEqual(tuple(int(x) for x in l_card[1, 1]), (242, 236, 214))

            # 4) Verify mix_audio render_music default bed_db=-20.0 / open_db=-14.5 / eq_dip_db=-4.0
            import soundfile as sf
            sr = mix_audio.SR
            tone = (0.2 * np.sin(2 * np.pi * 440 * np.arange(sr) / sr)).astype("float32")
            tone_wav = td / "tone.wav"
            sf.write(str(tone_wav), tone, sr)
            duck_on = np.ones(sr, dtype="float32")
            duck_off = np.zeros(sr, dtype="float32")
            bus_bed = mix_audio.render_music([{"file": str(tone_wav), "start": 0.0, "end": 1.0, "duck": True, "in_fade": 0.0, "out_fade": 0.0}], sr, duck_on, -15.0)
            bus_open = mix_audio.render_music([{"file": str(tone_wav), "start": 0.0, "end": 1.0, "duck": False, "in_fade": 0.0, "out_fade": 0.0}], sr, duck_off, -15.0)
            self.assertAlmostEqual(mix_audio.active_rms_db(bus_bed), -35.0, delta=0.5)
            self.assertAlmostEqual(mix_audio.active_rms_db(bus_open), -29.5, delta=0.5)

            tone_2k = (0.2 * np.sin(2 * np.pi * 2200 * np.arange(sr) / sr)).astype("float32")
            tone_2k_wav = td / "tone_2k.wav"
            sf.write(str(tone_2k_wav), tone_2k, sr)
            bus_2k = mix_audio.render_music([{"file": str(tone_2k_wav), "start": 0.0, "end": 1.0, "duck": True, "in_fade": 0.0, "out_fade": 0.0}], sr, duck_on, -15.0)
            self.assertAlmostEqual(mix_audio.active_rms_db(bus_2k), -39.0, delta=0.8)

    def test_dslr_motion_cards_dof_blur_and_change_upgrades(self):
        from unittest import mock
        import cv2
        # 1) Camera angles & style="dslr" defaults / backward compatibility
        self.assertIn("OTS_BACK_OF_HEAD", render_geo.VALID_CAMERA_ANGLES)
        self.assertIn("CUTAWAY_CROSS_SECTION", render_geo.VALID_CAMERA_ANGLES)
        self.assertIn("dslr", render_geo.VALID_STYLES)
        for st in ("dslr", "ink", "style1", "style3"):
            bp_st = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 2.0},
                "scenes": [{"id": "s0", "start": 0.0, "end": 2.0, "type": "map", "style": st}],
            }
            self.assertEqual(render_geo.validate_blueprint(bp_st), [], f"style={st} rejected")
        bp_default_style = {
            "meta": {"size": [1920, 1080], "fps": 30, "runtime_s": 2.0},
            "scenes": [{"id": "s0", "start": 0.0, "end": 2.0, "type": "map"}],
        }
        self.assertEqual(render_geo.validate_blueprint(bp_default_style), [])
        bp_bad_style = {
            "meta": {"size": [1920, 1080], "fps": 30, "runtime_s": 2.0},
            "scenes": [{"id": "s0", "start": 0.0, "end": 2.0, "type": "map", "style": "watercolor"}],
        }
        self.assertTrue(any("invalid style" in e.lower() for e in render_geo.validate_blueprint(bp_bad_style)))

        # 2) Kinetic 0-3s cold open check on Shorts
        static_short = {
            "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0},
            "scenes": [
                {"id": "s0", "start": 0.0, "end": 2.0, "type": "cutout", "plate": "p1.png"},
                {"id": "s1", "start": 2.0, "end": 5.0, "type": "map"},
                {"id": "s2", "start": 5.0, "end": 8.0, "type": "map"},
            ],
        }
        self.assertTrue(any("kinetic cold open" in e.lower() for e in render_geo.validate_blueprint(static_short)))

        # Allow camera.keys (incl. punch-in-and-out 1.0->1.4->1.0), cards, fx, or stat_card
        for opener in (
            {"id": "s0", "start": 0.0, "end": 2.0, "type": "cutout", "plate": "p1.png", "camera": {"keys": [{"t": 0.0, "zoom": 1.0}, {"t": 1.0, "zoom": 1.4}, {"t": 2.0, "zoom": 1.0}]}},
            {"id": "s0", "start": 0.0, "end": 2.0, "type": "cutout", "plate": "p1.png", "camera": {"keys": [{"t": 0.0, "zoom": 1.1, "focus_target": "a:head"}, {"t": 2.0, "zoom": 1.1, "focus_target": "b:center"}]}},
            {"id": "s0", "start": 0.0, "end": 2.0, "type": "cutout", "plate": "p1.png", "cards": [{"kind": "price_tag", "price": "$5B", "at": 0.0, "dur": 1.5}]},
            {"id": "s0", "start": 0.0, "end": 2.0, "type": "cutout", "plate": "p1.png", "fx": [{"kind": "pointer_label", "text": "KEY", "start": 0.0, "end": 1.5}]},
            {"id": "s0", "start": 0.0, "end": 2.0, "type": "cutout", "plate": "p1.png", "stat_card": {"value": "$5B", "label": "DEAL", "anchor": "top-right"}},
        ):
            bp_ok = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0},
                "scenes": [
                    opener,
                    {"id": "s1", "start": 2.0, "end": 5.0, "type": "map"},
                    {"id": "s2", "start": 5.0, "end": 8.0, "type": "map"},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(bp_ok), [], f"opener rejected: {opener}")

        # 3) Mandatory ai_loop floor removed & ai_loop scene type hard-banned in v2
        short_no_loop_v2 = {
            "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 45.0},
            "scenes": [
                {"id": "l1", "start": 0.0, "end": 3.0, "type": "map"},
            ],
        }
        self.assertEqual(render_geo.validate_blueprint(short_no_loop_v2), [])

        long_180_no_loop = {
            "meta": {"size": [1920, 1080], "fps": 30, "runtime_s": 180.0},
            "scenes": [
                {"id": "l1", "start": 0.0, "end": 3.0, "type": "map"},
                {"id": "l2", "start": 3.0, "end": 6.0, "type": "map"},
            ],
        }
        self.assertEqual(render_geo.validate_blueprint(long_180_no_loop), [])

        banned_loop_bp = {
            "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 3.0},
            "scenes": [
                {"id": "bad1", "start": 0.0, "end": 3.0, "type": "ai_loop", "clip_path": "l1.mp4"},
            ],
        }
        banned_errs = render_geo.validate_blueprint(banned_loop_bp)
        self.assertTrue(any("disabled in v2" in e.lower() for e in banned_errs), banned_errs)
        with self.assertRaises(ValueError):
            render_geo._render_scene_rgb(
                {"id": "bad1", "start": 0.0, "end": 3.0, "type": "ai_loop", "clip_path": "l1.mp4"},
                0.5, 640, 360, 15, render_geo._find_font_path(), {}, {}, {}, None,
            )

        # 4) plate_blur: "auto" (sigma=4.8 vs 0.0) & edge-case values
        rng_img = np.zeros((128, 128, 3), dtype=np.uint8)
        rng_img[:, 64:] = 255
        expected_48 = cv2.GaussianBlur(rng_img, (0, 0), sigmaX=4.8, sigmaY=4.8)
        self.assertTrue(np.array_equal(
            procedural_fx.apply_subject_dof_blur(rng_img, {"plate_blur": "auto"}, [{"leader": "envoy"}]),
            expected_48,
        ))
        self.assertTrue(np.array_equal(
            procedural_fx.apply_subject_dof_blur(rng_img, {}, [{"leader": "envoy"}]),
            expected_48,
        ))
        self.assertTrue(np.array_equal(
            procedural_fx.apply_subject_dof_blur(rng_img, {"plate_blur": "auto"}, []),
            rng_img,
        ))
        for off_val in ("none", "NONE", " off ", "off", "false", "no", "disabled", "", None, False, True, 0, "0", -2.5, "-4.0", float("nan")):
            res = procedural_fx.apply_subject_dof_blur(rng_img, {"plate_blur": off_val}, [{"leader": "envoy"}])
            self.assertTrue(np.array_equal(res, rng_img), f"plate_blur={off_val!r} should leave plate sharp")
        num_str_blur = procedural_fx.apply_subject_dof_blur(rng_img, {"plate_blur": "2.5"}, [])
        self.assertTrue(np.array_equal(num_str_blur, cv2.GaussianBlur(rng_img, (0, 0), sigmaX=2.5, sigmaY=2.5)))
        # Invalid non-numeric garbage string raises ValueError loudly
        with self.assertRaises(ValueError):
            procedural_fx.apply_subject_dof_blur(rng_img, {"plate_blur": "bogus"}, [])

        # Verify omitted plate_blur triggers auto-DoF inside render_geo._render_scene_rgb
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            plate_p = td / "sharp_plate.png"
            arr_p = np.zeros((360, 640, 3), dtype=np.uint8)
            arr_p[:, 320:] = 240
            Image.fromarray(arr_p).save(plate_p)
            cut_p = td / "tiny.png"
            Image.new("RGBA", (20, 20), (255, 0, 0, 255)).save(cut_p)
            font_path = render_geo._find_font_path()
            rgb_sharp = render_geo._render_scene_rgb(
                {"id": "s_sharp", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr", "plate": str(plate_p), "actors": []},
                0.5, 640, 360, 30, font_path, {}, {}, {}, None,
            )
            rgb_auto = render_geo._render_scene_rgb(
                {"id": "s_blur", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr", "plate": str(plate_p),
                 "actors": [{"leader": "envoy", "image_path": str(cut_p), "x": 0.1, "y": 0.9, "height_frac": 0.1}]},
                0.5, 640, 360, 30, font_path, {}, {}, {}, None,
            )
            # Edge at x=320 must stay sharp when actors=[] and blur when actor is present
            self.assertEqual(int(rgb_sharp[50, 319, 0]), 0)
            self.assertEqual(int(rgb_sharp[50, 320, 0]), 240)
            self.assertGreater(int(rgb_auto[50, 319, 0]), 20)
            self.assertLess(int(rgb_auto[50, 320, 0]), 220)

            # Verify split panels also apply auto-DoF per panel (left has actor -> blurred, right actors=[] -> sharp)
            rgb_split_dof = render_geo._render_scene_rgb(
                {
                    "id": "s_split_dof", "start": 0.0, "end": 2.0, "type": "split", "style": "dslr",
                    "left": {"plate": str(plate_p), "actors": [{"leader": "envoy", "image_path": str(cut_p), "x": 0.2, "y": 0.9, "height_frac": 0.1}]},
                    "right": {"plate": str(plate_p), "actors": []},
                },
                0.5, 640, 360, 30, font_path, {}, {}, {}, None,
            )
            # In a 640-wide split, each 320px panel crops plate center (edge sits at panel x=160 -> canvas x=160 left, x=480 right)
            self.assertGreater(int(rgb_split_dof[50, 159, 0]), 20)
            self.assertLess(int(rgb_split_dof[50, 160, 0]), 220)
            self.assertEqual(int(rgb_split_dof[50, 479, 0]), 0)
            self.assertEqual(int(rgb_split_dof[50, 480, 0]), 240)
            # Per-panel plate_blur: 0 overrides auto-DoF on left panel
            rgb_split_override = render_geo._render_scene_rgb(
                {
                    "id": "s_split_ovr", "start": 0.0, "end": 2.0, "type": "split", "style": "dslr",
                    "left": {"plate": str(plate_p), "plate_blur": 0, "actors": [{"leader": "envoy", "image_path": str(cut_p), "x": 0.2, "y": 0.9, "height_frac": 0.1}]},
                    "right": {"plate": str(plate_p), "actors": []},
                },
                0.5, 640, 360, 30, font_path, {}, {}, {}, None,
            )
            self.assertEqual(int(rgb_split_override[50, 159, 0]), 0)
            self.assertEqual(int(rgb_split_override[50, 160, 0]), 240)

            # 5) motion_cards rendering inside render_geo._render_scene_rgb at 1080x1920 & 1920x1080 ("kind" & "type")
            # Uses REAL motion_cards.py schemas (not fallback defaults)
            card_specs = [
                ("doc_card", {"title": "CONTRACT", "lines": ["S-400 DELIVERY", "PAUSED"], "annotations": [{"type": "underline", "line_idx": 0, "at": 0.1}, {"type": "strikethrough", "line_idx": 1, "replace_with": "CANCELLED", "at": 0.1}], "at": 0.0, "dur": 2.0}),
                ("price_tag", {"text": "$5.4B", "strike_at": 0.1, "new_text": "$0", "replace_at": 0.2, "at": 0.0, "dur": 2.0}),
                ("flip_counter", {"from_val": 100, "to_val": 540, "prefix": "$", "suffix": "M", "label": "LOSS", "at": 0.0, "dur": 1.5}),
                ("calendar_flip", {"mode": "row", "label": "MAY", "values": ["1", "2", "3"], "step_dt": 0.1, "at": 0.0, "dur": 2.0}),
                ("calendar_grid", {"month": "SEPTEMBER 2026", "highlight_days": [5, 12], "cross_out_days": [19], "at": 0.0, "dur": 2.0}),
                ("phone_ui", {"app_title": "CENTRAL BANK ALERT SYSTEM", "balance": {"label": "RESERVES", "from_val": 600, "to_val": 420, "prefix": "$", "suffix": "B", "badge_text": "-30%", "badge_at": 0.2, "dur": 0.4}, "messages": [{"text": "SWIFT access suspended immediately", "at": 0.1}], "at": 0.0, "dur": 2.0}),
                ("vs_split", {"left_title": "UNITED STATES", "right_title": "RUSSIAN FEDERATION", "at": 0.0, "dur": 2.0}),
                ("ink_markup", {"shape": "circle", "at": 0.0, "dur": 2.0}),
            ]
            for (W, H) in ((1080, 1920), (1920, 1080)):
                sub_safe_y = int(H * (0.76 if H > W else 0.88))
                base_bg = render_geo._render_scene_rgb(
                    {"id": "bg", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr"},
                    0.6, W, H, 30, font_path, {}, {}, {}, None,
                )
                for cname, cbody in card_specs:
                    for keyname in ("kind", "type"):
                        c = dict(cbody)
                        c[keyname] = cname
                        fr = render_geo._render_scene_rgb(
                            {"id": "mc", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr", "cards": [c]},
                            0.6, W, H, 30, font_path, {}, {}, {}, None,
                        )
                        diff = np.any(fr != base_bg, axis=2)
                        self.assertGreater(int(diff.sum()), 500, f"{W}x{H} {keyname}={cname} rendered empty")
                        ys, xs = np.where(diff)
                        self.assertGreater(int(ys.min()), 0, f"{W}x{H} {keyname}={cname} clipped top")
                        self.assertLess(int(ys.max()), sub_safe_y, f"{W}x{H} {keyname}={cname} entered subtitle zone ({ys.max()}>={sub_safe_y})")
                        self.assertGreater(int(xs.min()), 0, f"{W}x{H} {keyname}={cname} clipped left")
                        self.assertLess(int(xs.max()), W - 1, f"{W}x{H} {keyname}={cname} clipped right")

            # Regression: vs_split long titles must NOT overflow outside the card box at 1080x1920
            bg_1080 = render_geo._render_scene_rgb({"id": "bg", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr"}, 0.6, 1080, 1920, 30, font_path, {}, {}, {}, None)
            vs_notitle = render_geo._render_scene_rgb({"id": "v0", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr", "cards": [{"kind": "vs_split", "at": 0.0, "dur": 2.0}]}, 0.6, 1080, 1920, 30, font_path, {}, {}, {}, None)
            vs_longtitle = render_geo._render_scene_rgb({"id": "v1", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr", "cards": [{"kind": "vs_split", "left_title": "UNITED STATES", "right_title": "RUSSIAN FEDERATION", "at": 0.0, "dur": 2.0}]}, 0.6, 1080, 1920, 30, font_path, {}, {}, {}, None)
            _, xs_nt = np.where(np.any(vs_notitle != bg_1080, axis=2))
            _, xs_lt = np.where(np.any(vs_longtitle != bg_1080, axis=2))
            self.assertGreaterEqual(int(xs_lt.min()), int(xs_nt.min()), "vs_split left title overflowed card box")
            self.assertLessEqual(int(xs_lt.max()), int(xs_nt.max()), "vs_split right title overflowed card box")

            # Opt-in effect_3d=True smoke check inside render_geo._render_scene_rgb
            for cname, cbody in (card_specs[0], card_specs[1], card_specs[6]):
                c3d = dict(cbody, kind=cname, effect_3d=True)
                fr3d = render_geo._render_scene_rgb(
                    {"id": "mc3d", "start": 0.0, "end": 2.0, "type": "cutout", "style": "dslr", "cards": [c3d]},
                    0.6, 1080, 1920, 30, font_path, {}, {}, {}, None,
                )
                ys3, xs3 = np.where(np.any(fr3d != bg_1080, axis=2))
                self.assertGreater(int(len(ys3)), 500)
                self.assertLess(int(ys3.max()), int(1920 * 0.76))
                self.assertGreater(int(xs3.min()), 0)
                self.assertLess(int(xs3.max()), 1079)

            # Direct motion_cards.draw_motion_card + derive_card_events work with "type" alias too
            direct_canvas = np.full((360, 640, 3), 25, dtype=np.uint8)
            render_geo.motion_cards.draw_motion_card(
                direct_canvas, {"type": "price_tag", "text": "$5B", "at": 0.0, "dur": 2.0},
                0.5, font_path, {}, {}, {}, (1.0, 0.5, 0.5), 640, 360,
            )
            self.assertGreater(int(np.any(direct_canvas != 25, axis=2).sum()), 200)
            ev_alias = render_geo.motion_cards.derive_card_events({
                "meta": {"fps": 30},
                "scenes": [{"id": "s0", "start": 0.0, "end": 2.0, "dur": 2.0, "cards": [{"type": "price_tag", "at": 0.2}]}],
            })
            self.assertTrue(any(e.get("note") == "price_tag" for e in ev_alias), ev_alias)

            # Validator rejects unknown card kind/type typos instead of silently drawing nothing
            errs_bad_card = render_geo.validate_blueprint({
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 2.0},
                "scenes": [{"id": "c0", "start": 0.0, "end": 2.0, "type": "cutout", "cards": [{"kind": "doc_crad"}]}],
            })
            self.assertTrue(any("invalid kind/type" in e.lower() for e in errs_bad_card), errs_bad_card)

            # Explicit error if scene defines cards while motion_cards is unavailable
            with mock.patch.object(render_geo, "motion_cards", None):
                errs_no_mc = render_geo.validate_blueprint({
                    "meta": {"size": [640, 360], "fps": 15, "runtime_s": 2.0},
                    "scenes": [{"id": "c1", "start": 0.0, "end": 2.0, "type": "cutout", "cards": [{"kind": "doc_card"}]}],
                })
                self.assertTrue(any("motion_cards" in e for e in errs_no_mc))
                with self.assertRaises(RuntimeError):
                    render_geo._render_scene_rgb(
                        {"id": "c1", "start": 0.0, "end": 2.0, "type": "cutout", "cards": [{"kind": "doc_card"}]},
                        0.5, 640, 360, 15, font_path, {}, {}, {}, None,
                    )

            # dslr map & article render cleanly with dark editorial palette
            dslr_map = render_geo.map_engine.render_map_frame(640, 360, [66, 22, 84, 38], highlights={"IND": "#F59E0B"}, style="dslr")
            self.assertEqual(dslr_map.shape, (360, 640, 3))
            dslr_shot = td / "shot.png"
            Image.new("RGB", (800, 500), (245, 245, 245)).save(dslr_shot)
            dslr_art = article_clip.render_article_card(1280, 720, source="Reuters", screenshot_path=str(dslr_shot), progress=0.5, style="dslr")
            self.assertEqual(tuple(int(x) for x in dslr_art[1, 1]), (18, 24, 36))


    def test_strip_for_flow_removes_map_hyperframe_article_lines(self):
        import json
        import subprocess
        import strip_for_flow
        sample = (
            "[HOST] Opening hook line for Google Flow.\n"
            "[MAP: bbox=66,22,84,38 | highlight=IND:#F59E0B]\n"
            "[HOST] Yeh line animated map par chalegi.\n"
            "[HYPERFRAME: flip_counter | $2.3B]\n"
            "[HOST] Yeh line motion graphic par chalegi.\n"
            "[ARTICLE: Reuters | Dec 2026 | Deal Signed]\n"
            "[HOST] Yeh line real Playwright article par chalegi.\n"
            "[HOST] Closing visual line for Google Flow.\n"
        )
        flow_txt, entries = strip_for_flow.strip_script_for_flow(sample)
        lines = [ln for ln in flow_txt.splitlines() if ln.strip()]
        self.assertEqual(lines, [
            "Opening hook line for Google Flow.",
            "Closing visual line for Google Flow.",
        ])
        self.assertEqual([e["kind"] for e in entries], ["MAP", "HYPERFRAME", "ARTICLE"])

        # Edge cases: consecutive standalone cues, multi-inline, standalone+inline, cue-only [HOST] line,
        # [VOICE:] + Devanagari, comments/blanks, and trailing orphan cue at EOF.
        edge_sample = (
            "# Script header comment\n\n"
            "[HOST] भारत ने बड़ा फैसला लिया।\n"
            "[MAP: bbox=66,22,84,38]\n"
            "[HYPERFRAME: flip_counter | $2.3B]\n"
            "[VOICE: analyst] Yeh line dono cues se covered hai.\n"
            "[HOST] [MAP: bbox=1,2,3,4] [ARTICLE: Reuters | Dec 2026 | Deal] Inline multi cue line.\n"
            "[MOTION: quote_vs_calendar | 2026]\n"
            "[HOST] [ARTICLE: Mint | Dec 2026 | Rate] Combined standalone and inline.\n"
            "[HOST] [MAP: bbox=10,20,30,40]\n"
            "[HOST] Cue-only tag line claimed this sentence.\n"
            "[HOST] Final Flow visual line!\n"
            "[ARTICLE: PTI | Dec 2026 | Trailing]\n"
        )
        edge_flow, edge_entries = strip_for_flow.strip_script_for_flow(edge_sample)
        self.assertEqual(
            [ln for ln in edge_flow.splitlines() if ln.strip()],
            ["भारत ने बड़ा फैसला लिया।", "Final Flow visual line!"],
        )
        self.assertEqual(
            [e["kind"] for e in edge_entries],
            ["MAP", "HYPERFRAME", "MAP", "ARTICLE", "HYPERFRAME", "ARTICLE", "MAP", "ARTICLE"],
        )
        self.assertEqual(edge_entries[-1]["spoken_line"], "")
        self.assertIsNone(edge_entries[-1]["line"])

        # Empty & comments-only inputs
        self.assertEqual(strip_for_flow.strip_script_for_flow(""), ("", []))
        self.assertEqual(strip_for_flow.strip_script_for_flow("# comment\n  \n"), ("", []))

        # CLI --out and --manifest end-to-end
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            sp = td / "script.txt"
            out_p = td / "script_for_flow.txt"
            man_p = td / "special_visuals_map.json"
            sp.write_text(sample, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "strip_for_flow.py"), str(sp), "--out", str(out_p), "--manifest", str(man_p)],
                capture_output=True, text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(out_p.read_text(encoding="utf-8"), flow_txt)
            self.assertEqual(json.loads(man_p.read_text(encoding="utf-8")), entries)

if __name__ == "__main__":
    unittest.main()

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

    def test_asset_qc_plates_only_and_removed_legacy_files(self):
        self.assertFalse((ROOT / "engine" / "cast_manager.py").exists())
        self.assertFalse((ROOT / "engine" / "chroma.py").exists())
        self.assertFalse((ROOT / "tools" / "merge_vo.py").exists())
        self.assertTrue((ROOT / "tools" / "watermark_remover.py").is_file())
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            plates_d = td / "proj" / "plates"
            plates_d.mkdir(parents=True)
            im = Image.new("RGB", (320, 180), (40, 80, 120))
            im.save(plates_d / "01_scene.png")
            qc_rep = asset_qc.build_qc_sheets(None, str(td / "proj"), str(td / "qc"))
            self.assertEqual(qc_rep["plates_count"], 1)
            self.assertNotIn("qc_cutouts", qc_rep)
            self.assertTrue(Path(qc_rep["qc_plates"]).is_file())

    def test_lint_exempts_weapon_designations_and_fiscal_years(self):
        src = "- https://a.example/1\n- https://b.example/2\n"
        ok_lines = [
            "[HOST] Turkey ka S-400 aur F-35 deal $2.5B mein atak gaya.\n",
            "[HOST] Fiscal year 2024-25 mein exports 14% badhe.\n",
            "[HOST] FY 2024-25 mein defence budget $75B raha.\n",
            "[HOST] J-10CE, Su-30MKI, MiG-29, HQ-9 aur MQ-9B 2025-26 mein deliver honge.\n",
            "[HOST] 1999-00 ke baad C-130J aur P-8I fleet $3B tak pahunchi.\n",
        ]
        for ln in ok_lines:
            self.assertEqual(lint_script.lint_script_text(ln, src), [], f"False positive on: {ln}")
        still_bad = [
            "[HOST] In 2024-25 India spent $41B and $12B.\n",
            "[HOST] On 2026-12-17 India paid $41B.\n",
            "[HOST] In Dec-2026 India paid $41B.\n",
            "[HOST] In mid-2026 India paid $41B.\n",
            "[HOST] Between 1987-2026 India spent $5B.\n",
            "[HOST] Top-5 economy spent $5B.\n",
            "[HOST] S-400 cost $5B in 2019.\n",
        ]
        for ln in still_bad:
            errs = lint_script.lint_script_text(ln, src)
            self.assertTrue(any("Anti-Fact-Dump" in e for e in errs), f"Expected failure on: {ln} (got {errs})")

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
                    {"id": "s1", "start": 0.0, "end": 2.0, "type": "image", "style": "style1", "plate": "p1.png"},
                    {"id": "s2", "start": 2.0, "end": 4.5, "type": "image", "style": "default", "plate": "p1.png"},
                    {"id": "s3", "start": 4.5, "end": 6.0, "type": "image", "style": "default", "plate": "p1.png", "camera_angle": "OTS"},
                    {"id": "s4", "start": 6.0, "end": 11.0, "type": "image", "style": "default"},
                    {"id": "s4b", "start": 11.0, "end": 12.5, "type": "image", "style": "default"},
                    {"id": "s5", "start": 12.5, "end": 14.5, "type": "article", "style": "ink", "source": "ISRO"},
                    {"id": "s6", "start": 14.5, "end": 16.5, "type": "clip", "style": "default", "clip_path": "missing.mp4"},
                    {"id": "s7", "start": 16.5, "end": 18.0, "type": "cutout", "style": "default"},
                    {"id": "s8", "start": 18.0, "end": 20.0, "type": "ai_loop", "style": "default"},
                ],
            }
            errs = render_geo.validate_blueprint(bad_bp, check_files=True)
            self.assertTrue(any("2.0s" in e for e in errs))
            self.assertTrue(any("4.0s" in e for e in errs))
            self.assertTrue(any("screenshot_path" in e for e in errs))
            self.assertTrue(any("disabled" in e.lower() for e in errs))
            self.assertTrue(any("cutout" in e.lower() and "removed" in e.lower() for e in errs))
            self.assertTrue(any("anti-repetition" in e.lower() for e in errs))
            self.assertTrue(any("back-to-back duplicate" in e.lower() for e in errs))
            self.assertTrue(any("blank-grid cap" in e.lower() for e in errs))
            self.assertTrue(any("missing plate file" in e.lower() for e in errs))
            self.assertTrue(any("invalid style" in e.lower() for e in errs))

            # Hard <= 20.0s total combined Playwright article cap
            art_over_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 22.0},
                "scenes": [
                    {"id": "a1", "start": 0.0, "end": 5.5, "type": "article", "source": "S1", "screenshot_path": str(real_shot)},
                    {"id": "a2", "start": 5.5, "end": 11.0, "type": "article", "source": "S2", "screenshot_path": str(real_shot)},
                    {"id": "a3", "start": 11.0, "end": 16.5, "type": "article", "source": "S3", "screenshot_path": str(real_shot)},
                    {"id": "a4", "start": 16.5, "end": 22.0, "type": "article", "source": "S4", "screenshot_path": str(real_shot)},
                ],
            }
            self.assertTrue(any("article screen-time cap" in e.lower() for e in render_geo.validate_blueprint(art_over_bp)))

            art_ok_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 20.0},
                "scenes": [
                    {"id": "a1", "start": 0.0, "end": 5.0, "type": "article", "source": "S1", "screenshot_path": str(real_shot)},
                    {"id": "a2", "start": 5.0, "end": 10.0, "type": "article", "source": "S2", "screenshot_path": str(real_shot)},
                    {"id": "a3", "start": 10.0, "end": 15.0, "type": "article", "source": "S3", "screenshot_path": str(real_shot)},
                    {"id": "a4", "start": 15.0, "end": 20.0, "type": "article", "source": "S4", "screenshot_path": str(real_shot)},
                ],
            }
            self.assertEqual(render_geo.validate_blueprint(art_ok_bp), [])

            cap_bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 12.0},
                "scenes": [
                    {"id": "c1", "start": 0.0, "end": 1.8, "type": "image", "plate": "sp1.png"},
                    {"id": "c2", "start": 1.8, "end": 3.6, "type": "image", "plate": "sp1.png", "camera_angle": "OTS"},
                    {"id": "c3", "start": 3.6, "end": 5.4, "type": "split", "left": {"plate": "sp1.png"}, "right": {"plate": "sp2.png"}},
                    {"id": "c4", "start": 5.4, "end": 7.2, "type": "map"},
                    {"id": "c5", "start": 7.2, "end": 9.0, "type": "article", "source": "ISRO", "screenshot_path": str(real_shot)},
                ],
            }
            self.assertTrue(any("including split panels" in e.lower() for e in render_geo.validate_blueprint(cap_bp)))

            plate_png = td / "scene_01.png"
            Image.new("RGB", (640, 360), (45, 75, 115)).save(plate_png)
            bp = {
                "meta": {"size": [640, 360], "fps": 15, "runtime_s": 3.0},
                "scenes": [
                    {
                        "id": "s01", "start": 0.0, "end": 1.0, "type": "map",
                        "headline": "HOTSPOT", "bbox_start": [66, 22, 84, 38], "bbox_end": [68, 24, 82, 37],
                        "highlights": {"IND": "#F59E0B", "PAK": "#EF4444"},
                        "routes": [{"from": [77.2, 28.6], "to": [76.1, 34.55], "color": "#2563EB"}],
                        "pins": [{"lon": 76.1, "lat": 34.55, "label": "Kargil"}],
                        "transition_out": {"type": "blur_cut", "dur": 0.2},
                    },
                    {
                        "id": "s02", "start": 1.0, "end": 2.0, "type": "article",
                        "source": "ISRO", "date": "May 29, 2023",
                        "screenshot_path": str(real_shot), "highlight_box": [0.1, 0.3, 0.8, 0.4],
                        "transition_out": {"type": "whip_pan", "dur": 0.2},
                    },
                    {
                        "id": "s03", "start": 2.0, "end": 3.0, "type": "image", "plate": str(plate_png),
                        "headline": "KEY SHIFT",
                        "camera": {"keys": [{"t": 0.0, "zoom": 1.0, "pan": [0.5, 0.5]}, {"t": 0.9, "zoom": 1.4, "pan": [0.52, 0.48]}]},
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

    def test_portrait_article_motion_cards_audio_defaults_and_presets(self):
        import json
        from unittest import mock
        import cv2
        import soundfile as sf

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            # 1) Legacy styles rejected in render_geo and map_engine
            for bad_st in ("dslr", "style1", "style2", "style3"):
                errs = render_geo.validate_blueprint({
                    "meta": {"size": [1920, 1080], "fps": 30, "runtime_s": 2.0},
                    "scenes": [{"id": "s0", "start": 0.0, "end": 2.0, "type": "map", "style": bad_st}],
                })
                self.assertTrue(any("invalid style" in e.lower() for e in errs), f"{bad_st} should be rejected")

            # 2) Kinetic 0-3s cold open check on Shorts
            static_short = {
                "meta": {"size": [1080, 1920], "fps": 30, "runtime_s": 40.0},
                "scenes": [
                    {"id": "s0", "start": 0.0, "end": 2.0, "type": "image", "plate": "p1.png"},
                    {"id": "s1", "start": 2.0, "end": 5.0, "type": "map"},
                ],
            }
            self.assertTrue(any("kinetic cold open" in e.lower() for e in render_geo.validate_blueprint(static_short)))

            # 3) Explicit numeric plate_blur works; default / auto stays sharp
            sharp = np.zeros((128, 128, 3), dtype=np.uint8)
            sharp[:, 64:] = 255
            self.assertTrue(np.array_equal(procedural_fx.apply_subject_dof_blur(sharp, {}), sharp))
            self.assertTrue(np.array_equal(procedural_fx.apply_subject_dof_blur(sharp, {"plate_blur": "auto"}), sharp))
            num_blur = procedural_fx.apply_subject_dof_blur(sharp, {"plate_blur": 2.5})
            self.assertTrue(np.array_equal(num_blur, cv2.GaussianBlur(sharp, (0, 0), sigmaX=2.5, sigmaY=2.5)))

            # 4) Motion cards render cleanly (and comic_bubble is removed)
            self.assertNotIn("comic_bubble", render_geo.motion_cards.CARD_KINDS)
            font_path = render_geo._find_font_path()
            base_bg = render_geo._render_scene_rgb({"id": "bg", "start": 0.0, "end": 2.0, "type": "image"}, 0.6, 1080, 1920, 30, font_path, {}, {})
            for cname, cbody in (
                ("doc_card", {"title": "CONTRACT", "lines": ["S-400 DELIVERY", "PAUSED"], "at": 0.0, "dur": 2.0}),
                ("price_tag", {"text": "$5.4B", "strike_at": 0.1, "new_text": "$0", "replace_at": 0.2, "at": 0.0, "dur": 2.0}),
                ("flip_counter", {"from_val": 100, "to_val": 540, "prefix": "$", "suffix": "M", "label": "LOSS", "at": 0.0, "dur": 1.5}),
                ("phone_ui", {"app_title": "CENTRAL BANK ALERT", "messages": [{"text": "SWIFT suspended", "at": 0.1}], "at": 0.0, "dur": 2.0}),
                ("vs_split", {"left_title": "UNITED STATES", "right_title": "RUSSIAN FEDERATION", "at": 0.0, "dur": 2.0}),
                ("ink_markup", {"shape": "circle", "at": 0.0, "dur": 2.0}),
            ):
                fr = render_geo._render_scene_rgb({"id": "mc", "start": 0.0, "end": 2.0, "type": "image", "cards": [dict(cbody, kind=cname)]}, 0.6, 1080, 1920, 30, font_path, {}, {})
                self.assertGreater(int(np.any(fr != base_bg, axis=2).sum()), 500, cname)

            # 5) Portrait article card tight-crop + landscape warm cream backdrop
            wide_shot = td / "wide.png"
            wimg = Image.new("RGB", (1280, 800), (250, 250, 250))
            ImageDraw.Draw(wimg).rectangle([120, 240, 760, 300], fill=(20, 20, 20))
            wimg.save(wide_shot)
            wide_shot.with_suffix(".json").write_text('{"highlight_box": [0.1, 0.3, 0.6, 0.38]}', encoding="utf-8")
            p0 = article_clip.render_article_card(1080, 1920, source="Reuters", screenshot_path=str(wide_shot), progress=0.0)
            p1 = article_clip.render_article_card(1080, 1920, source="Reuters", screenshot_path=str(wide_shot), progress=1.0)
            self.assertEqual(tuple(int(x) for x in p0[1, 1]), (18, 24, 36))
            self.assertFalse(np.array_equal(p0, p1))
            l_card = article_clip.render_article_card(1280, 720, source="Reuters", screenshot_path=str(wide_shot), progress=0.5)
            self.assertEqual(tuple(int(x) for x in l_card[1, 1]), (242, 236, 214))

            # 6) mix_audio default bed_db=-20 / open_db=-14.5 / eq_dip_db=-4.0
            sr = mix_audio.SR
            tone = (0.2 * np.sin(2 * np.pi * 440 * np.arange(sr) / sr)).astype("float32")
            tone_wav = td / "tone.wav"
            sf.write(str(tone_wav), tone, sr)
            bus_bed = mix_audio.render_music([{"file": str(tone_wav), "start": 0.0, "end": 1.0, "duck": True, "in_fade": 0.0, "out_fade": 0.0}], sr, np.ones(sr, dtype="float32"), -15.0)
            self.assertAlmostEqual(mix_audio.active_rms_db(bus_bed), -35.0, delta=0.5)

            # 7) Preset deduplication: only themes/ remains under motion_design/presets/
            preset_dirs = sorted(x.name for x in (ROOT / "motion_design" / "presets").iterdir() if x.is_dir())
            self.assertEqual(preset_dirs, ["themes"])
            self.assertEqual(len(list((ROOT / "motion_design" / "presets" / "themes").iterdir())), 4)

            # 8) audio_library/manifest.json cleaned (88 kebab-case entries, zero vocals/memes/duplicates, heartbeats in foley/)
            import re as _re
            man = json.loads((ROOT / "audio_library" / "manifest.json").read_text(encoding="utf-8-sig"))
            self.assertEqual(len(man), 88)
            ids = {e["id"] for e in man}
            self.assertNotIn("fast_swoosh2", ids)
            self.assertNotIn("failhorn", ids)
            self.assertNotIn("cartoon_wink_magic_sparkle", ids)
            self.assertNotIn("metal_clang_meme", ids)
            self.assertNotIn("meme_thud_sound", ids)
            self.assertNotIn("comedy_light_mood", ids)
            self.assertIn("success_music", ids)
            self.assertIn("success_no_sleep_hiphop", ids)
            self.assertFalse(any(e.get("has_vocals") for e in man))
            for e in man:
                p_rel = e["path"]
                self.assertFalse(p_rel.startswith("audio_library/vocals/"), p_rel)
                stem = Path(p_rel).stem
                self.assertRegex(stem, _re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$"), p_rel)
            hb = next(e for e in man if e["id"] == "heart_beat")
            hbf = next(e for e in man if e["id"] == "heartbeat_with_flatline")
            self.assertEqual(hb["path"], "audio_library/foley/heart-beat.mp3")
            self.assertEqual(hbf["path"], "audio_library/foley/heartbeat-with-flatline.mp3")
            self.assertNotIn("music", hb["tags"])
            self.assertNotIn("music", hbf["tags"])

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

    def test_bugfix_regressions(self):
        import inspect
        import subprocess
        import strip_for_flow

        # 1) tts_scrub strips [HYPERFRAME:] and [MOTION:] including nested brackets
        scrubbed = tts_scrub.scrub_for_tts(
            "[HOST] Before [HYPERFRAME: chart | bbox=[10,20,30,40]] middle [MOTION: counter | $5B] after.\n"
        )
        self.assertNotIn("HYPERFRAME", scrubbed)
        self.assertNotIn("MOTION", scrubbed)
        self.assertNotIn("]", scrubbed.replace("[HOST]", ""))
        self.assertIn("Before", scrubbed)
        self.assertIn("middle", scrubbed)
        self.assertIn("after.", scrubbed)

        # 2) lint_script enforces max 1 number/date per spoken sentence (single calendar date = 1 token)
        good_src = "- https://a.example/1\n- https://b.example/2\n"
        self.assertEqual(lint_script.lint_script_text("[HOST] On Dec 17, 2026 talks collapsed.\n", good_src), [])
        self.assertEqual(lint_script.lint_script_text("[HOST] On 29 May 2023 India launched.\n", good_src), [])
        for bad_line in (
            "[HOST] In 2026 India paid $41B.\n",
            "[HOST] India paid $38B and $12B.\n",
            "[HOST] On Dec 17, 2026 India paid $41B.\n",
        ):
            errs = lint_script.lint_script_text(bad_line, good_src)
            self.assertTrue(any("Anti-Fact-Dump" in e for e in errs), f"Expected failure for: {bad_line}")

        # 3) news_radar age filter keeps fresh items, drops stale/undated/far-future, and supports disabling
        now = dt.datetime(2026, 12, 26, 12, 0, tzinfo=dt.timezone.utc)
        sample_news = [
            {"title": "Fresh ISO", "published_utc": (now - dt.timedelta(hours=10)).isoformat().replace("+00:00", "Z")},
            {"title": "Fresh RFC", "published_utc": "Sat, 26 Dec 2026 06:00:00 GMT"},
            {"title": "Stale", "published_utc": (now - dt.timedelta(hours=40)).isoformat()},
            {"title": "Undated", "published_utc": ""},
            {"title": "BadDate", "published_utc": "not-a-date"},
            {"title": "FarFuture", "published_utc": (now + dt.timedelta(hours=10)).isoformat()},
        ]
        kept, dropped = news_radar.filter_items_by_age(sample_news, 36.0, now=now)
        self.assertEqual([x["title"] for x in kept], ["Fresh ISO", "Fresh RFC"])
        self.assertEqual(dropped, 4)
        kept_all, dropped_all = news_radar.filter_items_by_age(sample_news, 0, now=now)
        self.assertEqual(len(kept_all), 6)
        self.assertEqual(dropped_all, 0)

        # 4) competitor_radar defaults to 36h and rejects undated videos from outlier status
        sig_cr = inspect.signature(competitor_radar.score_channel_entries)
        self.assertEqual(sig_cr.parameters["max_age_hours"].default, 36.0)
        cfg_default = {"outlier_vph_multiplier": 1.6, "channels": [{"name": "T", "handle": "@t"}]}
        raw_edge = {
            "channels": {
                "@t": [
                    {"id": "fresh", "title": "Fresh Outlier", "viewCount": "500000", "publishTime": (now - dt.timedelta(hours=35)).isoformat()},
                    {"id": "stale", "title": "Stale Outlier", "viewCount": "900000", "publishTime": (now - dt.timedelta(hours=37)).isoformat()},
                    {"id": "nodate", "title": "No Date Video", "viewCount": "999999"},
                    {"id": "base1", "title": "Base One", "viewCount": "10000", "publishTime": (now - dt.timedelta(hours=10)).isoformat()},
                    {"id": "base2", "title": "Base Two", "viewCount": "10000", "publishTime": (now - dt.timedelta(hours=10)).isoformat()},
                ]
            }
        }
        rep = competitor_radar.score_builtin_youtube_payload(raw_edge, cfg_default, covered=[], now=now)
        self.assertEqual(rep["max_age_hours"], 36.0)
        by_id = {v["video_id"]: v for v in rep["all_videos"]}
        self.assertTrue(by_id["fresh"]["is_outlier"])
        self.assertFalse(by_id["stale"]["is_outlier"])
        self.assertFalse(by_id["nodate"]["is_outlier"])

        # 5) run_whisper defaults to multilingual model & auto-detect language
        sig_rw = inspect.signature(run_whisper.transcribe_words)
        self.assertEqual(sig_rw.parameters["model_name"].default, "small")
        self.assertIsNone(sig_rw.parameters["language"].default)

        # 6) strip_for_flow handles nested brackets, multi-standalone cues, and unmatched '['
        nested = (
            "[MAP: bbox=[60,-5,135,45]]\n"
            "[HOST] Map line with nested bbox.\n"
            "[MAP: bbox=[1,2,3,4]] [ARTICLE: Reuters | [tag]]\n"
            "[HOST] Combined multi cue line.\n"
            "[HOST] [MAP: bbox=[10,20,30,40]] Inline nested.\n"
            "[HOST] Plain [approx value stays safe.\n"
        )
        n_flow, n_entries = strip_for_flow.strip_script_for_flow(nested)
        self.assertEqual(n_flow.splitlines(), ["Plain [approx value stays safe."])
        self.assertEqual([e["kind"] for e in n_entries], ["MAP", "MAP", "ARTICLE", "MAP"])
        self.assertNotIn("]]", n_flow)
        self.assertEqual(n_entries[0]["cue"], "[MAP: bbox=[60,-5,135,45]]")
        self.assertEqual(n_entries[2]["cue"], "[ARTICLE: Reuters | [tag]]")

        # 7) anchor_words preserves Devanagari letters/matras while stripping danda
        deva_words = [
            {"word": "भारत", "norm": anchor_words._norm("भारत"), "start": 0.0, "end": 0.4, "speaker": "host"},
            {"word": "ने", "norm": anchor_words._norm("ने"), "start": 0.4, "end": 0.6, "speaker": "host"},
            {"word": "बड़ा", "norm": anchor_words._norm("बड़ा"), "start": 0.6, "end": 0.9, "speaker": "host"},
            {"word": "फैसला।", "norm": anchor_words._norm("फैसला।"), "start": 0.9, "end": 1.3, "speaker": "host"},
        ]
        self.assertEqual(deva_words[3]["norm"], "फैसला")
        self.assertEqual(anchor_words.find_phrase(deva_words, "भारत ने बड़ा फैसला"), (0, 3))

        # 8) map_engine CLI rejects bad --size and --bbox
        with tempfile.TemporaryDirectory() as tmp:
            out_png = str(Path(tmp) / "m.png")
            for bad_args in (
                ["--size", "0x1080", "--out", out_png],
                ["--size", "bad", "--out", out_png],
                ["--bbox", "1,2,3", "--out", out_png],
                ["--bbox", "90,10,50,30", "--out", out_png],
                ["--bbox", "nan,0,10,10", "--out", out_png],
            ):
                res = subprocess.run([sys.executable, str(ROOT / "engine" / "map_engine.py"), "render-frame", *bad_args], capture_output=True, text=True)
                self.assertNotEqual(res.returncode, 0, f"Expected non-zero for {bad_args}")

        # 9) audit_channel2 --help exits cleanly without executing audit body
        res_help = subprocess.run([sys.executable, str(ROOT / "tools" / "audit_channel2.py"), "--help"], capture_output=True, text=True)
        self.assertEqual(res_help.returncode, 0)
        self.assertIn("usage:", res_help.stdout.lower())
        self.assertNotIn("CHANNEL 2 AUDIT", res_help.stdout)

        # 10) news_radar parses RSS 1.0/RDF <dc:date> (DW World) and rejects negative --max-age-h
        rdf_xml = (
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
            b'xmlns="http://purl.org/rss/1.0/" xmlns:dc="http://purl.org/dc/elements/1.1/">'
            b'<item><title>DW Fresh</title><link>https://www.dw.com/a-1</link>'
            b'<dc:date>2026-12-26T07:40:00Z</dc:date></item></rdf:RDF>'
        )
        rdf_items = news_radar.parse_feed_xml(rdf_xml, "DW World")
        rdf_kept, rdf_drop = news_radar.filter_items_by_age(rdf_items, 36.0, now=now)
        self.assertEqual(len(rdf_kept), 1)
        self.assertEqual(rdf_drop, 0)
        res_neg = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "news_radar.py"), "--max-age-h", "-1"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(res_neg.returncode, 0)

        # 11) competitor_radar rejects far-future timestamps and treats naive ISO timestamps as UTC
        raw_time_edge = {
            "channels": {
                "@t": [
                    {"id": "future", "title": "Future Clock", "viewCount": "500000", "publishTime": (now + dt.timedelta(hours=10)).isoformat()},
                    {"id": "naive35", "title": "Naive UTC 35h", "viewCount": "500000", "publishTime": "2026-12-25T01:00:00"},
                    {"id": "base1", "title": "Base One", "viewCount": "10000", "publishTime": (now - dt.timedelta(hours=10)).isoformat()},
                    {"id": "base2", "title": "Base Two", "viewCount": "10000", "publishTime": (now - dt.timedelta(hours=10)).isoformat()},
                ]
            }
        }
        rep_te = competitor_radar.score_builtin_youtube_payload(raw_time_edge, cfg_default, covered=[], now=now)
        te_by_id = {v["video_id"]: v for v in rep_te["all_videos"]}
        self.assertFalse(te_by_id["future"]["is_outlier"])
        self.assertEqual(te_by_id["future"]["views_per_hour"], 0.0)
        self.assertAlmostEqual(te_by_id["naive35"]["age_hours"], 35.0, places=2)
        self.assertTrue(te_by_id["naive35"]["is_outlier"])

        # 12) animlib preserves Devanagari during align_words_to_script and SFX highlight matching
        deva_raw = [
            {"word": "भारत", "start": 0.0, "end": 0.4},
            {"word": "ने", "start": 0.4, "end": 0.6},
            {"word": "बड़ा", "start": 0.6, "end": 0.9},
            {"word": "फैसला", "start": 0.9, "end": 1.2},
            {"word": "लिया", "start": 1.2, "end": 1.5},
        ]
        deva_aligned = render_geo.animlib.align_words_to_script(deva_raw, "[HOST] भारत ने $41B बड़ा फैसला लिया।")
        by_w = {w["word"]: w for w in deva_aligned}
        self.assertAlmostEqual(by_w["भारत"]["start"], 0.0)
        self.assertAlmostEqual(by_w["भारत"]["end"], 0.4)
        self.assertAlmostEqual(by_w["बड़ा"]["start"], 0.6)
        self.assertAlmostEqual(by_w["लिया।"]["end"], 1.5)
        self.assertEqual(render_geo.animlib._clean_tok("फैसला।"), "फैसला")
        deva_sfx = render_geo.animlib.derive_events({
            "meta": {"size": [640, 360], "fps": 30, "runtime_s": 2.0},
            "scenes": [{"id": "s0", "start": 0.0, "end": 2.0, "type": "image"}],
            "subtitles": [{
                "start": 0.0, "end": 1.5, "text": "भारत ने बड़ा फैसला",
                "accent_word": "फैसला",
                "words": [{"word": "भारत", "start": 0.0, "end": 0.4}, {"word": "फैसला।", "start": 0.9, "end": 1.2}],
            }],
        })
        stamp_evs = [e for e in deva_sfx if e.get("type") == "stamp"]
        self.assertTrue(stamp_evs and abs(stamp_evs[0]["t"] - 0.9) < 1e-3, stamp_evs)

        # 13) lint_script accepts single abbreviated/ISO/slash calendar dates while still flagging 2+ tokens
        for ok_date_line in (
            "[HOST] On Dec. 17, 2026 talks collapsed.\n",
            "[HOST] On Sept. 5, 2025 tariffs rose.\n",
            "[HOST] On 17/12/2026 talks collapsed.\n",
            "[HOST] On 12/17/2026 talks collapsed.\n",
            "[HOST] Talks collapsed on 2026-12-17.\n",
        ):
            self.assertEqual(lint_script.lint_script_text(ok_date_line, good_src), [], f"False positive on: {ok_date_line}")
        errs_combo = lint_script.lint_script_text("[HOST] On Dec. 17, 2026 India paid $41B.\n", good_src)
        self.assertTrue(any("Anti-Fact-Dump" in e for e in errs_combo))

        # 14) strip_for_flow still catches valid special tags after an unmatched '['
        unb_flow, unb_entries = strip_for_flow.strip_script_for_flow("[HOST] [unclosed [MAP: a]\n")
        self.assertEqual(unb_flow, "")
        self.assertEqual([e["cue"] for e in unb_entries], ["[MAP: a]"])

        # 15) tts_scrub avoids double spaces after speaker tag when stripping leading cue
        self.assertEqual(tts_scrub.scrub_for_tts("[HOST] [hyperframe: lower] ok.\n"), "[HOST] ok.\n")

        # 16) map_engine CLI accepts --style ink and rejects removed --style dslr/style1/style3
        with tempfile.TemporaryDirectory() as tmp:
            out_ink = Path(tmp) / "ink.png"
            res_ink = subprocess.run(
                [sys.executable, str(ROOT / "engine" / "map_engine.py"), "render-frame", "--style", "ink", "--size", "320x180", "--out", str(out_ink)],
                capture_output=True, text=True,
            )
            self.assertEqual(res_ink.returncode, 0, res_ink.stderr)
            self.assertTrue(out_ink.is_file())
            for legacy_st in ("dslr", "style1", "style3"):
                res_bad = subprocess.run(
                    [sys.executable, str(ROOT / "engine" / "map_engine.py"), "render-frame", "--style", legacy_st, "--size", "320x180", "--out", str(Path(tmp) / "x.png")],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(res_bad.returncode, 0, f"Expected failure for legacy style {legacy_st}")

        # 17) render_geo rejects legacy split panel styles and unknown/removed fx kinds (not bypassing 2.0s hold)
        bad_split_fx = {
            "meta": {"size": [640, 360], "fps": 15, "runtime_s": 5.5},
            "scenes": [
                {"id": "sp", "start": 0.0, "end": 2.0, "type": "split", "left": {"style": "style1"}, "right": {"style": "dslr"}},
                {"id": "fx", "start": 2.0, "end": 5.5, "type": "image", "plate": "x.png", "fx": [{"kind": "comic_fx"}]},
            ],
        }
        s_errs = render_geo.validate_blueprint(bad_split_fx, check_files=False)
        self.assertTrue(any("sp.left" in e and "style" in e.lower() for e in s_errs), s_errs)
        self.assertTrue(any("sp.right" in e and "style" in e.lower() for e in s_errs), s_errs)
        self.assertTrue(any("comic_fx" in e for e in s_errs), s_errs)
        self.assertTrue(any("2.0s" in e for e in s_errs), s_errs)

        # 18) lint_script FY24-25, C-130J-30 exemptions & non-weapon caps rejection
        for ok_ex in (
            "[HOST] Budget FY24-25 was Rs 5 lakh crore.\n",
            "[HOST] India tested C-130J-30 and MiG-29K in 2025.\n",
        ):
            self.assertEqual(lint_script.lint_script_text(ok_ex, good_src), [], f"False positive: {ok_ex}")
        for bad_ex in (
            "[HOST] TOP-5 economies grew 4%.\n",
            "[HOST] DAY-1 saw 300 protests.\n",
            "[HOST] NO-1 priority is 5% growth.\n",
            "[HOST] ACT-1 started in 2025.\n",
            "[HOST] Voters aged 24-25 dropped 8%.\n",
        ):
            self.assertTrue(lint_script.lint_script_text(bad_ex, good_src), f"Should reject: {bad_ex}")

        # 19) watermark_remover locates canonical Flow star (even with bright distractor) and spares clean plates
        import importlib.util
        import numpy as _np
        wm_spec = importlib.util.spec_from_file_location("watermark_remover", ROOT / "tools" / "watermark_remover.py")
        wm = importlib.util.module_from_spec(wm_spec)
        wm_spec.loader.exec_module(wm)
        with tempfile.TemporaryDirectory() as tmp:
            rng = _np.random.default_rng(7)
            base = _np.clip(80 + rng.normal(0, 6, (900, 1600, 3)), 0, 255).astype(_np.uint8)
            star_img = base.astype(_np.float32)
            # Distractor horizontal bright stripe near the old wrong prior
            star_img[842:848, 1400:1580, :] = 220.0
            # Real canonical 4-point Gemini star at (w-0.1675*min_dim, h-0.1675*min_dim), R=0.038*min_dim
            sm = wm.make_superstar_mask((900, 1600), 1600 - 0.1675 * 900, 900 - 0.1675 * 900, 0.038 * 900, ss=2)
            star_img = star_img * (1.0 - 0.40 * sm[..., None]) + 245.0 * (0.40 * sm[..., None])
            dirty_p = Path(tmp) / "dirty.png"
            clean_p = Path(tmp) / "clean.png"
            clean_out = Path(tmp) / "clean_out.png"
            dirty_out = Path(tmp) / "dirty_out.png"
            Image.fromarray(_np.clip(star_img, 0, 255).astype(_np.uint8)).save(dirty_p)
            Image.fromarray(base).save(clean_p)
            wm.clean_image(dirty_p, dirty_out)
            wm.clean_image(clean_p, clean_out)
            d_arr = _np.array(Image.open(dirty_out).convert("RGB"), dtype=_np.float32)
            c_arr = _np.array(Image.open(clean_out).convert("RGB"), dtype=_np.float32)
            star_zone = (sm > 0.25)
            orig_delta = float(abs(star_img[star_zone].mean() - base[star_zone].mean()))
            new_delta = float(abs(d_arr[star_zone].mean() - base[star_zone].mean()))
            self.assertLess(new_delta, orig_delta * 0.35, (orig_delta, new_delta))
            self.assertGreater(float(d_arr[845, 1490].mean()), 190.0)
            self.assertLess(float(_np.abs(c_arr - base.astype(_np.float32)).mean()), 0.5)

        # 20) render_geo rejects leading & inter-scene timeline gaps (> 0.05s) while tolerating tiny rounding gaps
        lead_gap_bp = {
            "meta": {"size": [640, 360], "fps": 15, "runtime_s": 2.0},
            "scenes": [{"id": "s1", "start": 0.4, "end": 2.0, "type": "map"}],
        }
        self.assertTrue(any("timeline gap before first scene" in e.lower() for e in render_geo.validate_blueprint(lead_gap_bp)))
        mid_gap_bp = {
            "meta": {"size": [640, 360], "fps": 15, "runtime_s": 4.0},
            "scenes": [
                {"id": "s1", "start": 0.0, "end": 1.5, "type": "map"},
                {"id": "s2", "start": 2.1, "end": 4.0, "type": "map"},
            ],
        }
        self.assertTrue(any("timeline gap between 's1'" in e.lower() for e in render_geo.validate_blueprint(mid_gap_bp)))
        tiny_gap_bp = {
            "meta": {"size": [640, 360], "fps": 15, "runtime_s": 3.0},
            "scenes": [
                {"id": "s1", "start": 0.0, "end": 1.50, "type": "map"},
                {"id": "s2", "start": 1.53, "end": 3.0, "type": "map"},
            ],
        }
        self.assertEqual(render_geo.validate_blueprint(tiny_gap_bp), [])

        # 21) Pruned dead sprite/actor/cameo helpers stay removed & reverse-alpha preserves sharp lines under star
        for mod, gone in (
            (animlib, ("EXPRESSION_SUFFIXES_16", "extract_char_prefix", "discover_head_siblings", "eval_actor", "resolve_camera_keys", "draw_trail")),
            (render_geo.motion_cards, ("draw_comic_fx", "draw_particle_rain", "draw_stack_pile", "draw_grid_multiply", "draw_shelf_deplete", "draw_map_route", "draw_red_string")),
            (procedural_fx, ("eval_grounded_breathing", "composite_directional_shadow", "draw_compact_sweat_drops", "draw_split_fracture")),
        ):
            for sym in gone:
                self.assertFalse(hasattr(mod, sym), f"Dead helper {mod.__name__}.{sym} should be removed")
        self.assertFalse((ROOT / "engine" / "cinematic_fx.py").read_text(encoding="utf-8").count("eval_actor"))
        qa_src = (ROOT / "engine" / "qa_sheets.py").read_text(encoding="utf-8")
        self.assertNotIn('get("actors")', qa_src)
        self.assertNotIn("ONION_CLASSES", qa_src)
        self.assertNotIn('or "cameo"', (ROOT / "engine" / "animlib.py").read_text(encoding="utf-8"))
        # Verify sharp horizontal stripe crossing star center stays crisp after reverse-alpha unblending
        with tempfile.TemporaryDirectory() as tmp:
            base2 = _np.full((900, 1600, 3), 65, dtype=_np.uint8)
            base2[747:752, 1400:1500, :] = 225  # crisp 5px horizontal line through star center
            sm2 = wm.make_superstar_mask((900, 1600), 1600 - 0.1675 * 900, 900 - 0.1675 * 900, 0.0375 * 900, p=0.64, ss=4)
            blended2 = _np.clip(base2.astype(_np.float32) * (1.0 - 0.30 * sm2[..., None]) + 255.0 * (0.30 * sm2[..., None]), 0, 255).astype(_np.uint8)
            in_p, out_p = Path(tmp) / "line_star.png", Path(tmp) / "line_clean.png"
            Image.fromarray(blended2).save(in_p)
            wm.clean_image(in_p, out_p)
            cleaned2 = _np.array(Image.open(out_p).convert("RGB"), dtype=_np.float32)
            # Inside star, stripe (y=749, x=1449) must stay bright (>200) and adjacent background (y=740, x=1449) dark (<90)
            self.assertGreater(float(cleaned2[749, 1449].mean()), 200.0)
            self.assertLess(float(cleaned2[740, 1449].mean()), 90.0)
            self.assertLess(float(abs(cleaned2[735, 1449].mean() - 65.0)), 18.0)


    def test_lint_script_new_channel2_rules(self):
        import subprocess
        good_src = "- https://a.example/1\n- https://b.example/2\n"

        # 1) 60s Short using all 3 cue types fails; using 2 passes
        short_3 = (
            "[MAP: border]\nLine one map.\n"
            "[HYPERFRAME: gag]\nLine two gag.\n"
            "[ARTICLE: Reuters]\nLine three article.\n"
        )
        errs_3 = lint_script.lint_script_text(short_3, good_src)
        self.assertTrue(any("at most 2" in e for e in errs_3), errs_3)

        short_2 = (
            "[MAP: border]\nLine one map.\n"
            "[HYPERFRAME: gag]\nLine two gag.\n"
        )
        self.assertEqual(lint_script.lint_script_text(short_2, good_src), [])

        # 1b) Inline [HOST], same-line multi-cue, mid-line, [MOTION:] alias, nested brackets, and unmatched '['
        for label, bad_short in (
            ("inline_host", "[HOST] [MAP: border] Line one.\n[HOST] [HYPERFRAME: gag] Line two.\n[HOST] [ARTICLE: Reuters] Line three.\n"),
            ("same_line", "[MAP: border] [HYPERFRAME: gag] [ARTICLE: Reuters] Line one.\n"),
            ("mid_line", "Line one [MAP: border] text.\nLine two [HYPERFRAME: gag] text.\nLine three [ARTICLE: Reuters] text.\n"),
            ("motion_alias", "[MAP: border]\nLine one.\n[MOTION: gag]\nLine two.\n[ARTICLE: Reuters]\nLine three.\n"),
            ("nested_bbox", "[MAP: bbox=[60,-5,135,45]] [HYPERFRAME: gag]\nLine one.\n[ARTICLE: Reuters]\nLine two.\n"),
            ("after_unclosed", "[HOST] [unclosed [MAP: a] Line one.\n[HOST] [HYPERFRAME: b] Line two.\n[HOST] [ARTICLE: c] Line three.\n"),
        ):
            errs_s = lint_script.lint_script_text(bad_short, good_src)
            self.assertTrue(any("at most 2" in e for e in errs_s), f"{label}: {errs_s}")

        # Outer balanced bracket hides fake inner cue tag
        nested_safe = "[MAP: note=[ARTICLE: fake]]\nLine one.\n[HYPERFRAME: gag]\nLine two.\n"
        self.assertEqual(lint_script.lint_script_text(nested_safe, good_src), [])

        # 1c) Word caps on inline [HOST] cue, consecutive multi-kind cues, and dedup same-kind cues
        errs_inline_cap = lint_script.lint_script_text("[HOST] [MAP: a] " + " ".join(["word"] * 15) + ".\n", good_src)
        self.assertTrue(any("MAP" in e and "cap exceeded" in e for e in errs_inline_cap), errs_inline_cap)

        errs_consec = lint_script.lint_script_text("[MAP: a]\n[HYPERFRAME: b]\n" + " ".join(["word"] * 13) + ".\n", good_src)
        self.assertTrue(any("MAP" in e and "cap exceeded" in e for e in errs_consec), errs_consec)
        self.assertTrue(any("HYPERFRAME" in e and "cap exceeded" in e for e in errs_consec), errs_consec)

        same_kind_dedup = "[MAP: a]\n[MAP: b]\n" + " ".join(["word"] * 7) + ".\n"
        self.assertEqual(lint_script.lint_script_text(same_kind_dedup, good_src), [])

        # 1d) Exact 200 vs 201 spoken words boundary for 60s Short 3-cue cap
        w200 = "[MAP: border]\nOne.\n[HYPERFRAME: gag]\nTwo.\n[ARTICLE: Reuters]\nThree.\n" + " ".join(["word"] * 197) + ".\n"
        w201 = "[MAP: border]\nOne.\n[HYPERFRAME: gag]\nTwo.\n[ARTICLE: Reuters]\nThree.\n" + " ".join(["word"] * 198) + ".\n"
        self.assertTrue(any("at most 2" in e for e in lint_script.lint_script_text(w200, good_src)))
        self.assertEqual(lint_script.lint_script_text(w201, good_src), [])

        # 2) All detective drama & announced fact/claim label variants are blocked
        for drama_line in (
            "Aaiye suraag jodte hain aur dekhte hain kya hua.\n",
            "Chalo kadiyan jodte hain.\n",
            "Aaj iska parda faash hoga.\n",
            "Ab bada raaz khulega.\n",
        ):
            errs_det = lint_script.lint_script_text(drama_line, good_src)
            self.assertTrue(any("anchor/detective drama" in e for e in errs_det), f"{drama_line}: {errs_det}")

        for lbl_line in (
            "Yeh confirmed fact hai.\n",
            "Yeh unverified claim hai.\n",
            "Unka yeh sirf ek claim hai.\n",
        ):
            errs_lbl = lint_script.lint_script_text(lbl_line, good_src)
            self.assertTrue(any("fact/claim label" in e for e in errs_lbl), f"{lbl_line}: {errs_lbl}")

        # 3) "Sochiye..." is allowed (not blocked by opener ban)
        for s_line in (
            "Sochiye aapke ghar ki bijli raat ko kat jaaye.\n",
            "sochiye petrol double mehnga ho jaaye.\n",
        ):
            self.assertEqual(lint_script.lint_script_text(s_line, good_src), [])

        # 4) Kh-* weapon designations exempted (case-insensitive Kh/kh), while extra numbers still fail
        for kh_ok in (
            "20 November 2026 ko Kh-101 missile Poland mein giri.\n",
            "20 November 2026 ko Kh-47M2 Kinzhal launch hua.\n",
            "20 November 2026 ko Kh-55 gira.\n",
            "20 November 2026 ko kh-101 gira.\n",
        ):
            self.assertEqual(lint_script.lint_script_text(kh_ok, good_src), [], kh_ok)
        errs_kh_extra = lint_script.lint_script_text("20 November 2026 ko Kh-101 ne 500 km udaan bhari.\n", good_src)
        self.assertTrue(any("Anti-Fact-Dump" in e for e in errs_kh_extra), errs_kh_extra)
        errs_kh_year = lint_script.lint_script_text("20 November 2026 ko Kh-2026 report aayi.\n", good_src)
        self.assertTrue(any("Anti-Fact-Dump" in e for e in errs_kh_year), errs_kh_year)

        # 5) "pehla, doosra, teesra" is a WARNING, not a blocking error (including CLI exit 0)
        listicle_script = "Pehla mudda yeh hai. Doosra mudda woh hai. Teesra mudda aage aata hai.\n"
        self.assertEqual(lint_script.lint_script_text(listicle_script, good_src), [])
        warns = lint_script.lint_script_warnings(listicle_script)
        self.assertTrue(any("Listicle numbering warning" in w for w in warns), warns)

        two_ord = "Pehla mudda yeh hai. Doosra mudda woh hai.\n"
        self.assertTrue(any("Listicle numbering warning" in w for w in lint_script.lint_script_warnings(two_ord)))
        self.assertEqual(lint_script.lint_script_warnings("Pehla mudda. Pehla mudda phir se.\n"), [])
        self.assertEqual(lint_script.lint_script_warnings("[MAP: pehla doosra teesra]\nNormal line.\n"), [])

        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "listicle.txt"
            sp.write_text(listicle_script, encoding="utf-8")
            res = subprocess.run([sys.executable, str(ROOT / "tools" / "lint_script.py"), str(sp)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("1 warning(s)", res.stdout)
            self.assertIn("Listicle numbering warning", res.stdout)

if __name__ == "__main__":
    unittest.main()

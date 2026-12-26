#!/usr/bin/env python3
"""
run_whisper.py - Channel 2 Whisper word-timestamp extractor.

Upgraded defaults for geopolitical explainers on CPU:
  - Default model: `small` (multilingual for Hinglish hi-IN / English) + auto-detect language
  - `vad_filter=True` + `condition_on_previous_text=False` (cuts drift/hallucinations)
  - `--glossary-file` (extracts proper nouns, acronyms, & key terms from script.txt / sources.md)
  - Backends: `faster-whisper` (preferred), `whisperx`, `whisper`, `cli`

Canonical output (`words_raw.json`):
  {
    "language": "en",
    "text": "...",
    "words": [{"word": "First", "start": 0.03, "end": 0.31}, ...]
  }

Usage:
  python tools/run_whisper.py projects/<slug>/voiceover.wav \
      --glossary-file projects/<slug>/script.txt \
      --out projects/<slug>/words_raw.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path


def build_glossary_prompt(glossary_file: str | None, extra_prompt: str | None = None, max_chars: int = 420) -> str | None:
    """Build a compact Whisper initial_prompt seeded with proper nouns & acronyms from script/sources."""
    terms: list[str] = []
    seen: set[str] = set()

    if extra_prompt:
        for tok in re.split(r"[,;\n]+", extra_prompt):
            t = tok.strip()
            if t and t.lower() not in seen:
                seen.add(t.lower())
                terms.append(t)

    if glossary_file and os.path.isfile(glossary_file):
        raw = Path(glossary_file).read_text(encoding="utf-8", errors="ignore")
        # Strip inline direction brackets [STYLE: ...], [MAP: ...], etc.
        clean = re.sub(r"\[[^\]]+\]", " ", raw)
        # Extract acronyms (NATO, IMF, COFER, UN, US), currency/figures ($41B, ₹), and capitalized proper-noun phrases
        candidates = re.findall(r"\b(?:[A-Z]{2,}(?:-[A-Z0-9]+)?|[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\b", clean)
        stop = {
            "The", "This", "That", "Then", "When", "What", "Why", "How", "Yet", "And", "But",
            "For", "Not", "Just", "Here", "There", "Every", "Back", "Hold", "Because", "Even",
            "Look", "Now", "Wait", "Still", "Right", "After", "Before", "While", "They", "Their",
            "These", "Those", "From", "With", "Without", "About", "Into", "Over", "Under",
        }
        for c in candidates:
            if c in stop or len(c) < 2:
                continue
            if c.lower() not in seen:
                seen.add(c.lower())
                terms.append(c)

    if not terms:
        return None
    out = ", ".join(terms)
    return out[:max_chars].rsplit(",", 1)[0].strip() if len(out) > max_chars else out


def extract_words_faster_whisper(
    audio_path: str,
    model_name: str,
    language: str | None,
    device: str,
    vad: bool = True,
    initial_prompt: str | None = None,
) -> dict:
    from faster_whisper import WhisperModel  # type: ignore

    dev = "cpu" if device == "auto" else device
    compute_type = "int8" if dev == "cpu" else "float16"
    model = WhisperModel(model_name, device=dev, compute_type=compute_type)
    kw: dict = {
        "word_timestamps": True,
        "language": language or None,
        "vad_filter": vad,
        "condition_on_previous_text": False,
    }
    if initial_prompt:
        kw["initial_prompt"] = initial_prompt
    segments, info = model.transcribe(audio_path, **kw)
    words = []
    texts = []
    for seg in segments:
        if getattr(seg, "text", None):
            texts.append(seg.text.strip())
        for w in (getattr(seg, "words", None) or []):
            tok = str(getattr(w, "word", "")).strip()
            if not tok:
                continue
            t0 = round(float(getattr(w, "start", 0.0) or 0.0), 3)
            t1 = round(max(t0 + 0.02, float(getattr(w, "end", None) or (t0 + 0.12))), 3)
            words.append({"word": tok, "start": t0, "end": t1})
    return {
        "language": getattr(info, "language", language or "en"),
        "text": " ".join(texts).strip(),
        "words": words,
    }


def extract_words_whisperx(
    audio_path: str,
    model_name: str,
    language: str | None,
    device: str,
    initial_prompt: str | None = None,
) -> dict:
    import whisperx  # type: ignore

    dev = "cpu" if device == "auto" else device
    compute_type = "int8" if dev == "cpu" else "float16"
    model = whisperx.load_model(model_name, dev, compute_type=compute_type, language=language or None)
    audio = whisperx.load_audio(audio_path)
    tr_kw = {"batch_size": 8}
    if initial_prompt:
        tr_kw["initial_prompt"] = initial_prompt
    res = model.transcribe(audio, **tr_kw)
    lang = res.get("language") or language or "en"
    align_model, metadata = whisperx.load_align_model(language_code=lang, device=dev)
    aligned = whisperx.align(res["segments"], align_model, metadata, audio, dev, return_char_alignments=False)
    words = []
    texts = []
    for seg in (aligned.get("segments") or []):
        if seg.get("text"):
            texts.append(str(seg["text"]).strip())
        for w in (seg.get("words") or []):
            tok = str(w.get("word") or "").strip()
            if not tok or "start" not in w or "end" not in w:
                continue
            t0 = round(float(w["start"]), 3)
            t1 = round(max(t0 + 0.02, float(w["end"])), 3)
            words.append({"word": tok, "start": t0, "end": t1})
    return {
        "language": lang,
        "text": " ".join(texts).strip(),
        "words": words,
    }


def extract_words_openai_whisper(
    audio_path: str,
    model_name: str,
    language: str | None,
    device: str,
    initial_prompt: str | None = None,
) -> dict:
    import whisper  # type: ignore

    kw = {} if device == "auto" else {"device": device}
    model = whisper.load_model(model_name, **kw)
    tr_kw: dict = {
        "word_timestamps": True,
        "language": language or None,
        "condition_on_previous_text": False,
    }
    if initial_prompt:
        tr_kw["initial_prompt"] = initial_prompt
    res = model.transcribe(audio_path, **tr_kw)
    words = []
    for seg in (res.get("segments") or []):
        for w in (seg.get("words") or []):
            tok = str(w.get("word") or w.get("text") or "").strip()
            if not tok:
                continue
            t0 = round(float(w.get("start") or 0.0), 3)
            t1 = round(max(t0 + 0.02, float(w.get("end") if w.get("end") is not None else (t0 + 0.12))), 3)
            words.append({"word": tok, "start": t0, "end": t1})
    return {
        "language": res.get("language", language or "en"),
        "text": str(res.get("text") or "").strip(),
        "words": words,
    }


def extract_words_cli(
    audio_path: str,
    model_name: str,
    language: str | None,
    device: str,
    initial_prompt: str | None = None,
) -> dict:
    with tempfile.TemporaryDirectory(prefix="whisper_cli_") as tmpdir:
        cmd = [
            "whisper",
            audio_path,
            "--model", model_name,
            "--word_timestamps", "True",
            "--condition_on_previous_text", "False",
            "--output_format", "json",
            "--output_dir", tmpdir,
        ]
        if language:
            cmd.extend(["--language", language])
        if device != "auto":
            cmd.extend(["--device", device])
        if initial_prompt:
            cmd.extend(["--initial_prompt", initial_prompt])
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"whisper CLI failed: {proc.stderr.strip() or proc.stdout.strip()}")
        stem = Path(audio_path).stem
        out_json = Path(tmpdir) / f"{stem}.json"
        if not out_json.is_file():
            cands = list(Path(tmpdir).glob("*.json"))
            if not cands:
                raise RuntimeError("whisper CLI produced no JSON output")
            out_json = cands[0]
        raw = json.loads(out_json.read_text(encoding="utf-8"))
        words = []
        for seg in (raw.get("segments") or []):
            for w in (seg.get("words") or []):
                tok = str(w.get("word") or w.get("text") or "").strip()
                if not tok:
                    continue
                t0 = round(float(w.get("start", 0.0)), 3)
                t1 = round(max(t0 + 0.02, float(w.get("end", t0 + 0.12))), 3)
                words.append({"word": tok, "start": t0, "end": t1})
        return {
            "language": raw.get("language", language or "en"),
            "text": str(raw.get("text") or "").strip(),
            "words": words,
        }


def transcribe_words(
    audio_path: str,
    model_name: str = "small",
    language: str | None = None,
    device: str = "auto",
    backend: str = "auto",
    vad: bool = True,
    initial_prompt: str | None = None,
) -> dict:
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    backends = (
        ["faster-whisper", "whisperx", "whisper", "cli"]
        if backend == "auto"
        else [backend]
    )
    errors = []
    for b in backends:
        try:
            if b == "faster-whisper":
                return extract_words_faster_whisper(audio_path, model_name, language, device, vad=vad, initial_prompt=initial_prompt)
            if b == "whisperx":
                return extract_words_whisperx(audio_path, model_name, language, device, initial_prompt=initial_prompt)
            if b == "whisper":
                return extract_words_openai_whisper(audio_path, model_name, language, device, initial_prompt=initial_prompt)
            if b == "cli":
                return extract_words_cli(audio_path, model_name, language, device, initial_prompt=initial_prompt)
        except ImportError as exc:
            errors.append(f"{b}: {exc}")
        except FileNotFoundError as exc:
            errors.append(f"{b}: {exc}")
    raise RuntimeError(
        "No Whisper backend available (install `faster-whisper`, `whisperx`, or `openai-whisper`). "
        + "; ".join(errors)
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract word-level timestamps into words_raw.json for Channel 2 alignment.")
    ap.add_argument("audio", help="Input voiceover WAV/MP3 path")
    ap.add_argument("--out", default="words_raw.json", help="Output words_raw.json path")
    ap.add_argument("--model", default="small", help="Whisper model size (default: small; multilingual for Hinglish/English)")
    ap.add_argument("--language", default="", help="Spoken language code (default: '' for auto-detect; pass hi or en to force)")
    ap.add_argument("--device", default="auto", help="Compute device: auto, cpu, or cuda")
    ap.add_argument("--backend", choices=["auto", "faster-whisper", "whisperx", "whisper", "cli"], default="auto")
    ap.add_argument("--no-vad", action="store_true", help="Disable Silero VAD filtering on faster-whisper")
    ap.add_argument("--prompt", default=None, help="Explicit Whisper initial_prompt / comma-separated proper nouns")
    ap.add_argument("--glossary-file", default=None, help="Path to script.txt or sources.md to auto-extract proper nouns into initial_prompt")
    args = ap.parse_args()

    prompt = build_glossary_prompt(args.glossary_file, extra_prompt=args.prompt)
    payload = transcribe_words(
        args.audio,
        model_name=args.model,
        language=args.language or None,
        device=args.device,
        backend=args.backend,
        vad=not args.no_vad,
        initial_prompt=prompt,
    )
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Extracted {len(payload['words'])} word timestamps -> {out_p} (model={args.model}, vad={not args.no_vad})")


if __name__ == "__main__":
    main()

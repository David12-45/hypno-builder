#!/usr/bin/env python3
"""
Gemini 3.8 TTS renderer & validator for HypnoBuilder sessions.

Usage:
  # 1. Validate manifest & estimate audio duration (no API calls):
  python render_gemini_tts.py sessions/calm/tts_manifest.json --dry-run

  # 2. Render full 24 kHz WAV with exact hypnotic silences:
  python render_gemini_tts.py sessions/calm/tts_manifest.json --out sessions/calm/session.wav

  # 3. List available Russian (ru-RU) voices from Gemini Extended Voice Library:
  python render_gemini_tts.py --list-ru-voices

Requirements:
  pip install "google-genai>=2.25.0"
  Environment variable: GEMINI_API_KEY
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import wave
from pathlib import Path
from typing import Any

SAMPLE_RATE = 24000
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit signed little-endian PCM (audio/l16)

ALLOWED_INLINE_TAGS = {
    "<short pause>",
    "<long pause>",
    "<breath>",
    "<sigh>",
    "<yawn>",
}

STAGE_WPM = {
    "pre_talk": 125.0,
    "induction": 100.0,
    "deepening": 90.0,
    "core": 95.0,
    "future_pacing": 100.0,
    "emergence": 115.0,
    "sleep_fade": 78.0,
}

TAG_EXTRA_SEC = {
    "<short pause>": 1.0,
    "<long pause>": 2.5,
    "<breath>": 1.2,
    "<sigh>": 1.5,
    "<yawn>": 2.0,
}

STAGE_RECOMMENDED_SHARE: dict[str, tuple[float, float]] = {
    "pre_talk": (15.0, 20.0),
    "induction": (10.0, 15.0),
    "deepening": (10.0, 15.0),
    "core": (35.0, 40.0),
    "future_pacing": (15.0, 20.0),
    "emergence": (5.0, 10.0),
    "sleep_fade": (10.0, 25.0),
}

NEGATIVE_CMD_RE = re.compile(r"\bне\s+([а-яё]+(?:йте|ите|ьте)(?:сь)?)\b", re.I)
ABSOLUTE_WORD_RE = re.compile(r"\b(всегда|никогда|навсегда|навеки)\b", re.I)


def validate_manifest(manifest: dict[str, Any]) -> tuple[list[str], list[str], list[str], dict[str, Any]]:
    """Validate manifest structure, Gemini TTS hygiene, stage balance, and semantic notes."""
    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []

    turns = manifest.get("turns")
    if not isinstance(turns, list) or not turns:
        errors.append("Manifest must contain a non-empty 'turns' list.")
        return errors, warnings, notes, {}

    if not manifest.get("voice"):
        warnings.append("Missing top-level 'voice'; defaulting to 'Sulafat'.")

    total_words = 0
    total_speech_sec = 0.0
    total_pause_sec = 0.0
    by_stage: dict[str, dict[str, float]] = {}

    for idx, turn in enumerate(turns, start=1):
        tid = turn.get("id", idx)
        stage = turn.get("stage", "core")
        style = turn.get("style", "")
        text = turn.get("text", "")
        pause_after = turn.get("pause_after_sec", 0)

        if not isinstance(text, str) or not text.strip():
            errors.append(f"Turn {tid}: 'text' must be a non-empty string.")
            continue

        if not isinstance(style, str) or not style.strip():
            warnings.append(f"Turn {tid}: empty 'style' field (recommended for pacing control).")

        if not isinstance(pause_after, (int, float)) or pause_after < 0:
            errors.append(f"Turn {tid}: 'pause_after_sec' must be a non-negative number.")
            pause_after = 0

        # Check angle-bracket tags
        found_tags = re.findall(r"<[^>]+>", text)
        for tag in found_tags:
            if tag.lower() not in ALLOWED_INLINE_TAGS:
                errors.append(
                    f"Turn {tid}: disallowed tag '{tag}'. Allowed: {sorted(ALLOWED_INLINE_TAGS)}"
                )

        # Check bracketed stage directions
        bracket_notes = re.findall(r"\[[^\]]+\]", text)
        if bracket_notes:
            errors.append(f"Turn {tid}: square-bracket stage directions found: {bracket_notes}")

        # Check parenthetical stage directions (likely non-spoken cues)
        paren_notes = re.findall(r"\([^)]*(?:пауз|голос|тих|медлен|вдох|выдох|шепот|шёпот)[^)]*\)", text, re.I)
        if paren_notes:
            errors.append(f"Turn {tid}: parenthetical stage directions found: {paren_notes}")

        # Check Markdown formatting
        if re.search(r"(\*\*|__|##|^#\s|`)", text, re.M):
            errors.append(f"Turn {tid}: Markdown markup detected in verbatim TTS text.")

        # Check standalone digits (should be written out in Russian words)
        digits = re.findall(r"\b\d+\b", text)
        if digits:
            warnings.append(
                f"Turn {tid}: digits found {digits} — consider writing numbers out in Russian words for clean TTS."
            )

        # Word count & duration estimation
        clean_text = re.sub(r"<[^>]+>", " ", text)
        words = re.findall(r"[А-Яа-яЁёA-Za-z]+(?:-[А-Яа-яЁёA-Za-z]+)*", clean_text)
        word_count = len(words)
        total_words += word_count

        if word_count > 220:
            warnings.append(
                f"Turn {tid}: {word_count} words is long; consider splitting into 60-140 word chunks for steady prosody."
            )

        wpm = STAGE_WPM.get(stage, 95.0)
        inline_extra = sum(TAG_EXTRA_SEC.get(t.lower(), 0.0) for t in found_tags)
        turn_speech_sec = (word_count / wpm) * 60.0 + inline_extra
        turn_pause_sec = float(pause_after)
        total_speech_sec += turn_speech_sec
        total_pause_sec += turn_pause_sec

        st_entry = by_stage.setdefault(stage, {"words": 0.0, "speech_sec": 0.0, "pause_sec": 0.0, "total_sec": 0.0})
        st_entry["words"] += word_count
        st_entry["speech_sec"] += turn_speech_sec
        st_entry["pause_sec"] += turn_pause_sec
        st_entry["total_sec"] += turn_speech_sec + turn_pause_sec

        # Semantic NOTE checks (informational only; do not fail validation)
        if stage != "pre_talk":
            for neg_verb in NEGATIVE_CMD_RE.findall(clean_text):
                notes.append(
                    f"Turn {tid} ({stage}): negative command 'не {neg_verb}' — consider positive phrasing."
                )
        if stage in {"core", "future_pacing", "emergence"}:
            for abs_word in ABSOLUTE_WORD_RE.findall(clean_text):
                notes.append(
                    f"Turn {tid} ({stage}): absolute word '{abs_word}' — check that it is not an anti-affirmation promise."
                )

    total_sec = total_speech_sec + total_pause_sec
    target_min = manifest.get("target_duration_min")
    if isinstance(target_min, (int, float)) and target_min > 0:
        total_min = total_sec / 60.0
        if abs(total_min - float(target_min)) / float(target_min) > 0.15:
            warnings.append(
                f"Estimated duration {total_min:.1f} min differs from target_duration_min ({target_min} min) by >15%."
            )

    stats: dict[str, Any] = {
        "turns": float(len(turns)),
        "words": float(total_words),
        "speech_sec": total_speech_sec,
        "pause_sec": total_pause_sec,
        "total_sec": total_sec,
        "by_stage": by_stage,
    }
    return errors, warnings, notes, stats


def make_silence_pcm(seconds: float) -> bytes:
    """Generate exact 24 kHz mono 16-bit signed PCM silence."""
    num_samples = int(round(seconds * SAMPLE_RATE))
    if num_samples <= 0:
        return b""
    return b"\x00\x00" * num_samples


def strip_wav_header_if_present(data: bytes) -> bytes:
    """Safely strip RIFF/WAV header if API returns WAV instead of raw L16 PCM."""
    if len(data) > 44 and data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        idx = data.find(b"data")
        if idx != -1 and idx + 8 <= len(data):
            return data[idx + 8 :]
        return data[44:]
    return data


def list_ru_voices() -> int:
    """Query Gemini Extended Voice Library for ru-RU voices."""
    try:
        from google import genai
    except ImportError:
        print("ERROR: google-genai is not installed. Run: pip install 'google-genai>=2.25.0'", file=sys.stderr)
        return 1

    if not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        return 1

    client = genai.Client(http_options={"api_version": "v1beta"})
    response = client.voices.list(language_code=["ru-RU"], page_size=50)
    voices = response.voices or []
    if not voices:
        print("No ru-RU voices returned. You can still use prebuilt studio voices (e.g. Sulafat, Vindemiatrix, Achernar).")
        return 0

    print(f"Found {len(voices)} ru-RU voices:\n")
    for v in voices:
        print(
            f"- {v.id} | {v.display_name} "
            f"(gender={v.gender}, pitch={v.pitch}): {v.description}"
        )
    return 0


def render_session(manifest: dict[str, Any], out_path: Path, voice_override: str | None, model_override: str | None) -> int:
    """Synthesize every turn via Gemini 3.8 TTS and stitch with exact PCM pauses."""
    try:
        from google import genai
    except ImportError:
        print("ERROR: google-genai is not installed. Run: pip install 'google-genai>=2.25.0'", file=sys.stderr)
        return 1

    if not os.environ.get("GEMINI_API_KEY"):
        print("ERROR: GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        return 1

    model = model_override or manifest.get("model", "gemini-3.8-flash-tts")
    voice = voice_override or manifest.get("voice", "Sulafat")
    turns = manifest["turns"]

    client = genai.Client(http_options={"api_version": "v1beta"})
    pcm_chunks: list[bytes] = []

    print(f"Rendering {len(turns)} turns with model={model}, voice={voice}...")

    for idx, turn in enumerate(turns, start=1):
        tid = turn.get("id", idx)
        stage = turn.get("stage", "core")
        style = turn.get("style", "")
        text = turn["text"]
        pause_after = float(turn.get("pause_after_sec", 0))

        content_item: dict[str, Any] = {"type": "text", "text": text}
        if style:
            content_item["annotations"] = [{"type": "speech_metadata", "style": style}]

        print(f"  [{idx}/{len(turns)}] turn={tid} stage={stage} (pause_after={pause_after}s)...", flush=True)

        last_err: Exception | None = None
        for attempt in range(1, 4):
            try:
                interaction = client.interactions.create(
                    model=model,
                    input=[{"type": "user_input", "content": [content_item]}],
                    response_format={
                        "type": "audio",
                        "mime_type": "audio/l16",
                        "sample_rate": SAMPLE_RATE,
                    },
                    generation_config={"speech_config": [{"voice": voice}]},
                )
                audio_data = interaction.output_audio.data
                raw_bytes = base64.b64decode(audio_data) if isinstance(audio_data, str) else bytes(audio_data)
                pcm = strip_wav_header_if_present(raw_bytes)
                pcm_chunks.append(pcm)
                if pause_after > 0:
                    pcm_chunks.append(make_silence_pcm(pause_after))
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                if attempt < 3:
                    wait = 2 * attempt
                    print(f"    Retry {attempt}/3 after error: {exc} (waiting {wait}s)...", file=sys.stderr)
                    time.sleep(wait)
        if last_err is not None:
            print(f"ERROR: Failed on turn {tid}: {last_err}", file=sys.stderr)
            return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    full_pcm = b"".join(pcm_chunks)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(SAMPLE_WIDTH)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(full_pcm)

    duration_sec = len(full_pcm) / (SAMPLE_RATE * SAMPLE_WIDTH * CHANNELS)
    print(f"Done! Saved {out_path} ({duration_sec / 60:.1f} min / {duration_sec:.0f}s, 24 kHz mono WAV).")
    return 0


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Validate and render HypnoBuilder manifests with Gemini 3.8 TTS.")
    parser.add_argument("manifest", nargs="?", help="Path to tts_manifest.json")
    parser.add_argument("--out", help="Output WAV path (default: <manifest_dir>/session.wav)")
    parser.add_argument("--voice", help="Override voice name or voice_... ID")
    parser.add_argument("--model", help="Override TTS model (default: gemini-3.8-flash-tts)")
    parser.add_argument("--dry-run", action="store_true", help="Validate manifest and estimate duration without API calls")
    parser.add_argument("--list-ru-voices", action="store_true", help="List available ru-RU voices from Gemini Voice Library")
    args = parser.parse_args()

    if args.list_ru_voices:
        return list_ru_voices()

    if not args.manifest:
        parser.error("Provide path to tts_manifest.json or use --list-ru-voices.")

    manifest_path = Path(args.manifest)
    if not manifest_path.exists():
        print(f"ERROR: File not found: {manifest_path}", file=sys.stderr)
        return 1

    with manifest_path.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    errors, warnings, notes, stats = validate_manifest(manifest)

    if stats:
        print(
            f"Summary: {int(stats['turns'])} turns | {int(stats['words'])} words | "
            f"speech ~{stats['speech_sec']/60:.1f} min + pauses {stats['pause_sec']/60:.1f} min "
            f"= TOTAL ~{stats['total_sec']/60:.1f} min"
        )
        by_stage: dict[str, dict[str, float]] = stats.get("by_stage", {})
        total_words_all = stats.get("words", 0.0)
        if by_stage and total_words_all > 0:
            print("stage          | words |  min | share% | recommended | status")
            print("---------------+-------+------+--------+-------------+-------")
            for st_name, st_data in by_stage.items():
                st_words = int(st_data["words"])
                st_min = st_data["total_sec"] / 60.0
                share = (st_data["words"] / total_words_all) * 100.0
                rec = STAGE_RECOMMENDED_SHARE.get(st_name)
                if rec:
                    rec_str = f"{int(rec[0])}-{int(rec[1])}%"
                    flag = "OK" if rec[0] <= share <= rec[1] else "!!"
                else:
                    rec_str = "-"
                    flag = "OK"
                print(f"{st_name:<14} | {st_words:5d} | {st_min:4.1f} | {share:5.1f}% | {rec_str:<11} | {flag}")

    for n in notes:
        print(f"NOTE: {n}")
    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    if errors:
        print("Validation FAILED. Fix errors before rendering.", file=sys.stderr)
        return 2

    print("Validation PASSED.")
    if args.dry_run:
        return 0

    out_path = Path(args.out) if args.out else manifest_path.parent / "session.wav"
    return render_session(manifest, out_path, args.voice, args.model)


if __name__ == "__main__":
    raise SystemExit(main())

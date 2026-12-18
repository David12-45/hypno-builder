#!/usr/bin/env python3
"""
Convert a HypnoBuilder script.md into a Gemini 3.8 TTS tts_manifest.json.

Single source of truth workflow: edit script.md, then run:
  python build_manifest.py sessions/<slug>/script.md [--out PATH] [--force] [--voice NAME] [--no-command-pauses]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any

DEFAULT_STYLES: dict[str, str] = {
    "pre_talk": "warm, calm, conversational, reassuring, natural unhurried pace",
    "induction": "slow, gentle, soothing, warm, slightly lower pitch, unhurried hypnotic pace",
    "deepening": "very slow, soft, resonant, deeply calming, meditative and steady",
    "core": "slow, warm, expressive yet deeply soothing, resonant storytelling tone",
    "future_pacing": "warm, gently uplifting, calm, hopeful, steady relaxed pace",
    "emergence": "gradually brighter, clear, warm, refreshed and gently energizing, natural pace",
    "sleep_fade": "very slow, very soft, fading, drowsy, long gentle pauses",
}

STAGE_HEADING_RE = re.compile(r"^##\s+Этап\s+(\d+)\b", re.IGNORECASE)
SUBHEADING_RE = re.compile(r"^###\s+")
PAUSE_BRACKET_RE = re.compile(r"^\[Пауза\s+(\d+(?:[.,]\d+)?)\s*сек\]$", re.IGNORECASE)
REMARK_LINE_RE = re.compile(r"^\*\((.+)\)\*$")
HTML_COMMENT_RE = re.compile(r"^<!--(.*)-->$")
STYLE_COMMENT_RE = re.compile(r"^\s*style\s*:\s*(.+?)\s*$", re.IGNORECASE)
EMBEDDED_CMD_RE = re.compile(r"\*\*\*(.+?)\*\*\*")
WORD_RE = re.compile(r"[А-Яа-яЁёA-Za-z]+(?:-[А-Яа-яЁёA-Za-z]+)*")
TERMINAL_PUNCT_RE = re.compile(r"[.,!?…:;—][»\"”)\]]*$")


def count_words(text: str) -> int:
    clean = re.sub(r"<[^>]+>", " ", text)
    return len(WORD_RE.findall(clean))


def parse_brief_metadata(brief_lines: list[str], script_path: Path, voice_override: str | None) -> dict[str, Any]:
    title = script_path.resolve().parent.name
    voice = "Sulafat"
    ending_type = "awakening"
    target_duration_min = 20

    for raw in brief_lines:
        line = raw.strip()
        if line.startswith("# ") and not line.startswith("## "):
            h1 = line[2:].strip()
            h1 = re.sub(r"^Сеанс\s+гипноза\s*:\s*", "", h1, flags=re.IGNORECASE).strip()
            if h1:
                title = h1
        elif re.search(r"Голос", line, re.IGNORECASE):
            m = re.search(r"`([^`]+)`", line)
            if m:
                voice = m.group(1).strip()
        elif re.search(r"Тип\s+финала", line, re.IGNORECASE):
            if re.search(r"сон|sleep", line, re.IGNORECASE):
                ending_type = "sleep"
            else:
                ending_type = "awakening"
        elif re.search(r"Целевая\s+длительность", line, re.IGNORECASE):
            m = re.search(r"\b(\d+)\b", line)
            if m:
                target_duration_min = int(m.group(1))

    if voice_override:
        voice = voice_override

    return {
        "title": title,
        "slug": script_path.resolve().parent.name,
        "language": "ru-RU",
        "model": "gemini-3.8-flash-tts",
        "voice": voice,
        "ending_type": ending_type,
        "target_duration_min": target_duration_min,
    }


def stage_from_number(num: int, ending_type: str) -> str:
    mapping = {
        1: "pre_talk",
        2: "induction",
        3: "deepening",
        4: "core",
        5: "future_pacing",
        6: "sleep_fade" if ending_type == "sleep" else "emergence",
    }
    return mapping.get(num, "core")


def clean_inline_markdown(line: str, embedded_commands: list[str], add_command_pauses: bool) -> str:
    def _replace_cmd(match: re.Match[str]) -> str:
        cmd = match.group(1).strip()
        embedded_commands.append(cmd)
        if add_command_pauses:
            return f"<short pause> {cmd}"
        return cmd

    text = EMBEDDED_CMD_RE.sub(_replace_cmd, line)
    # Remove remaining Markdown markers: **, *, _, backticks
    text = text.replace("**", "")
    text = text.replace("*", "")
    text = text.replace("_", "")
    text = text.replace("`", "")
    # Normalize multiple spaces
    text = re.sub(r"[ \t]{2,}", " ", text).strip()
    return text


def normalize_turn_text(text: str, is_trance: bool) -> str:
    # Remove leading <short pause> and collapse duplicate inline pauses
    text = re.sub(r"^(?:<short pause>\s*)+", "", text)
    text = re.sub(r"(?:<short pause>\s*){2,}", "<short pause> ", text)
    text = re.sub(r"\s*<short pause>\s*$", "", text)
    text = re.sub(r"\s+([.,!?…:;])", r"\1", text)
    text = re.sub(r"[ \t]{2,}", " ", text).strip()
    if is_trance and text.endswith(","):
        text = text[:-1] + "."
    return text


def split_long_turn(turn: dict[str, Any], max_words: int = 200, target_words: int = 160) -> list[dict[str, Any]]:
    text = turn["text"]
    if count_words(text) <= max_words:
        return [turn]

    # Prefer splitting at sentence boundaries; fall back to <short pause> boundaries
    pieces = re.split(r"(?<=[.!?…])\s+", text)
    if len(pieces) == 1:
        pieces = re.split(r"\s*<short pause>\s*", text)

    chunks: list[str] = []
    buf: list[str] = []
    buf_words = 0

    for piece in pieces:
        piece = piece.strip()
        if not piece:
            continue
        pw = count_words(piece)
        if buf and buf_words + pw > target_words:
            chunks.append(" ".join(buf))
            buf = [piece]
            buf_words = pw
        else:
            buf.append(piece)
            buf_words += pw

    if buf:
        chunks.append(" ".join(buf))

    if len(chunks) <= 1:
        return [turn]

    result: list[dict[str, Any]] = []
    is_trance = turn["stage"] != "pre_talk"
    for idx, chunk in enumerate(chunks):
        cleaned = normalize_turn_text(chunk, is_trance=is_trance)
        if not cleaned:
            continue
        result.append(
            {
                "stage": turn["stage"],
                "style": turn["style"],
                "text": cleaned,
                "pause_after_sec": 1.0 if idx < len(chunks) - 1 else turn["pause_after_sec"],
            }
        )
    return result or [turn]


def build_manifest_from_script(
    script_path: Path,
    voice_override: str | None = None,
    add_command_pauses: bool = True,
) -> tuple[dict[str, Any], list[str]]:
    raw_lines = script_path.read_text(encoding="utf-8-sig").splitlines()

    first_stage_idx: int | None = None
    for idx, line in enumerate(raw_lines):
        if STAGE_HEADING_RE.match(line.strip()):
            first_stage_idx = idx
            break

    if first_stage_idx is None:
        raise ValueError(f"No stage headings ('## Этап N...') found in {script_path}")

    brief_lines = raw_lines[:first_stage_idx]
    body_lines = raw_lines[first_stage_idx:]

    meta = parse_brief_metadata(brief_lines, script_path, voice_override)
    ending_type = meta["ending_type"]

    turns: list[dict[str, Any]] = []
    embedded_commands: list[str] = []

    current_stage: str | None = None
    style_override: str | None = None
    buf_lines: list[str] = []
    pending_trance_break = False
    last_turn_explicit_pause = False

    def active_style(stage: str) -> str:
        return style_override or DEFAULT_STYLES.get(stage, DEFAULT_STYLES["core"])

    def flush_turn(pause_sec: float | None = None, explicit_pause: bool = False) -> None:
        nonlocal buf_lines, pending_trance_break, last_turn_explicit_pause
        pending_trance_break = False
        if not buf_lines or current_stage is None:
            if explicit_pause and pause_sec is not None and turns and turns[-1]["stage"] == current_stage:
                turns[-1]["pause_after_sec"] = pause_sec
                last_turn_explicit_pause = True
            buf_lines = []
            return

        is_trance = current_stage != "pre_talk"
        joined = " ".join(buf_lines)
        text = normalize_turn_text(joined, is_trance=is_trance)
        buf_lines = []
        if not text:
            return

        if pause_sec is None:
            pause_sec = 1.5 if current_stage == "pre_talk" else 2.5

        turns.append(
            {
                "stage": current_stage,
                "style": active_style(current_stage),
                "text": text,
                "pause_after_sec": pause_sec,
            }
        )
        last_turn_explicit_pause = explicit_pause

    for raw in body_lines:
        line = raw.strip()

        # Horizontal rule
        if line == "---":
            continue

        # HTML comment (including optional <!-- style: ... -->)
        cm = HTML_COMMENT_RE.match(line)
        if cm:
            sm = STYLE_COMMENT_RE.match(cm.group(1))
            if sm:
                style_override = sm.group(1).strip()
            continue

        # Stage heading (## Этап N...)
        stage_m = STAGE_HEADING_RE.match(line)
        if stage_m:
            if current_stage == "pre_talk":
                flush_turn(pause_sec=None, explicit_pause=False)
                if turns and turns[-1]["stage"] == "pre_talk" and not last_turn_explicit_pause:
                    turns[-1]["pause_after_sec"] = 3.5
            elif current_stage is not None:
                flush_turn(pause_sec=2.5, explicit_pause=False)
            current_stage = stage_from_number(int(stage_m.group(1)), ending_type)
            style_override = None
            last_turn_explicit_pause = False
            continue

        # Subheading (### ...)
        if SUBHEADING_RE.match(line):
            flush_turn(pause_sec=2.5, explicit_pause=False)
            style_override = None
            continue

        # Explicit bracket pause: [Пауза N сек]
        pm = PAUSE_BRACKET_RE.match(line)
        if pm:
            sec = float(pm.group(1).replace(",", "."))
            flush_turn(pause_sec=sec, explicit_pause=True)
            continue

        # Stage remark line: *(...)*
        rm = REMARK_LINE_RE.match(line)
        if rm:
            inner = rm.group(1)
            if re.search(r"пауз", inner, re.IGNORECASE):
                nm = re.search(r"(\d+(?:[.,]\d+)?)", inner)
                if nm:
                    sec = float(nm.group(1).replace(",", "."))
                    flush_turn(pause_sec=sec, explicit_pause=True)
            continue

        # Blank line
        if not line:
            if current_stage == "pre_talk":
                flush_turn(pause_sec=1.5, explicit_pause=False)
            elif current_stage is not None and buf_lines:
                pending_trance_break = True
            continue

        # Regular text line
        if current_stage is None:
            continue

        cleaned = clean_inline_markdown(line, embedded_commands, add_command_pauses)
        if not cleaned:
            continue

        if current_stage == "pre_talk":
            buf_lines.append(cleaned)
        else:
            if pending_trance_break and buf_lines:
                # Close preceding phrase neatly before inserting short pause
                if buf_lines[-1].endswith(","):
                    buf_lines[-1] = buf_lines[-1][:-1] + "."
                buf_lines.append("<short pause>")
            pending_trance_break = False

            if not TERMINAL_PUNCT_RE.search(cleaned):
                cleaned = cleaned + ","
            buf_lines.append(cleaned)

    # Flush trailing content at EOF
    if current_stage == "pre_talk":
        flush_turn(pause_sec=1.5, explicit_pause=False)
    elif current_stage is not None:
        flush_turn(pause_sec=2.0, explicit_pause=False)

    # Split overly long turns (> 200 words) and assign sequential IDs
    final_turns: list[dict[str, Any]] = []
    for t in turns:
        for part in split_long_turn(t):
            if part["text"].strip():
                final_turns.append(
                    {
                        "id": len(final_turns) + 1,
                        "stage": part["stage"],
                        "style": part["style"],
                        "text": part["text"],
                        "pause_after_sec": part["pause_after_sec"],
                    }
                )

    manifest: dict[str, Any] = {
        "title": meta["title"],
        "slug": meta["slug"],
        "language": meta["language"],
        "model": meta["model"],
        "voice": meta["voice"],
        "ending_type": meta["ending_type"],
        "target_duration_min": meta["target_duration_min"],
        "turns": final_turns,
    }
    return manifest, embedded_commands


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    parser = argparse.ArgumentParser(
        description="Build a Gemini 3.8 TTS manifest JSON from a HypnoBuilder script.md."
    )
    parser.add_argument("script", help="Path to script.md")
    parser.add_argument("--out", help="Output manifest path (default: <script_dir>/tts_manifest.json)")
    parser.add_argument("--force", action="store_true", help="Overwrite output file if it already exists")
    parser.add_argument("--voice", help="Override voice name or voice_... ID")
    parser.add_argument(
        "--no-command-pauses",
        action="store_true",
        help="Do not prepend <short pause> before ***embedded commands***",
    )
    args = parser.parse_args()

    script_path = Path(args.script)
    if not script_path.exists():
        print(f"ERROR: Script file not found: {script_path}", file=sys.stderr)
        return 1

    out_path = Path(args.out) if args.out else script_path.parent / "tts_manifest.json"
    if out_path.exists() and not args.force:
        print(
            f"ERROR: Output file already exists: {out_path}. Pass --force to overwrite.",
            file=sys.stderr,
        )
        return 1

    try:
        manifest, embedded_commands = build_manifest_from_script(
            script_path=script_path,
            voice_override=args.voice,
            add_command_pauses=not args.no_command_pauses,
        )
    except Exception as exc:
        print(f"ERROR: Failed to parse {script_path}: {exc}", file=sys.stderr)
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Console report
    turns = manifest["turns"]
    stage_words: OrderedDict[str, int] = OrderedDict()
    total_words = 0
    for t in turns:
        wc = count_words(t["text"])
        stage_words[t["stage"]] = stage_words.get(t["stage"], 0) + wc
        total_words += wc

    print(f"Built manifest: {out_path}")
    print(f"Turns: {len(turns)} | Total words: {total_words} | Voice: {manifest['voice']} | Ending: {manifest['ending_type']}")
    print("\nWords by stage:")
    for st, wc in stage_words.items():
        share = (wc / total_words * 100.0) if total_words else 0.0
        print(f"  - {st:<14}: {wc:4d} words ({share:4.1f}%)")

    print(f"\nEmbedded commands ({len(embedded_commands)}):")
    if embedded_commands:
        for i, cmd in enumerate(embedded_commands, start=1):
            print(f"  {i:2d}. {cmd}")
    else:
        print("  (none found)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

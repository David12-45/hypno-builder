#!/usr/bin/env python3
"""
Generate universal AI-agent entrypoints from .agents/skills/hypno-builder/:
  - llms.txt         (llmstxt.org index with direct raw GitHub URLs)
  - AGENT_PROMPT.md  (compact self-contained core prompt for ChatGPT/Claude/Gemini web chats)
  - llms-full.txt    (complete all-in-one knowledge bundle for Gemini Gem / Claude Project / Custom GPT)

Usage:
  python .agents/skills/hypno-builder/scripts/build_agent_bundle.py
"""

from __future__ import annotations

import sys
from pathlib import Path

RAW_BASE = "https://raw.githubusercontent.com/David12-45/hypno-builder/main"
SKILL_REL = ".agents/skills/hypno-builder"

CORE_FILES = [
    ("Главный алгоритм (SKILL.md)", f"{SKILL_REL}/SKILL.md"),
    ("Шаг 0.5: Протокол изучения темы в интернете", f"{SKILL_REL}/references/topic-research-protocol.md"),
    ("Маршрутизатор техник, лимиты и бюджет слов", f"{SKILL_REL}/references/session-router.md"),
    ("Эталон одобренного стиля и ритма", f"{SKILL_REL}/references/style-reference.md"),
    ("Русский эриксоновский язык и фонетика под TTS", f"{SKILL_REL}/references/ericksonian-language.md"),
    ("Шаблон диагностического брифа (Шаг 0)", f"{SKILL_REL}/resources/session-brief-template.md"),
]

SPECIALIZED_FILES = [
    ("Красные линии безопасности и спецификация Gemini 3.8 TTS", f"{SKILL_REL}/references/safety-and-tts-rules.md"),
    ("Научный фундамент: Human Givens (APET, 9 потребностей, RIGAAR, REM)", f"{SKILL_REL}/references/human-givens-apet.md"),
    ("Конструктор Пре-тока, тематические индукции, углубление и ресурс", f"{SKILL_REL}/references/inductions-and-deepeners.md"),
    ("Матрица модулей ядра (Rewind, критик, белый туман, прогрессия, выход/сон)", f"{SKILL_REL}/references/core-techniques-matrix.md"),
    ("Плейбук рефрейминга Uncommon Knowledge (метод веерного посева, эмоциональный клей)", f"{SKILL_REL}/references/reframing-playbook.md"),
    ("Независимая библиотека мировых притч (ACT, Эриксон, Пезешкиан, дзен, суфизм)", f"{SKILL_REL}/references/world-metaphors-library.md"),
    ("Клиническая доказательная база (мета-анализы, фМРТ, РКИ, сенсорные протоколы)", f"{SKILL_REL}/references/clinical-evidence-guide.md"),
    ("Методы Билла О’Хэнлона и Майкла Япко (исключения, расщепление, различение, компартментализация)", f"{SKILL_REL}/references/solution-and-discrimination-methods.md"),
    ("Протоколы обучения социальным навыкам (КПТ Кларка–Уэллса, DBT, ACT, CFT, ассертивность)", f"{SKILL_REL}/references/social-skills-protocols.md"),
]

SCRIPT_FILES = [
    ("Конвертер script.md → tts_manifest.json + список скрытых команд", f"{SKILL_REL}/scripts/build_manifest.py"),
    ("Валидатор манифеста (--dry-run) и рендерер 24 kHz WAV через Gemini 3.8 TTS", f"{SKILL_REL}/scripts/render_gemini_tts.py"),
]


def read_text(repo_root: Path, rel_path: str) -> str:
    return (repo_root / rel_path).read_text(encoding="utf-8-sig").strip()


def build_llms_txt() -> str:
    lines = [
        "# HypnoBuilder",
        "",
        "> Модульный конструктор терапевтических сеансов гипноза на русском языке (Human Givens, Uncommon Knowledge, Билл О’Хэнлон, Майкл Япко, КПТ/DBT/ACT/CFT, мировые притчи) с подготовкой и озвучкой через Gemini 3.8 Flash TTS.",
        "",
        "## Быстрый старт для любого ИИ-агента",
        f"- [AGENT_PROMPT.md (компактная полная инструкция в 1 файле — начните отсюда)]({RAW_BASE}/AGENT_PROMPT.md): самодостаточный алгоритм создания сеанса для веб-чатов (ChatGPT, Claude, Gemini, Perplexity) и кодинг-агентов.",
        f"- [llms-full.txt (вся база знаний в 1 файле)]({RAW_BASE}/llms-full.txt): полная конкатенация всех 15 справочников для загрузки в Custom GPT / Claude Project / Gemini Gem.",
        f"- [AGENTS.md (инструкция для кодинг-агентов)]({RAW_BASE}/AGENTS.md): правила работы в репозитории для Codex, Antigravity, Cursor, Claude Code, Copilot.",
        "",
        "## Ядро алгоритма и стиля",
    ]
    for title, rel in CORE_FILES:
        lines.append(f"- [{title}]({RAW_BASE}/{rel})")

    lines += ["", "## Профильные клинические справочники (подгружать по маршруту)"]
    for title, rel in SPECIALIZED_FILES:
        lines.append(f"- [{title}]({RAW_BASE}/{rel})")

    lines += ["", "## Скрипты автоматизации и синтеза речи"]
    for title, rel in SCRIPT_FILES:
        lines.append(f"- [{title}]({RAW_BASE}/{rel})")

    lines.append("")
    return "\n".join(lines)


def build_agent_prompt(repo_root: Path) -> str:
    header = f"""# HypnoBuilder — Универсальная инструкция для любого ИИ-агента

> **Автосгенерированный файл** из `.agents/skills/hypno-builder/` (пересборка: `python .agents/skills/hypno-builder/scripts/build_agent_bundle.py`).
> Если пользователь дал вам ссылку на этот репозиторий или файл и попросил создать сеанс гипноза — **строго следуйте этому руководству**.

## Режим работы в зависимости от вашей среды

1. **Если вы веб-чат (ChatGPT, Claude.ai, Gemini, Perplexity — без терминала и записи файлов):**
   * Выполните **Шаг 0 (Safety Gate)** → **Шаг 0.5 (Веб-поиск по теме, если у вас есть доступ в интернет; иначе укажите `Офлайн-режим`)** → **Шаг 1 (Бриф)** → **Шаг 2 (полный 6-этапный сценарий `script.md` прямо в чате)**.
   * При необходимости подгрузите 1–2 профильных справочника по прямым raw-ссылкам из раздела ниже (в зависимости от темы запроса).
   * Пишите **живым, тёплым, плавным русским языком** по эталону стиля ниже (на «вы», с обязательной буквой `ё`, числительными словами, короткими строками-выдохами в трансе, выделением скрытых команд `***жирным курсивом***` и маркерами `[Пауза 10–20 сек]`).
   * По запросу пользователя дополнительно выдайте валидный JSON-манифест для Gemini 3.8 TTS.

2. **Если вы кодинг-агент (Antigravity, Claude Code, Codex, Cursor, Windsurf, Copilot — с доступом к файлам и терминалу):**
   * Сохраняйте сценарий в `sessions/<slug>/script.md` (папка `sessions/` в `.gitignore`).
   * Собирайте манифест командой `python .agents/skills/hypno-builder/scripts/build_manifest.py sessions/<slug>/script.md`.
   * Проверяйте его через `python .agents/skills/hypno-builder/scripts/render_gemini_tts.py sessions/<slug>/tts_manifest.json --dry-run`.
   * Записывайте использованные метафоры в `sessions/_used.md`.

## Прямые Raw-ссылки на профильные справочники (подгружайте по теме)
"""
    spec_links = "\n".join(f"* **{title}:** {RAW_BASE}/{rel}" for title, rel in SPECIALIZED_FILES)

    sections = [header + spec_links, "\n---\n"]
    for title, rel in CORE_FILES:
        content = read_text(repo_root, rel)
        sections.append(f"\n<!-- BEGIN {rel} -->\n\n{content}\n\n<!-- END {rel} -->\n\n---\n")

    return "\n".join(sections).strip() + "\n"


def build_llms_full(repo_root: Path) -> str:
    parts = [
        "# HypnoBuilder — Полная база знаний (llms-full.txt)",
        "",
        f"Репозиторий: https://github.com/David12-45/hypno-builder",
        "Этот файл содержит все 15 Markdown-файлов скилла HypnoBuilder в одном документе.",
        "Подходит для загрузки в Claude Projects, Custom GPT, Gemini Gems и агентов с большим контекстом.",
        "",
        "---",
        "",
    ]
    for title, rel in CORE_FILES + SPECIALIZED_FILES:
        content = read_text(repo_root, rel)
        parts.append(f"<!-- FILE: {rel} -->\n\n{content}\n\n---\n")
    return "\n".join(parts).strip() + "\n"


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    repo_root = Path(__file__).resolve().parents[4]
    if not (repo_root / SKILL_REL / "SKILL.md").exists():
        print(f"ERROR: Could not locate {SKILL_REL}/SKILL.md from {repo_root}", file=sys.stderr)
        return 1

    llms_txt = build_llms_txt()
    agent_prompt = build_agent_prompt(repo_root)
    llms_full = build_llms_full(repo_root)

    (repo_root / "llms.txt").write_text(llms_txt, encoding="utf-8")
    (repo_root / "AGENT_PROMPT.md").write_text(agent_prompt, encoding="utf-8")
    (repo_root / "llms-full.txt").write_text(llms_full, encoding="utf-8")

    for name in ("llms.txt", "AGENT_PROMPT.md", "llms-full.txt"):
        kb = (repo_root / name).stat().st_size / 1024.0
        print(f"Generated {name:<16} ({kb:5.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

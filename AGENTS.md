# AGENTS.md — Инструкции для любого ИИ-агента в репозитории HypnoBuilder

Этот репозиторий содержит модульный скилл **HypnoBuilder** для создания терапевтических сеансов гипноза на русском языке и их подготовки/озвучки через **Gemini 3.8 Flash TTS**.

## Главная точка входа
1. **Если у вас есть доступ к файлам и терминалу** (Antigravity, Codex, Claude Code, Cursor, Windsurf, Copilot):
   * Всегда читайте и строго выполняйте алгоритм из [.agents/skills/hypno-builder/SKILL.md](.agents/skills/hypno-builder/SKILL.md).
2. **Если вы веб-чат без доступа к терминалу** (ChatGPT, Claude.ai, Gemini, Perplexity):
   * Откройте [AGENT_PROMPT.md](AGENT_PROMPT.md) (компактная полная инструкция в одном файле) или [llms.txt](llms.txt) со списком всех прямых raw-ссылок.

## Обязательный порядок создания сеанса
1. **Шаг 0 (Safety Gate):** проверьте красные линии в `.agents/skills/hypno-builder/references/safety-and-tts-rules.md`.
2. **Шаг 0.5 (Изучение темы в интернете):** выполните 3–5 целевых веб-поисковых запросов по `.agents/skills/hypno-builder/references/topic-research-protocol.md` (механизм, ловушки старания, доказанные методы, живые сцены, образ копинг-модели) и заполните раздел 0 брифа.
3. **Шаг 1 (Бриф и маршрут):** выберите техники и бюджет слов по `.agents/skills/hypno-builder/references/session-router.md`, проверьте локальный журнал `sessions/_used.md` (не повторять главные метафоры) и заполните `.agents/skills/hypno-builder/resources/session-brief-template.md`.
4. **Шаг 2 (Сценарий по этапам):** перед письмом сверьтесь с `.agents/skills/hypno-builder/references/style-reference.md` (плавный, тёплый классический русский ритм на «вы», обязательная `ё`, числа словами, скрытые команды `***жирным курсивом***`, паузы `[Пауза 10–20 сек]`). Сохраните сценарий в `sessions/<slug>/script.md`.
5. **Шаг 3 (Сборка манифеста — один источник правды):**
   ```bash
   python .agents/skills/hypno-builder/scripts/build_manifest.py sessions/<slug>/script.md
   ```
6. **Шаг 4 (Валидация и журнал):**
   ```bash
   python .agents/skills/hypno-builder/scripts/render_gemini_tts.py sessions/<slug>/tts_manifest.json --dry-run
   ```
   * Проверьте таблицу этапов, `0 ERROR`, `0 WARNING`, просмотрите `NOTE` и запишите сеанс в `sessions/_used.md`.
   * Озвучка в WAV (`--out sessions/<slug>/session.wav`) запускается только по запросу пользователя и при наличии `GEMINI_API_KEY` + `google-genai >= 2.25.0`.

## Правила репозитория
* **Разделение источников:** материалы *Uncommon Knowledge* (`reframing-playbook.md`) хранятся строго отдельно от мировой библиотеки притч (`world-metaphors-library.md`), модуля О’Хэнлона/Япко (`solution-and-discrimination-methods.md`) и модуля социальных навыков (`social-skills-protocols.md`).
* **Приватность сеансов:** папка `sessions/` и аудиофайлы (`*.wav`, `*.mp3`, `*.pcm`) находятся в `.gitignore` — **никогда не коммитьте их** в публичный репозиторий.
* **Синхронизация бандла:** после любых правок в `.agents/skills/hypno-builder/` пересобирайте `AGENT_PROMPT.md`, `llms.txt` и `llms-full.txt` командой:
  ```bash
  python .agents/skills/hypno-builder/scripts/build_agent_bundle.py
  ```

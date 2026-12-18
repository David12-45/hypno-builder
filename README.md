# HypnoBuilder — Agent Skill для создания сеансов гипноза + Gemini 3.8 TTS

Модульный Agent Skill (`SKILL.md`) для проектирования, написания и озвучки терапевтических сеансов гипноза на русском языке.

Объединяет 6-этапную эриксоновскую архитектуру (в духе *Human Givens* и *Uncommon Knowledge*: APET, 9 базовых эмоциональных потребностей, RIGAAR, Rewind, дыхание 7–11 / 3–5, аналоговое маркирование, плейбук рефрейминга), независимый модуль методов **Билла О’Хэнлона** (*Solution-Oriented / Inclusive Hypnosis*) и **Майкла Япко** (*Process-Oriented Hypnosis*, стратегии различения и компартментализация), отдельную библиотеку мировых терапевтических притч (ACT, Милтон Эриксон, Пезешкиан, дзен, даосизм, суфизм) и готовый пайплайн синтеза речи под **Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`)**.

---

## Установка

### Через `skills` CLI (Antigravity, Claude Code, Codex, Cursor)
```bash
npx skills add David12-45/hypno-builder
```

### Вручную (в любой проект)
Скопируйте папку `.agents/skills/hypno-builder` в корень вашего проекта или клонируйте репозиторий:
```bash
git clone https://github.com/David12-45/hypno-builder.git
```

---

## Структура скилла

```text
.agents/skills/hypno-builder/
├── SKILL.md                              # Главный пошаговый алгоритм (Safety Gate → Бриф → 6 этапов → Экспорт)
├── references/
│   ├── human-givens-apet.md              # REM-состояние, модель APET, 9 потребностей, RIGAAR, анти-аффирмации
│   ├── inductions-and-deepeners.md       # Конструктор Пре-тока, тематические индукции, углубление и ресурсирование
│   ├── core-techniques-matrix.md         # Матрица модулей ядра (Rewind, критик, белый туман, прогрессия, выход/сон)
│   ├── reframing-playbook.md             # Плейбук рефрейминга (метод веерного посева, эмоциональный клей, эффект резинки)
│   ├── world-metaphors-library.md        # Независимая библиотека мировых притч (ACT, Эриксон, Пезешкиан, дзен, суфизм)
│   ├── clinical-evidence-guide.md        # Клиническая доказательная база (мета-анализы, фМРТ, РКИ, сенсорные протоколы)
│   ├── solution-and-discrimination-methods.md  # Методы Билла О’Хэнлона и Майкла Япко (исключения, расщепление, различение, компартментализация)
│   ├── ericksonian-language.md           # Русский эриксоновский язык, скрытые команды и фонетика под TTS
│   └── safety-and-tts-rules.md           # Красные линии безопасности и спецификация Gemini 3.8 TTS
├── resources/
│   └── session-brief-template.md         # Шаблон Шага 0 (диагностический бриф сеанса)
└── scripts/
    └── render_gemini_tts.py              # Валидатор манифеста (--dry-run) и рендерер 24 kHz WAV с точными паузами
```

---

## Как пользоваться

1. **Генерация сеанса:** просто напишите агенту, например:
   > *«Создай сеанс гипноза на тему спокойной уверенности»*
   > *«Сделай сеанс гипноза для глубокого сна»*

   Агент создаст два синхронизированных файла в `sessions/<slug>/`:
   * `script.md` — читаемый сценарий (проза Пре-тока + ритмика транса + выделенные скрытые команды + `[Пауза 10–30 сек]`).
   * `tts_manifest.json` — чистый дословный JSON-манифест с `speech_metadata.style` по этапам, inline-тегами (`<short pause>`, `<long pause>`, `<breath>`, `<sigh>`) и точными паузами тишины `pause_after_sec`.

2. **Проверка манифеста (офлайн, без вызова API):**
   ```bash
   python .agents/skills/hypno-builder/scripts/render_gemini_tts.py sessions/<slug>/tts_manifest.json --dry-run
   ```

3. **Озвучка в WAV через Gemini 3.8 Flash TTS:**
   Требуется `pip install "google-genai>=2.25.0"` и переменная окружения `GEMINI_API_KEY`.
   ```bash
   # Посмотреть доступные русские голоса (ru-RU):
   python .agents/skills/hypno-builder/scripts/render_gemini_tts.py --list-ru-voices

   # Сгенерировать финальный 24 kHz WAV с точными паузами тишины:
   python .agents/skills/hypno-builder/scripts/render_gemini_tts.py sessions/<slug>/tts_manifest.json --out sessions/<slug>/session.wav
   ```

---

## Отказ от ответственности (Безопасность)
Сеансы, создаваемые с помощью этого скилла, предназначены исключительно для самопомощи, релаксации и развития психологической гибкости. Они **не заменяют** медицинскую или психиатрическую помощь. Не слушайте гипнотические аудиозаписи за рулём или при работе с механизмами.

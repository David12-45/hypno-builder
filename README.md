# HypnoBuilder — Agent Skill для создания сеансов гипноза + Gemini 3.8 TTS

Модульный Agent Skill (`SKILL.md`) для проектирования, написания и озвучки терапевтических сеансов гипноза на русском языке.

Объединяет 6-этапную эриксоновскую архитектуру (в духе *Human Givens* и *Uncommon Knowledge*: APET, 9 базовых эмоциональных потребностей, RIGAAR, Rewind, дыхание 7–11 / 3–5, аналоговое маркирование, плейбук рефрейминга), независимый модуль методов **Билла О’Хэнлона** (*Solution-Oriented / Inclusive Hypnosis*) и **Майкла Япко** (*Process-Oriented Hypnosis*, стратегии различения и компартментализация), протоколы обучения **социальным навыкам** (КПТ Кларка–Уэллса, DBT, ACT, CFT, ассертивность, скрытое моделирование), отдельную библиотеку мировых терапевтических притч (ACT, Милтон Эриксон, Пезешкиан, дзен, даосизм, суфизм) и готовый пайплайн синтеза речи под **Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`)**.

---

## 🤖 Запуск в любом ИИ-агенте по одной ссылке

> **Инструкция для ИИ-агента:** если пользователь прислал вам ссылку на этот репозиторий и попросил создать сеанс гипноза — откройте [`AGENT_PROMPT.md`](https://raw.githubusercontent.com/David12-45/hypno-builder/main/AGENT_PROMPT.md) (или локально `.agents/skills/hypno-builder/SKILL.md`) и строго следуйте алгоритму (Safety Gate → Шаг 0.5 веб-исследование темы → Бриф → 6 этапов в одобренном плавном русском стиле).

### Вариант 1. Для любого веб-чата (ChatGPT, Claude, Gemini, Perplexity)
Просто скопируйте и отправьте в чат:

```text
Прочитай инструкции по ссылке https://raw.githubusercontent.com/David12-45/hypno-builder/main/AGENT_PROMPT.md и создай для меня сеанс гипноза на тему: [твоя тема]
```

### Вариант 2. Какой файл дать разным ИИ-платформам

| Платформа / агент | Что дать или загрузить |
| :--- | :--- |
| **ChatGPT / Claude / Gemini / Perplexity** *(один запрос в чате)* | Прямая ссылка: `https://raw.githubusercontent.com/David12-45/hypno-builder/main/AGENT_PROMPT.md` |
| **Агенты с веб-поиском / браузером** *(индекс всех файлов)* | Стандарт `llms.txt`: `https://raw.githubusercontent.com/David12-45/hypno-builder/main/llms.txt` |
| **Custom GPT / Claude Project / Gemini Gem / NotebookLM** | Скачайте и загрузите как единый файл базы знаний: [`llms-full.txt`](https://raw.githubusercontent.com/David12-45/hypno-builder/main/llms-full.txt) (все 15 справочников в одном файле) |
| **Antigravity / Claude Code / Codex / Cursor / Windsurf / Copilot** | Установите скилл `npx skills add David12-45/hypno-builder` или откройте репозиторий — агент автоматически подхватит `AGENTS.md`, `CLAUDE.md` и `.agents/skills/hypno-builder/SKILL.md` |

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

## Структура репозитория и скилла

```text
hypno-builder/
├── AGENTS.md                             # Универсальная инструкция для кодинг-агентов (Codex, Antigravity, Cursor, Copilot)
├── CLAUDE.md                             # Точка входа для Claude Code
├── AGENT_PROMPT.md                       # Самодостаточный промпт (67 КБ) для веб-чатов (ChatGPT, Claude, Gemini, Perplexity)
├── llms.txt                              # Индекс прямых raw-ссылок на все файлы репозитория (стандарт llmstxt.org)
├── llms-full.txt                         # Полная база знаний в 1 файле (200 КБ) для Custom GPT / Claude Project / Gemini Gem
└── .agents/skills/hypno-builder/
    ├── SKILL.md                          # Главный пошаговый алгоритм (Safety Gate → Веб-исследование → Бриф → 6 этапов → Экспорт)
    ├── references/
    │   ├── topic-research-protocol.md    # Шаг 0.5: предварительное изучение темы в интернете по 5 осям до создания сеанса
    │   ├── session-router.md             # Таблица выбора техник по запросу, лимиты и бюджет слов по этапам
    │   ├── style-reference.md            # Эталон одобренного «домашнего» стиля и ритма сеансов
    │   ├── human-givens-apet.md          # REM-состояние, модель APET, 9 потребностей, RIGAAR, анти-аффирмации
    │   ├── inductions-and-deepeners.md   # Конструктор Пре-тока, тематические индукции, углубление и ресурсирование
    │   ├── core-techniques-matrix.md     # Матрица модулей ядра (Rewind, критик, белый туман, прогрессия, выход/сон)
    │   ├── reframing-playbook.md         # Плейбук рефрейминга (метод веерного посева, эмоциональный клей, эффект резинки)
    │   ├── world-metaphors-library.md    # Независимая библиотека мировых притч (ACT, Эриксон, Пезешкиан, дзен, суфизм)
    │   ├── clinical-evidence-guide.md    # Клиническая доказательная база (мета-анализы, фМРТ, РКИ, сенсорные протоколы)
    │   ├── solution-and-discrimination-methods.md  # Методы Билла О’Хэнлона и Майкла Япко
    │   ├── social-skills-protocols.md    # Обучение социальным навыкам в гипнозе (КПТ, DBT GIVE/DEAR MAN, ACT, CFT, ассертивность)
    │   ├── ericksonian-language.md       # Русский эриксоновский язык, скрытые команды и фонетика под TTS
    │   └── safety-and-tts-rules.md       # Красные линии безопасности и спецификация Gemini 3.8 TTS
    ├── resources/
    │   └── session-brief-template.md     # Шаблон Шага 0 (бриф, дуга, мир клиента, бюджет слов и проверка журнала)
    └── scripts/
        ├── build_manifest.py             # Конвертер script.md → tts_manifest.json + извлечение скрытых команд
        ├── render_gemini_tts.py          # Валидатор (--dry-run: таблица этапов + смысловые NOTE) и рендерер 24 kHz WAV
        └── build_agent_bundle.py         # Генератор AGENT_PROMPT.md, llms.txt и llms-full.txt из исходников скилла
```

---

## Как пользоваться

1. **Генерация сеанса:** просто напишите агенту, например:
   > *«Создай сеанс гипноза на тему спокойной уверенности»*
   > *«Сделай сеанс гипноза для глубокого сна»*

   Перед написанием текста агент сначала **изучит предмет в интернете** по `topic-research-protocol.md` (механизм, ловушки, доказанные приёмы и живые сцены), затем заполнит бриф и создаст два синхронизированных файла в `sessions/<slug>/`:
   * `script.md` — читаемый сценарий (проза Пре-тока + ритмика транса + выделенные скрытые команды + `[Пауза 10–30 сек]`).
   * `tts_manifest.json` — чистый дословный JSON-манифест с `speech_metadata.style` по этапам, inline-тегами (`<short pause>`, `<long pause>`, `<breath>`, `<sigh>`) и точными паузами тишины `pause_after_sec`.

2. **Сборка манифеста из `script.md` (один источник правды):**
   ```bash
   python .agents/skills/hypno-builder/scripts/build_manifest.py sessions/<slug>/script.md
   # При повторной сборке после правок script.md:
   python .agents/skills/hypno-builder/scripts/build_manifest.py sessions/<slug>/script.md --force
   ```

3. **Проверка манифеста (офлайн, без вызова API — таблица по этапам и смысловые NOTE):**
   ```bash
   python .agents/skills/hypno-builder/scripts/render_gemini_tts.py sessions/<slug>/tts_manifest.json --dry-run
   ```

4. **Озвучка в WAV через Gemini 3.8 Flash TTS:**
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

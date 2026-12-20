# CLAUDE.md

See [AGENTS.md](AGENTS.md) and [.agents/skills/hypno-builder/SKILL.md](.agents/skills/hypno-builder/SKILL.md) for the complete HypnoBuilder workflow, safety rules, pre-session internet research protocol (Step 0.5), approved Russian hypnotic style reference (`style-reference.md`), manifest builder (`build_manifest.py`), and Gemini 3.8 TTS validation/rendering pipeline.

Key rules:
- Always run Step 0 (Safety Gate) and Step 0.5 (`topic-research-protocol.md`) before drafting a session.
- Keep `style-reference.md` smooth, warm Russian hypnotic cadence (addressing «вы», mandatory `ё`, numbers in Russian words).
- Never commit anything under `sessions/` or audio files (`*.wav`, `*.mp3`, `*.pcm`).
- After editing any skill reference file under `.agents/skills/hypno-builder/`, run `python .agents/skills/hypno-builder/scripts/build_agent_bundle.py` to keep `AGENT_PROMPT.md`, `llms.txt`, and `llms-full.txt` in sync.

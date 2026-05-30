# STELLA — Self-Evolving Multimodal Agents for Biomedical Research

STELLA is a multi-agent LLM system for biomedical research. A **manager agent** orchestrates
a **dev agent** and a **critic agent**; a **tool-creation agent** can write new tools at runtime.
Tools and skills are the heart of the system: the agent grows its own capabilities over time.

## How to run (this machine)

Everything runs out of the local virtualenv `.venv` (Python 3.13). The system was originally
written for Python 3.10–3.12 on Linux; a few paths/versions were patched for macOS + current deps.

```bash
# Smoke test: import + single-agent run against the LLM backend
.venv/bin/python e2e_test.py

# Launch the Gradio web UI locally (no public share), serves http://localhost:7860
.venv/bin/python launch_ui_test.py
# stop it:  pkill -f launch_ui_test.py
```

There are no automated tests yet. `e2e_test.py` is the closest thing to a smoke test.

## LLM backend

The committed code targets **OpenRouter**: it reads the env var `OPENROUTER_API_KEY` and points
every model at `https://openrouter.ai/api/v1`. Config lives in `.env` (gitignored):

- `OPENROUTER_API_KEY` — the LLM API key
- `STELLA_MODEL` — model id override (consumed by the local overrides below)

Call sites that pick the model/base URL: `stella_core.py` (3 agent models), `new_tools/database_tools.py`,
`new_tools/llm.py` (`LLMChat` + model resolution), `predefined_tools.py` (raw knowledge-search POST).

### Local override: MiniMax (kept out of the repo)

This working tree can be repointed to **MiniMax**'s OpenAI-compatible endpoint
`https://api.minimax.io/v1`: set the `api_base`/`model_id` at the call sites above to MiniMax,
put a MiniMax key in `OPENROUTER_API_KEY` (the var name is reused to avoid touching every call
site), and set `STELLA_MODEL=MiniMax-M2`. These edits are intentionally not committed.

**MiniMax-M2 is a reasoning model** — it emits `<think>...</think>` before its answer. That's fine
for `ToolCallingAgent` (structured tool calls), but the **manager `CodeAgent`** parses free-text
`Thoughts:` + ```` ```python ```` blobs, and the `<think>` prefix breaks that pattern, causing
retry loops up to `max_steps` and large token burn. If you run the manager loop on a reasoning
model, strip `<think>...</think>` from model output before smolagents parses it.

## Architecture map

- `stella_core.py` (~93KB) — agent definitions, model wiring, `initialize_stella()`, `main()` (Gradio).
  Note: `main()` has a bug (`args.disable_tool_creation` is referenced but never defined as an arg);
  `initialize_stella()` is the clean entry used by the UI.
- `stella_ui_english.py` — Gradio UI (`StellaEnglishUI`). Uses `initialize_stella()`, not `main()`.
- `predefined_tools.py` — built-in tools (search, literature, knowledge, environment).
- `new_tools/` — runtime/dynamic tools (20+), each paired with a YAML in `new_tools/manifests/`.
- `tool_governance.py` — governance/permission layer for tools.
- `skill_*.py` (`skill_manager`, `skill_retriever`, `skill_schema`, `skill_store`, `skill_summarizer`)
  — the skill system (templates learned from past successes).
- `skills/prebuilt/*.yaml` — curated skills; `skills/auto_generated/` — agent-created skills.
- `prompts/` — custom agent prompts (e.g. `Stella_prompt_bioml.yaml`).

## Gotchas discovered

- **`mcp` is missing from `requirements.txt`** (it's only in `pyproject.toml`). Importing
  `stella_core` fails without it: `pip install mcp`. Worth adding to requirements.txt.
- **Gradio version**: code targets Gradio 4.x; the venv has Gradio 6.x (forced by smolagents'
  modern `huggingface_hub`). Patched: removed `bubble_full_width` and `type='messages'` from
  `gr.Chatbot`. Downgrading Gradio conflicts with `huggingface_hub` (`HfFolder` removed), so stay on 6.x.
- **Hardcoded path**: `StellaEnglishUI` wrote to `/home/ubuntu/agent_outputs` (original dev box).
  Now repo-relative via `STELLA_OUTPUT_DIR` env (defaults to `./agent_outputs`).
- **Logo**: the UI reads `./small_logo_b64.txt` (a base64 data-URI). Regenerate from
  `asset/stella_logo.png` if missing.
- The manager `CodeAgent` requires these optional modules installed for `authorized_imports`
  validation: `statsmodels, biopython (Bio), torch, torchvision, plotly, rdkit`.

## Conventions

- Adding a tool means writing both `new_tools/<tool>.py` **and** a matching manifest in
  `new_tools/manifests/<tool>.yaml` that conforms to `skill_schema.py`.
- Never commit secrets. `.env` is gitignored and holds the live LLM key.

## Skill routing

When the user's request matches an available skill, invoke it via the Skill tool. The
skill has multi-step workflows, checklists, and quality gates that produce better
results than an ad-hoc answer. When in doubt, invoke the skill. A false positive is
cheaper than a false negative.

Key routing rules:
- Product ideas, "is this worth building", brainstorming → invoke /office-hours
- Strategy, scope, "think bigger", "what should we build" → invoke /plan-ceo-review
- Architecture, "does this design make sense" → invoke /plan-eng-review
- Design system, brand, "how should this look" → invoke /design-consultation
- Design review of a plan → invoke /plan-design-review
- Developer experience of a plan → invoke /plan-devex-review
- "Review everything", full review pipeline → invoke /autoplan
- Bugs, errors, "why is this broken", "wtf", "this doesn't work" → invoke /investigate
- Test the site, find bugs, "does this work" → invoke /qa (or /qa-only for report only)
- Code review, check the diff, "look at my changes" → invoke /review
- Visual polish, design audit, "this looks off" → invoke /design-review
- Developer experience audit, try onboarding → invoke /devex-review
- Ship, deploy, create a PR, "send it" → invoke /ship
- Merge + deploy + verify → invoke /land-and-deploy
- Configure deployment → invoke /setup-deploy
- Post-deploy monitoring → invoke /canary
- Update docs after shipping → invoke /document-release
- Weekly retro, "how'd we do" → invoke /retro
- Second opinion, codex review → invoke /codex
- Safety mode, careful mode, lock it down → invoke /careful or /guard
- Restrict edits to a directory → invoke /freeze or /unfreeze
- Upgrade gstack → invoke /gstack-upgrade
- Save progress, "save my work" → invoke /context-save
- Resume, restore, "where was I" → invoke /context-restore
- Security audit, OWASP, "is this secure" → invoke /cso
- Make a PDF, document, publication → invoke /make-pdf
- Launch real browser for QA → invoke /open-gstack-browser
- Import cookies for authenticated testing → invoke /setup-browser-cookies
- Performance regression, page speed, benchmarks → invoke /benchmark
- Review what gstack has learned → invoke /learn
- Tune question sensitivity → invoke /plan-tune
- Code quality dashboard → invoke /health

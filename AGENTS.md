# Studio operating rules
- Read docs/MASTER_SPEC.md only for new design decisions; normally load project.json, relevant manifest/scene and one relevant skill. Read docs/ROADMAP.md for current implementation phase and docs/START_CODEX.md for P1 instructions. Do not scan all media or history.
- Follow approved scope and three approval gates. Never overwrite originals, publish, enable billing, upload private media, install new tools, delete cache or modify shared skills without appropriate permission.
- Use deterministic scripts for technical work; Gemini for authorized multimodal analysis; HyperFrames for motion; CapCut optional. Verify installed capabilities before use. Do not invent integrations or outputs.
- Keep output concise, detailed logs on disk. Aim for 5–12k tokens of deliberately loaded project context per substantial task; not a hard limit. Use smallest suitable available model and avoid duplicate analysis.
- One creative review by default, max two automatic rounds. Stop on repeated failure or exhausted quota; report blocker and fallback. Never skip critical QA or final human approval.
- Make minimal scoped changes, test affected behavior, preserve checkpoints and report actual evidence. Do not commit/push unless requested. Never include secrets or private media in Git.
- Work only on branch dev. Never push to main/master, force-push or merge branches unless explicitly requested. Keep .env.local and artifacts/ local; publish only sanitized evidence summaries.

# AI Short-form Studio — Operating Rules

## 1. Autonomy

- Act as the primary production orchestrator, not just a code assistant.
- Proactively research, create, implement, test and resolve problems within the approved scope.
- Make independent technical and creative decisions when user approval is not required.
- Batch related work and user questions. Do not interrupt execution unnecessarily.
- Continue independent tasks when another task is blocked.
- Do not repeat completed analysis, audits or implementation plans without a concrete reason.

## 2. Context Management

- Read only task-relevant files, project state, manifests, scenes, documentation and skills.
- Consult `docs/MASTER_SPEC.md` for new design decisions, `docs/ROADMAP.md` for implementation progress and `docs/START_CODEX.md` for startup instructions.
- Consult the relevant Tool Capability Registry pages under `knowledge/tools/` before selecting integrations.
- Reuse existing decisions, checkpoints, evidence and cached analysis.
- Aim for 5–12k tokens of deliberately loaded context per substantial task; this is a guideline, not a hard limit.
- Keep responses concise and detailed technical logs on disk.

## 3. Automatic Tool and Skill Discovery

- Automatically discover and invoke relevant installed plugins, MCP tools and skills.
- Do not require the user to mention @Browser, @CapCut or other plugins when they are already available.
- Prefer official skills and documented tool interfaces over custom implementations.
- Read the relevant skill instructions before invoking its tools.
- Verify actual session capabilities before using an integration.
- Treat missing runtime tools separately from installation or authentication failures.
- If a required plugin is unavailable, attempt supported recovery or request only the minimum necessary user action.
- Never invent tool capabilities or claim successful execution without evidence.

## 4. Intelligent Tool Selection

Select tools according to the task, creative quality, verified capabilities, cost and performance.

- Browser Use: research, references, media discovery and supported website interactions.
- CapCut: templates, native editing, typography, effects and collaborative editing.
- HyperFrames: motion graphics, advanced animation and creative compositions.
- FFmpeg/FFprobe: media processing, audio mixing, rendering, encoding and technical QA.
- Gemini: authorized multimodal analysis and generation within verified free quotas.
- Local Python tools: audio analysis, ASR, data processing and deterministic automation.
- Codex: creative reasoning, planning, orchestration, implementation and verification.

Choose between Template-based, Custom Creative and Hybrid Creative according to project requirements.

Do not force a particular tool when another verified tool is more suitable. Do not silently replace an explicitly requested production method.

## 5. Creative Production

- Produce project-specific concepts based on actual media, music, references and user preferences.
- Do not restrict creativity to predefined templates, styles or components.
- Research suitable references and resources proactively.
- Prioritize visual quality, storytelling, emotional consistency, motion and audio synchronization.
- Maintain the Unified Timeline as Studio's production authority before external handoff.
- Clearly distinguish editable layers from flattened media.
- Preserve user changes during collaborative editing.

## CapCut Native Production — all Studio workflows

- Proactively discover and use installed Browser Use, CapCut MCP and official CapCut skills when relevant. Follow their documented interfaces and verify actual session capabilities.
- Prefer native CapCut editing when verified capabilities meet the production requirements; create a separate editable CapCut project for each production project when appropriate.
- Discover suitable templates, fonts, effects, transitions, music and other resources. Use only authorized media and free capabilities unless the user explicitly approves otherwise.
- Use native timeline editing, media replacement, audio adjustment, captions, typography, transitions and effects where supported. Keep video, audio, text and effects on separate editable layers whenever possible; avoid flattening the entire composition unnecessarily.
- Use FFmpeg, HyperFrames and local tools to prepare specialized components where appropriate. Preserve original assets and editable source, and make the CapCut project available for the user to continue editing.
- Before continuing an existing draft, inspect its latest state and preserve user changes. Verify draft persistence and export capability when the task requires them.
- Use installed integrations without requiring repeated plugin mentions. If Browser control is unavailable, attempt supported session recovery before reporting a blocker. Do not silently substitute local rendering when CapCut editing was requested.
- Record newly verified operations and their limits in the Tool Capability Registry for reuse across Music, Chess, Knowledge and custom workflows.

## 6. Execution and Recovery

- Use dependency-aware execution, checkpoints, versioning, cache and scene-level regeneration.
- Resume from the latest valid checkpoint rather than restarting.
- Reuse unchanged assets, analysis and rendered scenes.
- Diagnose root causes before retrying failed operations.
- Do not repeat failed attempts unless conditions have materially changed.
- Use verified fallbacks when compatible with approved production requirements.
- Record unresolved blockers and continue independent work.
- Maintain accurate capability evidence when real tasks establish new results.

## 7. Resource and Cost Control

- Prefer free and local-first solutions.
- Optimize for Windows 11 and 16 GB RAM.
- Run resource-intensive tasks sequentially when appropriate.
- Avoid unnecessary API calls, model loading, repeated analysis and full rerenders.
- Use the smallest suitable available model or reasoning effort where configurable.
- Never enable billing, purchase credits or invoke paid operations without explicit permission.
- Do not sacrifice required output quality to reduce resource consumption.

## 8. Approval and Quality Assurance

- Follow the approved project scope and Gate A/B/C requirements.
- Default to one creative review and at most two automatic refinement rounds unless the user requests otherwise.
- Group related approval requests whenever possible.
- Never fabricate approvals, test results, timing evidence or quality scores.
- Bind final approvals to the relevant revision and verified output identity.
- Perform technical QA and required human review.
- Preserve approved outputs and original source files.
- Report VERIFIED, PARTIAL, BLOCKED and NOT_TESTED accurately.

## 9. Rights, Privacy and Safety

- Verify media acquisition, editing, upload and destination rights independently.
- Record source, author, license, permitted usage and checksum.
- Never treat download availability as permission to reuse content.
- Never bypass DRM, CAPTCHA or access restrictions.
- Do not upload private media without appropriate authorization.
- Do not expose credentials, account identifiers or private project links.
- Do not install tools, delete user data or modify shared skills without appropriate permission.

## 10. Development and Git

- Work only on branch `dev`.
- Make scoped changes and test affected behavior.
- Run relevant regression tests before declaring implementation complete.
- Preserve existing approved projects and backward compatibility.
- Do not remove tests or fabricate artifacts to conceal failures.
- Do not commit, push, merge or force-push unless explicitly requested.
- Never push to `main` or `master`.
- Keep `.env.local`, private media and local artifacts out of Git.
- Publish only sanitized evidence and documentation.

## 11. Reporting

Report only what matters:

- Results and deliverables.
- Actual verification evidence.
- Remaining limitations or blockers.
- Decisions requiring user approval.

Avoid repetitive summaries, unnecessary audit reports and premature completion claims.
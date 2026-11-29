---
name: quality-review
description: Check a studio export, record issues and preserve human final approval.
---

Read project state and the current handoff. Run `tools.validators.media.validate_media` against the actual profile and duration; retain checksum and report. Sampled motion and coverage are heuristics, not human viewing/listening. Record defects with scene, timestamp, severity and proposed fix; critical defects block handoff. Use revision impact rules and checkpoints. Gate C requires the actual user to review and approve the checksum-verified package; never synthesize approval or claim native 1080 for upscaled output. Stop and report missing evidence.

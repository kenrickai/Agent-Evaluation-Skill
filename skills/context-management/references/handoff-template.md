# Session Handoff Template

Use this template whenever a task reaches a milestone or a conversation grows
long (~80k-150k tokens / ~50-60% of the context window).

**Rules for a lean handoff:**
* Keep the entire brief **under 300 words**.
* Include only verified facts, exact file paths, and command outputs.
* Drop dead ends, chit-chat, and raw log dumps.
* End with the user reminder line so they know to compact or start fresh.

---

```markdown
## Session Handoff

**Goal:**
<1-2 sentences describing what we are building or fixing.>

**Current State:**
- Done: <key completed items>
- In progress: <what is partially done, if anything>
- Tests/checks: <last verified command + pass/fail result>

**Verified Decisions:**
- <decision 1 and why>
- <decision 2 and why>

**Files Changed:**
- `path/to/file1` — <short summary>
- `path/to/file2` — <short summary>

**Next Immediate Step:**
<One concrete, ready-to-execute action for the next turn.>

**Open Blockers / Questions:**
- <none, or 1-2 short bullets>
```

> **Next step for you:** Run `/compact` now while this context is warm, or copy the handoff above into a fresh chat to continue at a fraction of the token cost.

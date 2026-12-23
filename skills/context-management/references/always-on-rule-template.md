# Optional Always-On Global Rule Template (Hybrid Pattern)

Why keep this tiny rule alongside the `context-management` skill?
* A **Skill** loads only on demand, so passive habits like targeted edits and parallel tool batching will not fire during ordinary coding prompts.
* This **~200-token Always-On Rule** acts like muscle memory on every turn—while the heavy workflows (audits, handoffs, deep routing tables) stay unloaded inside the Skill until you ask for them.

## Ready-to-Copy Rule Block

Copy the block below into your tool's always-on rules file:
* **Antigravity:** `~/.gemini/config/GEMINI.md` or workspace `GEMINI.md` / `AGENTS.md`
* **Claude Code:** `~/.claude/CLAUDE.md` or repo `CLAUDE.md`
* **Cursor / Codex:** `AGENTS.md` or project rules

```markdown
## Context Efficiency (Always-On Guardrails)
- **Batch tool calls:** Run independent reads, searches, and checks in parallel.
- **Filter before reading:** Read files under 300 lines directly. For files over 500 lines or multi-file scans, filter first with `rg`, `jq`, `head`/`tail`, or a short script.
- **Targeted edits:** Use small diffs/patches. Never rewrite a whole file for a localized change.
- **Trim noise & stop loops:** Pass quiet flags or pipe verbose logs through `tail`/grep. Stop and rethink after 2 failed retries.
- **Delegate wisely:** Use Economy/Fast subagents only for multi-file scans (>3 files), noisy outputs (>10 KB), or parallel batch jobs.
- **Milestone handoffs:** When a task finishes or context grows long, share a brief (<300 words) and remind me to `/compact` or open a fresh chat.
```

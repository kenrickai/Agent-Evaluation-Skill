---
name: context-management
description: >-
  Audit and reduce AI agent token usage across 3 layers: context discipline,
  tiered model routing, and execution leverage. Use when the user asks to
  optimize token costs, audit context or rule bloat, prepare a clean fresh-chat
  or /compact handoff, set up context-management rules, or filter large files
  and logs before reasoning.
---

# Context Management (3-Layer Token Optimization)

Keep reasoning focused on clean, filtered inputs. Never haul raw data dumps,
repeat failed loops, or rewrite whole files for small edits.

## The 3-Layer Framework

| Layer | Agent-Executable Habits |
| :--- | :--- |
| **1. Context Discipline** | Batch independent reads and searches in parallel. Keep prompt caches intact (avoid toggling tools or editing pinned docs mid-task). Suggest `/compact` or a fresh chat at natural milestones (~50-60% of window or ~80k-150k tokens). |
| **2. Smart Routing** | Read files `< 300` lines / `< 15 KB` directly. Filter files `> 500` lines with `rg`, `jq`, `head`/`tail`, or a short script first. Delegate multi-file exploration (`> 3` files), noisy outputs (`> 10 KB`), or parallel batch jobs to an Economy/Fast tier subagent (e.g., Gemini Flash / Flash-Lite, Claude Haiku, GPT-4o-mini). Keep Frontier/Reasoning tier models for architecture, hard bugs, and final judgment. |
| **3. Execution Leverage** | Make targeted diffs instead of rewriting whole files. Truncate verbose command output (`--quiet`, `tail -n 50`, or log-to-file + grep). Stop and rethink after 2 failed retry attempts. Turn repeated parsing or checks into reusable scripts. |

## Workflows

### 1. Audit Workspace Context Bloat

Run the zero-dependency audit script to measure rule sizes, skill sizes, and
oversized text files that should be filtered before reading:

```bash
python skills/context-management/scripts/context_audit.py <target_dir>
```

* Script: [context_audit.py](./scripts/context_audit.py)
* Add `--json` for machine-readable output, `--top 15` to list more large files, or `--large-kb 25` to tighten the file-size threshold.
* Use the report to trim bloated always-on rules (target under ~1,500 tokens total), keep `SKILL.md` files concise, and move bulky reference material into `references/`.

### 2. Prepare a Clean Session Handoff

When a milestone finishes or a chat grows long:

1. Read [handoff-template.md](./references/handoff-template.md).
2. Write a crisp handoff brief strictly under 300 words with only verified facts, exact file paths, and the single next action.
3. Remind the user to run `/compact` or paste the brief into a fresh chat.

### 3. Route Heavy or Multi-File Work

Before scanning large datasets, debugging multi-file issues, or spawning subagents:

1. Read [routing-and-thresholds.md](./references/routing-and-thresholds.md).
2. Apply the direct-read vs. filter-first cutoff (`< 300` vs. `> 500` lines).
3. Apply the subagent break-even check before delegating so delegation actually reduces total token spend.

### 4. Set Up Passive Per-Turn Guardrails (Hybrid Pattern)

Skills load on demand, so everyday habits like targeted edits and parallel batching
do not fire automatically unless paired with a tiny always-on rule:

1. Read [always-on-rule-template.md](./references/always-on-rule-template.md).
2. Copy or adapt the ~200-token rule block into the user's `GEMINI.md`, `AGENTS.md`, `CLAUDE.md`, or global rules file.
3. Keep the skill itself for on-demand audits, handoffs, and heavy-task routing.

## Verification Checklist

Before closing any context-optimization task, verify:

* [ ] No raw file over 500 lines was dumped whole into the main thread when a filter worked.
* [ ] Independent tool calls were batched in parallel turns where possible.
* [ ] Code edits used targeted diffs rather than full-file rewrites.
* [ ] Handoff summaries stay under 300 words and list exact verified file paths.
* [ ] If an audit ran, `context_audit.py` exited with code `0` and all findings were summarized clearly.

# Context Management Skill (Hybrid 3-Layer Token Optimization)

A practical, open-standard **Agent Skill** + tiny **Always-On Rule template** designed to cut AI coding agent token costs without hurting output quality.

Compatible with **Antigravity**, **Claude Code**, **Cursor**, **Codex**, and the universal **Skills CLI** (`npx skills`).

---

## Why Hybrid (Skill + Tiny Always-On Rule)?

Putting everything into a single rule bloats every chat turn. Putting everything into an on-demand skill means everyday habits (like making small diffs instead of rewriting whole files) stop firing during normal coding prompts.

The **Hybrid Pattern** gives you the best of both worlds:

* **Tiny Always-On Rule (~200 tokens):** Acts like muscle memory on every turn—parallel tool calls, filter-before-reading, targeted edits, log truncation, and a 2-retry cap.
* **On-Demand Skill (`SKILL.md`):** Costs almost zero context until you trigger it—handles repo bloat audits, clean session handoffs, heavy-task routing, and threshold guides.

```mermaid
flowchart LR
    U["User Task"] --> R["Tiny Always-On Rule (~200 tokens)<br>Passive per-turn guardrails"]
    U --> S["On-Demand Skill (SKILL.md)<br>Loaded only when triggered"]
    S --> W1["Context & Bloat Audit<br>(runs context_audit.py)"]
    S --> W2["Clean Session Handoff<br>(handoff-template.md)"]
    S --> W3["Smart Routing & Thresholds<br>(routing-and-thresholds.md)"]
    R -.->|"Every turn"| E["Lean, Low-Cost Execution"]
    W1 & W2 & W3 --> E
```

---

## The 3-Layer Framework

| Layer | Focus | Key Upgrades Built In |
| :--- | :--- | :--- |
| **1. Context Discipline** | Keep the window lean before reasoning | Parallel tool batching, prompt-cache hygiene, milestone handoffs (~80k-150k tokens / ~50-60% window instead of 400k), clear agent-vs-user boundary. |
| **2. Smart Routing** | Match work to the right cost tier | Direct-read vs. filter-first cutoffs (`< 300` vs. `> 500` lines), vendor-neutral Economy vs. Frontier tiers, subagent break-even rule. |
| **3. Execution Leverage** | Stop paying to repeat work | Targeted diffs instead of full rewrites, quiet/truncated command logs, 2-retry cap, zero-dependency audit script. |

---

## Installation

### Option 1: Universal Skills CLI (Recommended)

```bash
npx skills add kenrickai/Agent-Evaluation-Skill
```

Or install the skill directly by name:

```bash
npx skills add kenrickai/Agent-Evaluation-Skill@context-management
```

### Option 2: Antigravity

Copy `skills/context-management/` into either:
* **Workspace:** `<your-project>/.agents/skills/context-management/`
* **Global:** `~/.gemini/config/skills/context-management/`

*(Optional Hybrid Step)* Paste the ~200-token rule block from [always-on-rule-template.md](skills/context-management/references/always-on-rule-template.md) into `~/.gemini/config/GEMINI.md` or your project's `GEMINI.md` / `AGENTS.md`.

### Option 3: Claude Code, Cursor, or Codex

Copy `skills/context-management/` into:
* **Claude Code:** `.claude/skills/context-management/` (or `~/.claude/skills/`)
* **Cursor / Codex:** `.agents/skills/context-management/`

---

## Usage Examples

### Trigger phrases for your agent
* *"Audit this project for context and rule bloat."*
* *"Prepare a clean handoff so I can run `/compact` or start a fresh chat."*
* *"Help me route this multi-file log investigation cheaply."*
* *"Set up the tiny always-on context-management rule for this repo."*

### Run the audit script directly

No packages to install—just Python 3:

```bash
python skills/context-management/scripts/context_audit.py .
```

Optional flags:
* `--json` — machine-readable JSON report
* `--top 15` — show up to 15 large text files (default: `10`)
* `--large-kb 25` — flag text files `>= 25 KB` (default: `50`)

Sample output:

```text
=== Context Audit Report ===
Target: /path/to/repo
Rules: 0 (~0 est. tokens) | Skills: 1 | Large text files (>=50 KB): 0

[Always-On Rules]
  (none found)

[Skills (SKILL.md)]
  - skills/context-management/SKILL.md: 72 lines, 3.9 KB, ~1003 tokens  [OK]

[Largest Text Files >= 50 KB]
  (none found)

[Recommendations]
  [OK] Workspace looks lean and well-scoped.
```

---

## Repository Layout

| Path | Purpose |
| :--- | :--- |
| `skills/context-management/SKILL.md` | Lean core skill (`< 150` lines) with Open Agent Skills frontmatter and 4 workflows. |
| `skills/context-management/references/routing-and-thresholds.md` | Direct-read vs. script cutoffs, vendor-neutral model tiers, subagent break-even rule, cache hygiene. |
| `skills/context-management/references/handoff-template.md` | Copy-ready template (`< 300` words) for `/compact` and fresh-chat handoffs. |
| `skills/context-management/references/always-on-rule-template.md` | Optional ~200-token global rule for passive per-turn guardrails. |
| `skills/context-management/scripts/context_audit.py` | Zero-dependency Python 3 auditor for rule bloat, skill sizes, and oversized text files. |
| `examples/sample-handoff.md` | Realistic example condensing a debugging session into a crisp handoff. |

---

## License

MIT License — see [LICENSE](LICENSE).

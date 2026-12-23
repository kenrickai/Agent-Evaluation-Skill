# Routing, Thresholds, and Cache Hygiene

Use these concrete cutoffs so you do not waste tokens over-engineering tiny tasks
or under-filtering huge ones.

## 1. Direct Read vs. Filter First

Writing a script to inspect a 40-line config file costs *more* tokens than just
reading it. Follow these cutoffs:

| File / Output Size | Recommended Action | Example |
| :--- | :--- | :--- |
| `< 300` lines or `< 15 KB` | Read directly. | Small config, helper module, single test file. |
| `300 - 500` lines | Read a targeted line range or search first. | `rg -n "pattern" file.py` then read matching lines. |
| `> 500` lines or multi-file scan | Filter deterministically first; read only the summary or matching slice. | `rg`, `jq`, `head`/`tail`, or a short Python snippet. |

## 2. Vendor-Neutral Model Tiers

Pick the tier based on the job, not the default model inherited by the session:

| Tier | Example Model Families | Best Used For |
| :--- | :--- | :--- |
| **Economy / Fast Tier** | Gemini Flash / Flash-Lite, Claude Haiku, GPT-4o-mini | Broad file discovery, log sifting, boilerplate, summarizing raw command outputs, simple refactors. |
| **Frontier / Reasoning Tier** | Gemini Pro, Claude Sonnet / Opus, o3 / GPT-5 | Architecture decisions, tricky root-cause debugging, multi-step synthesis, reviewing pre-filtered evidence. |

> **Note:** Mid-to-frontier models (such as Claude Sonnet) are priced much higher
> than Economy/Fast models. Do not group them into the cheap-labor tier.

## 3. Subagent Break-Even Rule

Every subagent starts with its own system prompt, tool definitions, and fresh
context window. That fixed overhead means delegating tiny tasks *increases*
total token spend.

**Delegate to an Economy/Fast subagent when ANY of these hold:**
* Multi-file exploration spanning more than **3 files**.
* Noisy intermediate output likely exceeding **10 KB** that you want isolated from the main thread.
* Independent, parallelizable batch work across multiple files or modules.

**Do NOT delegate when:**
* You just need a single quick file read, grep, or 5-line edit.
* You already know the exact file and line range to inspect.

## 4. Prompt Cache Hygiene

Most modern model providers cache the prefix of your conversation (system prompt,
tool definitions, pinned rules, earlier turns) at a large discount.

* **Do not toggle MCP servers or tool sets mid-task.** Changing tool definitions invalidates the cached prefix.
* **Avoid editing pinned top-of-chat reference files mid-conversation** unless the task actually requires changing them.
* **Compact or reset at natural milestones**, roughly around **50-60% of the active window (~80k-150k tokens)**—not 400k tokens. Waiting until 400k degrades answer quality ("context rot") and multiplies per-turn cost.
* **User vs. Agent boundary:** The agent cannot run user-only slash commands like `/compact` or change IDE auto-compact settings. When a session reaches a milestone or grows bloated, write a short handoff brief and remind the user to run `/compact` or open a fresh chat.

## 5. Output & Failure Discipline

* **Batch parallel tool calls:** Every turn re-sends the conversation history. Five independent reads in one turn cost far less than five sequential turns.
* **Truncate noisy command output:**
  * Test/build commands: pass quiet flags (e.g., `pytest -q`, `npm test -- --silent`) or pipe through `tail -n 50`.
  * Large logs: write to a temporary file and inspect only errors (`rg -n "ERROR|FAIL|Exception" out.log | head -n 40`).
* **2-Retry Cap:** If the same fix or command fails twice, stop retrying blindly. Read the actual error slice, state the hypothesis, and change approach—or ask the user if blocked.
* **Build the tool once:** If you need to parse, count, or validate the same format more than once, save a small reusable script instead of regenerating the logic each turn.

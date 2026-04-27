# Daily Reflection Tree

A deterministic decision tree that walks an employee through end-of-day reflection across three psychological axes — **Locus** (agency), **Orientation** (contribution vs entitlement), and **Radius** (self vs others).

Built as the DT Fellowship recruitment assignment.

> **No LLM at runtime.** The tree is the product. Same answers always produce the same path and the same reflection.

---

## Project structure

\`\`\`
dt-reflection-tree/
├── tree/
│   ├── reflection-tree.json       # The tree (30 nodes) — Part A core deliverable
│   └── tree-diagram.md            # Mermaid flowchart of the tree
├── agent/
│   ├── agent.py                   # Python CLI runtime — Part B
│   └── web/
│       └── index.html             # Single-file web UI — Part B bonus
├── transcripts/
│   ├── persona-1-script.txt
│   ├── persona-1-victim-entitled-narrow.md
│   ├── persona-2-script.txt
│   └── persona-2-victor-contributing-wide.md
├── docs/
│   └── write-up.md                # Design rationale (max 2 pages)
└── README.md
\`\`\`

---

## How to read the tree

The tree is a single JSON file at \`tree/reflection-tree.json\`. Every conversation path can be traced by reading the file alone — no code needed.

Each node has this shape:

\`\`\`json
{
  "id": "A1_Q2",
  "type": "question",
  "text": "Think of one moment today that didn't go the way you wanted...",
  "options": ["...", "...", "...", "..."],
  "signals": {
    "I keep replaying what I could have done differently": "axis1:internal",
    "It wouldn't have happened if something or someone had been different": "axis1:external"
  },
  "next": "A1_Q3"
}
\`\`\`

**Node types:**

| Type | What it does |
|---|---|
| \`start\` | Opens the session |
| \`question\` | Shows fixed options, captures answer, applies signal |
| \`decision\` | Internal routing (invisible to user) based on state |
| \`reflection\` | Insight or reframe based on the path so far |
| \`bridge\` | Transitions between axes |
| \`summary\` | Path-aware end-of-session synthesis |
| \`end\` | Closes the session |

**State accumulation:** Each option's signal (e.g., \`axis1:internal\`) increments a per-axis tally. After all questions in an axis, the dominant pole determines which reflection is shown. The summary node uses a lookup of 8 composite phrases — one per \`(axis1, axis2, axis3)\` dominant combination.

**Tie-breaks** are deterministic — they default to the growth pole (internal / contribution / wide). Documented in \`metadata.tie_break_rule\` of the JSON.

---

## How to run the Python agent

Requires Python 3.8+. No third-party dependencies.

**Interactive session:**

\`\`\`bash
python3 agent/agent.py
\`\`\`

You'll be walked through the tree. Type a number (1–5) at each question.

**Reproduce a sample transcript:**

\`\`\`bash
python3 agent/agent.py --script transcripts/persona-1-script.txt
python3 agent/agent.py --script transcripts/persona-2-script.txt
\`\`\`

The script files are plain text — one option string per line. The agent replays them and produces deterministic output.

---

## How to open the web UI

\`\`\`bash
open agent/web/index.html
\`\`\`

(On Mac. On Linux: \`xdg-open\`. On Windows: \`start\`.)

The web UI is a single self-contained HTML file. It loads the same \`reflection-tree.json\` and walks it with the same logic as the Python agent. No build step. No server. No network calls.

---

## Sample transcripts

Two sample runs show how different answer patterns produce different reflections:

- **\`transcripts/persona-1-victim-entitled-narrow.md\`** — Riya, an employee leaning external / entitlement / narrow. Hits the heaviest composite phrase ("today was heavy, and most of it landed on you...").
- **\`transcripts/persona-2-victor-contributing-wide.md\`** — Arjun, leaning internal / contribution / wide. Hits the rarest composite phrase ("you steered, you gave, and you were thinking about more than yourself...").

Both transcripts are reproducible by re-running the agent with the matching script file. Determinism verified.

---

## Design rationale

See \`docs/write-up.md\` for the full design rationale — why these specific questions, how the branching was built, what trade-offs were made, what I'd improve with more time, and how I worked with AI on the design.

---

## Constraints upheld

- **No LLM calls at runtime.** Both runtimes use only standard libraries. No imports of \`anthropic\`, \`openai\`, \`requests\`, or any HTTP client. Verified.
- **Fully deterministic.** Same answers always produce the same path and the same closing reflection. Verified by re-running the persona scripts.
- **Fixed options only.** No free-text input anywhere in the user interaction.
- **No moralizing.** Both ends of every spectrum receive respectful, honest reflections. The tree guides; it does not grade.

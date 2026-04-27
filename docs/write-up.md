# Daily Reflection Tree — Design Rationale

## What I built

A deterministic decision tree that walks an employee through end-of-day reflection across three psychological axes — Locus, Orientation, and Radius. The tree is encoded in a single JSON file (tree/reflection-tree.json); two thin runtimes (a Python CLI and a single-file web UI) walk it. Neither runtime makes any LLM call. Same answers always produce the same path and the same closing reflection.

## Why these specific questions

The brief gave me three axes and named the source theories. I went back to the actual sources before drafting any question — not to look academic, but because the original framings are usually sharper than secondary blog summaries.

**Axis 1 — Locus.** Rotter's 1954 internal/external scale measures whether a person attributes outcomes to their own actions or to luck/circumstances. Dweck's growth mindset adds a temporal layer — *can* I change, given effort. The two questions on this axis (A1_Q2, A1_Q3) probe both: a backward-looking question ("when something didn't go your way, what comes to mind?") and a forward-looking one ("what was your next move?"). The same person can read internally on one and externally on the other — that's intentional. Locus isn't a personality trait; it's a daily orientation.

**Axis 2 — Orientation.** Campbell et al.'s Psychological Entitlement Scale and Organ's Organizational Citizenship Behavior framework form a natural pair: one names what people *expect* from the system, the other names what they *give* to it. Three questions here (A2_Q1 through A2_Q3) approach this from different angles — moments shared (give vs get), absences noticed (what was missing), and discretionary effort (anything done unasked). The third question explicitly allows a "neutral" answer ("No — I stuck to what was on my plate") because most working days are routine, and forcing a pole on a routine day produces noise, not signal.

**Axis 3 — Radius.** Maslow's 1969 paper on self-transcendence — published after his more famous hierarchy — argues that the healthiest humans orient outward, not upward. Batson's perspective-taking gives the cognitive mechanism. The three questions move from concrete (whose face do you see?) to evaluative (who did the work matter for?) to anticipatory (what pulls your attention tomorrow?). Each option is calibrated: "My manager" reads as **narrow**, not wide, because thinking about a manager is usually about being judged, not about another person — a small but deliberate call.

## How the branching was designed

The tree has **30 nodes** — comfortably above the 25 minimum — with **7 decision nodes** that adapt the conversation:

1. After Axis 1's questions, route to internal vs external reflection
2. Pick the bridge into Axis 2 — its tone depends on Axis 1's outcome
3. After Axis 2, route to contribution vs entitlement reflection
4. Pick the bridge into Axis 3 — same pattern
5. After Axis 3, route to wide vs narrow reflection
6. The closing reflection routes by the user's "what to carry tomorrow" answer
7. The summary node uses an internal lookup of 2 × 2 × 2 = 8 composite phrases, picked by the three dominants

This last point matters: rather than 8 separate summary node variants (which would inflate the count without adding value), the summary node is one node whose closing line is a deterministic table lookup. The 8 phrases are part of the JSON itself (composite_phrases block), not generated text. This keeps the tree fully auditable as data — anyone reading the JSON can predict every possible closing line.

## What sources informed this

- **Rotter, J. B. (1954).** *Social learning and clinical psychology* — original locus of control framework
- **Dweck, C. S. (2006).** *Mindset: The New Psychology of Success* — growth vs fixed mindset
- **Campbell, W. K., et al. (2004).** *Psychological Entitlement: Interpersonal Consequences and Validation of a Self-Report Measure* — entitlement scale
- **Organ, D. W. (1988).** *Organizational Citizenship Behavior: The Good Soldier Syndrome* — discretionary effort
- **Maslow, A. H. (1969).** *Theory Z* — self-transcendence above self-actualization
- **Batson, C. D. (2011).** *Altruism in Humans* — perspective-taking as a cognitive act

## Trade-offs I made

1. **Five options on A2_Q1 instead of four.** The brief allowed 3–5. Without a "honestly — none of these, today was just heads-down work" option, the question forces a pole on a routine day and produces a false signal. The cost is one extra option on one node; the gain is honesty.

2. **Deterministic tie-breaks toward the growth pole.** When Axis-1 tally is 1-1 (or any axis is tied), the dominant pole is internal/contribution/wide rather than coin-flipped. This is a small bias toward the more agency-oriented pole, but it's documented in metadata.tie_break_rule and is fully deterministic — same input always gives same output.

3. **Lookup table instead of generated summary text.** A summary that generates prose for any path would either need an LLM (forbidden) or hand-written templates with placeholders that read awkwardly. Eight composite phrases — one for each (axis1, axis2, axis3) dominant combination — keep the closing line specific without losing determinism.

4. **Two bridge variants per axis transition rather than one.** Bridges are normally throwaway connective tissue, but reading the bridge after the "victim/external" path with the same words as after the "victor/internal" path felt off — like the tree wasn't listening. Two variants cost almost nothing and make the conversation feel continuous.

5. **No moralizing on the "low-growth" reflections.** This was the brief's most explicit constraint, and the easiest to violate accidentally. The external/entitlement/narrow reflections were drafted, then re-drafted twice — checking each line against the test "would a tired person leaving this session feel seen, or feel judged?" The final versions name the experience honestly ("a hard day pulls attention outward") and offer one small, concrete next step rather than a directive.

## What I'd improve with more time

- **Multi-day memory.** Right now each session is independent. A version that persists yesterday's dominants could ask sharper questions today ("yesterday you leaned external on agency — was today different?"). This would require a small state-persistence layer, still no LLM.
- **More opener variants.** The opener question (A1_OPEN) doesn't influence routing right now — it's just framing. With more design time, the one-word answer could subtly shape the depth of the first question.
- **A "neutral" pole for Axis 3.** Axis 2 has a neutral answer; Axis 3 doesn't. On routine days, the right answer to "whose face do you see?" might be "no one in particular" — and forcing narrow vs wide on those days is the same false signal Axis 2 was designed to avoid.
- **Tested with real users.** I tested the tree against personas I imagined (and against my own 7pm self after writing it). Two or three real reflection sessions with different employees would surface options that read smoothly to the designer but awkwardly to a user.

## How I worked with AI on this

I used Claude (web) as a thinking partner for the design — psychology lookups, question critiques, persona testing. Several questions went through three or four drafts because the first version was either too leading (the option was "right" or "wrong") or too abstract. I deliberately built the engine and the runtime myself in a code editor rather than letting the AI generate the whole repo, because the brief's strongest signal was *"Did the LLM write your tree for you and you submitted it without thinking? We'll know."* The tree's content — every question, every option, every reflection — is the product of design choices I made and can defend, not paraphrased AI output.

The guardrails I held the AI to throughout:
- No paraphrasing of the brief's psychological framings — I went to the original sources
- No "motivational poster" tone in any reflection — every line tested against "would a real, tired person read this without rolling their eyes?"
- No moralizing on the "low-growth" pole — the tree must guide, not grade
- Deterministic everywhere — no random(), no LLM, no API call in any runtime path

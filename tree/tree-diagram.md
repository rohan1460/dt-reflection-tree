# Daily Reflection Tree — Visual Diagram

This is the full branching structure of the reflection tree. Decision nodes are diamond-shaped; reflections, bridges, and questions are rectangles. Branches show how the tree adapts to the user's accumulated state.

```mermaid
flowchart TD
    START([START: Take a breath...])
    A1_OPEN[/"A1_OPEN: One word for today?<br/>Heavy / Productive / Mixed / Frustrating / Quiet"/]
    A1_Q2[/"A1_Q2: One moment that didn't go your way..."/]
    A1_Q3[/"A1_Q3: After that moment, what was your next move?"/]
    DEC_A1_DOM{DEC_A1_DOMINANT}
    A1_R_INT[A1_R_INT: You saw your hand on the wheel...]
    A1_R_EXT[A1_R_EXT: A hard day pulls attention outward...]
    DEC_A1_BR{DEC_A1_BRIDGE}
    BR_A1_A2_INT[BRIDGE: So you saw where you steered...]
    BR_A1_A2_EXT[BRIDGE: Whatever today asked of you...]

    A2_Q1[/"A2_Q1: Pick the moment most true of today..."/]
    A2_Q2[/"A2_Q2: What was missing today?"/]
    A2_Q3[/"A2_Q3: Anything you did unasked?"/]
    DEC_A2_DOM{DEC_A2_DOMINANT}
    A2_R_CON[A2_R_CONTRIB: You gave more than the day asked...]
    A2_R_ENT[A2_R_ENTITLE: Some days the ledger feels off...]
    DEC_A2_BR{DEC_A2_BRIDGE}
    BR_A2_A3_CON[BRIDGE: How you steered, what you gave...]
    BR_A2_A3_ENT[BRIDGE: Now the widest question — who was in your head?]

    A3_Q1[/"A3_Q1: Whose face do you see?"/]
    A3_Q2[/"A3_Q2: Who did today's work matter for?"/]
    A3_Q3[/"A3_Q3: Tomorrow — what pulls your attention?"/]
    DEC_A3_DOM{DEC_A3_DOMINANT}
    A3_R_WIDE[A3_R_WIDE: Self-transcendence — work felt meaningful...]
    A3_R_NAR[A3_R_NARROW: The world shrank to your size...]

    SUMMARY[SUMMARY: Path-aware synthesis +<br/>1-of-8 composite phrase]
    CLOSING_Q[/"CLOSING_Q: One thing to carry into tomorrow"/]
    DEC_CLOSE{DEC_CLOSING}
    CL_GROWTH[CLOSING_R_GROWTH: Small choices, repeated...]
    CL_REST[CLOSING_R_REST: Put it down. Sleep well.]
    END([END: See you tomorrow])

    %% Axis 1
    START --> A1_OPEN
    A1_OPEN --> A1_Q2
    A1_Q2 --> A1_Q3
    A1_Q3 --> DEC_A1_DOM
    DEC_A1_DOM -->|internal| A1_R_INT
    DEC_A1_DOM -->|external| A1_R_EXT
    A1_R_INT --> DEC_A1_BR
    A1_R_EXT --> DEC_A1_BR
    DEC_A1_BR -->|internal| BR_A1_A2_INT
    DEC_A1_BR -->|external| BR_A1_A2_EXT

    %% Axis 2
    BR_A1_A2_INT --> A2_Q1
    BR_A1_A2_EXT --> A2_Q1
    A2_Q1 --> A2_Q2
    A2_Q2 --> A2_Q3
    A2_Q3 --> DEC_A2_DOM
    DEC_A2_DOM -->|contribution| A2_R_CON
    DEC_A2_DOM -->|entitlement| A2_R_ENT
    A2_R_CON --> DEC_A2_BR
    A2_R_ENT --> DEC_A2_BR
    DEC_A2_BR -->|contribution| BR_A2_A3_CON
    DEC_A2_BR -->|entitlement| BR_A2_A3_ENT

    %% Axis 3
    BR_A2_A3_CON --> A3_Q1
    BR_A2_A3_ENT --> A3_Q1
    A3_Q1 --> A3_Q2
    A3_Q2 --> A3_Q3
    A3_Q3 --> DEC_A3_DOM
    DEC_A3_DOM -->|wide| A3_R_WIDE
    DEC_A3_DOM -->|narrow| A3_R_NAR

    %% Synthesis & Close
    A3_R_WIDE --> SUMMARY
    A3_R_NAR --> SUMMARY
    SUMMARY --> CLOSING_Q
    CLOSING_Q --> DEC_CLOSE
    DEC_CLOSE -->|growth answer| CL_GROWTH
    DEC_CLOSE -->|rest answer| CL_REST
    CL_GROWTH --> END
    CL_REST --> END

    %% Styling
    classDef question fill:#e3f2fd,stroke:#1976d2,stroke-width:2px,color:#000
    classDef reflection fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#000
    classDef decision fill:#fff3e0,stroke:#f57c00,stroke-width:2px,color:#000
    classDef bridge fill:#e8f5e9,stroke:#388e3c,stroke-width:2px,color:#000
    classDef terminal fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#000

    class A1_OPEN,A1_Q2,A1_Q3,A2_Q1,A2_Q2,A2_Q3,A3_Q1,A3_Q2,A3_Q3,CLOSING_Q question
    class A1_R_INT,A1_R_EXT,A2_R_CON,A2_R_ENT,A3_R_WIDE,A3_R_NAR,CL_GROWTH,CL_REST reflection
    class DEC_A1_DOM,DEC_A1_BR,DEC_A2_DOM,DEC_A2_BR,DEC_A3_DOM,DEC_CLOSE decision
    class BR_A1_A2_INT,BR_A1_A2_EXT,BR_A2_A3_CON,BR_A2_A3_ENT bridge
    class START,END,SUMMARY terminal
```

## Reading the diagram

- **Blue rectangles** = question nodes (user picks an option)
- **Purple rectangles** = reflection nodes (insight shown to user)
- **Orange diamonds** = decision nodes (internal routing, invisible to user)
- **Green rectangles** = bridge nodes (transitions between axes)
- **Pink rectangles** = terminal/synthesis nodes (start, summary, end)

## Branching summary

The tree has **7 decision points** that adapt the conversation:

1. **DEC_A1_DOMINANT** — picks Axis 1 reflection based on internal vs external locus
2. **DEC_A1_BRIDGE** — picks the bridge variant continuing the user's tone
3. **DEC_A2_DOMINANT** — picks Axis 2 reflection based on contribution vs entitlement
4. **DEC_A2_BRIDGE** — picks the bridge into Axis 3
5. **DEC_A3_DOMINANT** — picks Axis 3 reflection based on wide vs narrow radius
6. **DEC_CLOSING** — routes the closing reflection (growth vs rest answer)
7. **(Implicit in SUMMARY)** — composite phrase lookup picks 1 of 8 closing lines based on (axis1 × axis2 × axis3) dominants

The tree therefore produces **2 × 2 × 2 = 8 distinct closing experiences**, plus 2 closing reflection variants, for a total of 16 possible end-states — all deterministic from the user's answers.
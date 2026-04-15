## Deciding fluxes
- full select querys may vary from objectives
so sometimes we must have 2 endpoints doing almost the same thing but changing how to delivery data,
- we dont actually have to implement everything , but the descriptions of the tools must be perfect so the AI will understand what tool is more adequated to the situation

<step 1> Receive user request
    |
    v
<step 2> Run exploratory queries (discover relationships, patterns)
    |  ← Result: raw intermediate data
    |  ← Toons? NO
    v
<step 3> Generate refined queries based on exploration
    |  ← Result: consolidated intermediate data
    |  ← Toons? NO
    v
<step 4> Execute final query
    |  ← Result: final data
    |
    +--> If delivering raw data to another system → Toons? NO
    |
    +--> If delivering visualization, email, report, or other interpretable format → Toons? YES
    v
<step 5> Deliver to user or another agent
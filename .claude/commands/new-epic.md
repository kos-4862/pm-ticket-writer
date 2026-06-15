Create a Jira Epic ticket using the PM Ticket Standard.

An Epic spans multiple sprints and contains 2-3+ User Stories. If the work fits in one sprint, suggest downgrading to a Story.

Input from user: $ARGUMENTS

Steps:
1. If input is provided, extract: initiative overview, business value, scope, timeline phases
2. Ask only for missing information — especially: What stories are included? What is the timeline?
3. Validate sizing: Does this truly span multiple sprints? If not, suggest Story instead.
4. Apply strict PM boundary: WHAT and WHY only, no HOW
5. Use the Epic template from templates/epic.md
6. Run all 5 quality gates
7. Output clean markdown ready to paste into Jira

If no input provided, ask: "Describe the initiative — what business goal does it achieve and roughly how long will it take?"
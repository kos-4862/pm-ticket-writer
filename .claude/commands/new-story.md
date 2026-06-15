Create a Jira Story ticket using the PM Ticket Standard.

A Story is a user-facing feature completable in one sprint. Format: "As a {persona}, I want {feature}, so that {benefit}."

Input from user: $ARGUMENTS

Steps:
1. If input is provided, extract: persona, feature/goal, business value, module, any related tickets
2. Ask only for information that is missing — do not re-ask what was already provided
3. Apply PM boundary: describe WHAT and WHY, never HOW
4. Use the Story template from templates/story.md
5. Run all 5 quality gates before presenting
6. Output clean markdown ready to paste into Jira

If no input provided, ask: "Describe the feature — who needs it and what problem it solves."
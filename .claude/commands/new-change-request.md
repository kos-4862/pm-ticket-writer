Create a Jira Change Request ticket using the PM Ticket Standard.

Change Requests use AS-IS / TO-BE format describing observable behavior changes from the user perspective.

Input from user: $ARGUMENTS

Steps:
1. If input is provided, extract: current behavior (AS-IS), problem with it, desired behavior (TO-BE)
2. Ask only for missing information — especially: What modules are affected? Is there a migration plan?
3. Apply strict PM boundary: AS-IS and TO-BE must describe observable behavior only, not technical changes
4. Assess regression risk: Low / Medium / High
5. Use the Change Request template from templates/change-request.md
6. Run all 5 quality gates
7. Output clean markdown ready to paste into Jira

If no input provided, ask: "Describe what currently happens, what's wrong with it, and what should happen instead."
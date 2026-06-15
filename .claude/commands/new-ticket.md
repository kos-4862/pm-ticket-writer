Create a Jira ticket using the PM Ticket Standard.

Determine ticket type from user input, then generate the appropriate ticket.

Input from user: $ARGUMENTS

Steps:
1. Identify ticket type from input:
   - New feature / user need → Story (default) or Epic (if multi-sprint)
   - Behavior change → Change Request
   - Something broken → Bug Report
   - Tech debt / refactoring → Task
   - Test coverage → E2E Test Case
   - Complex Story breakdown → Sub-task

2. If type is unclear, ask:
   > What type of ticket do you need?
   > 1. New Feature (Epic / Story / Task)
   > 2. Change Request
   > 3. Bug Report
   > 4. E2E Test Case

3. Ask only for missing information — skip what was already provided

4. Apply PM boundary calibration:
   - New Feature / Change Request: STRICT — no code, no technical details
   - Bug Report: RELAXED — user-visible errors OK
   - E2E Test Case: RELAXED — UI element names OK

5. Use the correct template from the templates/ directory

6. Run all 5 quality gates before presenting output

7. Output clean markdown ready to paste into Jira
Create a Jira Bug Report using the PM Ticket Standard.

Bug reports use RELAXED PM boundary: user-visible error messages, URLs, and HTTP status codes shown in the browser are acceptable.

Input from user: $ARGUMENTS

Steps:
1. If input is provided, extract: what happened, steps to reproduce, expected vs actual behavior, environment
2. Ask only for missing information
3. Determine severity: Critical (system down) / High (major feature broken) / Medium (feature broken with workaround) / Low (minor issue)
4. Use the Bug Report template from templates/bug-report.md
5. Run quality gates (relaxed PM boundary for bug reports)
6. Output clean markdown ready to paste into Jira

If no input provided, ask: "Describe the bug — what happened and how to reproduce it."
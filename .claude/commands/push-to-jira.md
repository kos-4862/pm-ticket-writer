Push a PM ticket (markdown) directly to Jira using the jira_wrapper.py tool.

Input: $ARGUMENTS — either a ticket in markdown format, or a file path to a ticket .md file

Steps:
1. Read the ticket content (from input or file)
2. Extract from the ticket:
   - Ticket type (Epic/Story/Task/Bug → map to Jira issue type)
   - Summary: first meaningful heading or User Story line
   - Project key: ask user if not provided
   - Priority: from Severity/Priority section if present (default: Medium)
3. Confirm with user before creating:
   - Show: Project, Type, Summary, Priority
   - Ask: "Create this ticket in Jira? (yes/no)"
4. Run:
   ```
   python tools/jira_wrapper.py create <PROJECT> "<summary>" \
     --type <IssueType> \
     --description-file <ticket_file> \
     --priority <Priority>
   ```
5. Report the created ticket key and URL

Requirements:
- JIRA_INSTANCE_URL, JIRA_USER_EMAIL, JIRA_API_KEY must be set as environment variables
- See tools/jira_wrapper.py for setup instructions
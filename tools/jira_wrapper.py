#!/usr/bin/env python3
"""
Jira API Wrapper

Authenticate via environment variables:
    export JIRA_INSTANCE_URL=https://yourcompany.atlassian.net
    export JIRA_USER_EMAIL=your@email.com
    export JIRA_API_KEY=your_api_token

Usage:
    python jira_wrapper.py search "assignee=currentUser() AND status!=Done"
    python jira_wrapper.py get PROJ-123
    python jira_wrapper.py my-issues
    python jira_wrapper.py my-issues --project PROD
    python jira_wrapper.py create PROD "Task title" --type Story --description "Description"
    python jira_wrapper.py update PROJ-123 --description "Updated description"
    python jira_wrapper.py comment PROJ-123 "Comment text"
    python jira_wrapper.py transition PROJ-123 "In Progress"
    python jira_wrapper.py transitions PROJ-123
    python jira_wrapper.py boards
"""

import sys
import json
import os
import base64
from urllib.request import Request, urlopen
from urllib.parse import urlencode, quote
from urllib.error import HTTPError


class JiraWrapper:

    def __init__(self):
        self.base_url = os.environ.get('JIRA_INSTANCE_URL', '').rstrip('/')
        self.email = os.environ.get('JIRA_USER_EMAIL', '')
        self.api_key = os.environ.get('JIRA_API_KEY', '')

        if not self.base_url:
            raise ValueError("JIRA_INSTANCE_URL environment variable is required")
        if not self.email:
            raise ValueError("JIRA_USER_EMAIL environment variable is required")
        if not self.api_key:
            raise ValueError("JIRA_API_KEY environment variable is required")

    def _get_auth_header(self):
        credentials = f"{self.email}:{self.api_key}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"

    def _request(self, endpoint, method='GET', data=None):
        url = f"{self.base_url}{endpoint}"
        headers = {
            'Authorization': self._get_auth_header(),
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        req = Request(url, headers=headers, method=method)
        if data:
            req.data = json.dumps(data).encode('utf-8')
        try:
            with urlopen(req, timeout=30) as response:
                body = response.read().decode()
                if not body:
                    return {'status': 'success', 'code': response.status}
                return json.loads(body)
        except HTTPError as e:
            error_body = e.read().decode() if e.fp else ''
            raise Exception(f"Jira API Error: {e.code} {e.reason} - {error_body}")

    def search(self, jql, max_results=50, fields=None):
        """Search issues by JQL query."""
        if fields is None:
            fields = ['key', 'summary', 'status', 'priority', 'assignee',
                      'duedate', 'updated', 'parent', 'subtasks', 'issuetype', 'resolutiondate']
        endpoint = "/rest/api/3/search/jql"
        data = {'jql': jql, 'maxResults': max_results, 'fields': fields}
        result = self._request(endpoint, method='POST', data=data)
        return {
            'issues': result.get('issues', []),
            'total': result.get('total', 0),
        }

    def get_issue(self, issue_key):
        """Get single issue by key (e.g. PROJ-123)."""
        return self._request(f"/rest/api/3/issue/{issue_key}")

    def get_my_issues(self, max_results=100, project_filter=None):
        """Get issues assigned to current user (status != Done)."""
        jql_parts = [f'assignee = "{self.email}"', "statusCategory != Done"]
        if project_filter:
            jql_parts.append(f"project = {project_filter}")
        jql = " AND ".join(jql_parts) + " ORDER BY priority DESC, updated DESC"
        return self.search(jql, max_results)

    def list_boards(self):
        """List all available Jira boards."""
        result = self._request("/rest/agile/1.0/board")
        return result.get('values', [])

    def create_issue(self, project, summary, issue_type="Task", description_md=None, priority=None, assignee=None):
        """
        Create a new Jira issue.

        Args:
            project:        Project key (e.g. "PROD")
            summary:        Issue title
            issue_type:     Task / Story / Bug / Epic / Sub-task
            description_md: Description in markdown (auto-converted to ADF)
            priority:       Highest / High / Medium / Low / Lowest
            assignee:       Email address of assignee
        """
        fields = {
            "project": {"key": project},
            "summary": summary,
            "issuetype": {"name": issue_type}
        }
        if description_md:
            fields["description"] = self._markdown_to_adf(description_md)
        if priority:
            fields["priority"] = {"name": priority}
        if assignee:
            account_id = self._resolve_email_to_account_id(assignee)
            if account_id:
                fields["assignee"] = {"accountId": account_id}
        return self._request("/rest/api/3/issue", method='POST', data={"fields": fields})

    def update_issue(self, issue_key, description_md=None, summary=None):
        """Update issue description or summary."""
        fields = {}
        if summary:
            fields['summary'] = summary
        if description_md:
            fields['description'] = self._markdown_to_adf(description_md)
        if not fields:
            raise ValueError("Provide description_md or summary to update")
        self._request(f"/rest/api/3/issue/{issue_key}", method='PUT', data={"fields": fields})
        return True

    def add_comment(self, issue_key, comment_md):
        """Add a markdown comment to an issue."""
        data = {"body": self._markdown_to_adf(comment_md)}
        return self._request(f"/rest/api/3/issue/{issue_key}/comment", method='POST', data=data)

    def get_transitions(self, issue_key):
        """List available status transitions for an issue."""
        result = self._request(f"/rest/api/3/issue/{issue_key}/transitions")
        return result.get('transitions', [])

    def transition_issue(self, issue_key, transition_name):
        """Transition issue to a new status by name (e.g. 'In Progress')."""
        transitions = self.get_transitions(issue_key)
        transition_id = None
        for t in transitions:
            if (t.get('name', '').lower() == transition_name.lower() or
                    t.get('to', {}).get('name', '').lower() == transition_name.lower()):
                transition_id = t.get('id')
                break
        if not transition_id:
            available = [t.get('name') for t in transitions]
            raise ValueError(f"Transition '{transition_name}' not found. Available: {available}")
        self._request(f"/rest/api/3/issue/{issue_key}/transitions",
                      method='POST', data={"transition": {"id": transition_id}})
        return True

    def _resolve_email_to_account_id(self, email):
        try:
            users = self._request(f"/rest/api/3/user/search?query={quote(email)}")
            if users:
                return users[0].get('accountId')
        except Exception:
            pass
        return None

    # -----------------------------------------------------------------------
    # Markdown → Atlassian Document Format (ADF)
    # -----------------------------------------------------------------------

    def _markdown_to_adf(self, md_text):
        """Convert markdown to ADF for Jira API.

        Supported: # headings, **bold**, [links](url),
                   - bullet lists, 1. numbered lists, | tables |,
                   > blockquotes, --- horizontal rules.
        """
        import re
        lines = md_text.split('\n')
        content = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            if line.strip() == '---':
                content.append({"type": "rule"})
                i += 1
                continue
            if line.startswith('# ') and not line.startswith('## '):
                content.append({"type": "heading", "attrs": {"level": 1},
                                 "content": self._parse_inline(line[2:].strip())})
                i += 1
                continue
            if line.startswith('## '):
                content.append({"type": "heading", "attrs": {"level": 2},
                                 "content": self._parse_inline(line[3:].strip())})
                i += 1
                continue
            if line.startswith('### '):
                content.append({"type": "heading", "attrs": {"level": 3},
                                 "content": self._parse_inline(line[4:].strip())})
                i += 1
                continue
            if line.startswith('> '):
                content.append({"type": "blockquote", "content": [
                    {"type": "paragraph", "content": self._parse_inline(line[2:].strip())}
                ]})
                i += 1
                continue
            if line.strip().startswith('|') and line.strip().endswith('|'):
                table_lines = []
                while i < len(lines) and lines[i].strip().startswith('|'):
                    table_lines.append(lines[i])
                    i += 1
                node = self._parse_table(table_lines)
                if node:
                    content.append(node)
                continue
            if line.strip().startswith('- '):
                items = []
                while i < len(lines) and lines[i].strip().startswith('- '):
                    items.append({"type": "listItem", "content": [
                        {"type": "paragraph", "content": self._parse_inline(lines[i].strip()[2:])}
                    ]})
                    i += 1
                content.append({"type": "bulletList", "content": items})
                continue
            if re.match(r'^\d+\.\s', line.strip()):
                items = []
                while i < len(lines) and re.match(r'^\d+\.\s', lines[i].strip()):
                    text = re.sub(r'^\d+\.\s', '', lines[i].strip())
                    items.append({"type": "listItem", "content": [
                        {"type": "paragraph", "content": self._parse_inline(text)}
                    ]})
                    i += 1
                content.append({"type": "orderedList", "content": items})
                continue
            content.append({"type": "paragraph", "content": self._parse_inline(line)})
            i += 1
        return {"type": "doc", "version": 1, "content": content}

    def _parse_inline(self, text):
        import re
        patterns = [
            (r'\[([^\]]+)\]\(([^)]+)\)', 'link'),
            (r'\*\*(.+?)\*\*', 'bold'),
        ]
        result = []
        remaining = text
        while remaining:
            earliest_match = None
            earliest_pos = len(remaining)
            match_type = None
            for pattern, ptype in patterns:
                m = re.search(pattern, remaining)
                if m and m.start() < earliest_pos:
                    earliest_match = m
                    earliest_pos = m.start()
                    match_type = ptype
            if earliest_match is None:
                if remaining:
                    result.append({"type": "text", "text": remaining})
                break
            if earliest_pos > 0:
                result.append({"type": "text", "text": remaining[:earliest_pos]})
            if match_type == 'link':
                result.append({"type": "text", "text": earliest_match.group(1),
                                "marks": [{"type": "link", "attrs": {"href": earliest_match.group(2)}}]})
            elif match_type == 'bold':
                result.append({"type": "text", "text": earliest_match.group(1),
                                "marks": [{"type": "strong"}]})
            remaining = remaining[earliest_match.end():]
        if not result and text:
            result.append({"type": "text", "text": text})
        return result

    def _parse_table(self, lines):
        if len(lines) < 2:
            return None
        header_cells = [c.strip() for c in lines[0].split('|')[1:-1]]
        data_start = 2 if len(lines) > 1 and all(
            c.strip().replace('-', '') == '' for c in lines[1].split('|')[1:-1]) else 1
        rows = [{"type": "tableRow", "content": [
            {"type": "tableHeader", "content": [
                {"type": "paragraph", "content": self._parse_inline(cell)}
            ]} for cell in header_cells
        ]}]
        for line in lines[data_start:]:
            cells = [c.strip() for c in line.split('|')[1:-1]]
            rows.append({"type": "tableRow", "content": [
                {"type": "tableCell", "content": [
                    {"type": "paragraph", "content": self._parse_inline(cell)}
                ]} for cell in cells
            ]})
        return {"type": "table", "attrs": {"isNumberColumnEnabled": False, "layout": "default"},
                "content": rows}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    try:
        wrapper = JiraWrapper()
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        print("Set environment variables: JIRA_INSTANCE_URL, JIRA_USER_EMAIL, JIRA_API_KEY", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]
    args = sys.argv[2:]

    # Parse --project flag
    project_filter = None
    if '--project' in args:
        idx = args.index('--project')
        if idx + 1 < len(args):
            project_filter = args[idx + 1]
            args = args[:idx] + args[idx + 2:]

    try:
        if command == 'search':
            if not args:
                print("Usage: jira_wrapper.py search '<JQL>'", file=sys.stderr)
                sys.exit(1)
            result = wrapper.search(args[0])
            print(json.dumps(result, indent=2))

        elif command == 'get':
            if not args:
                print("Usage: jira_wrapper.py get PROJ-123", file=sys.stderr)
                sys.exit(1)
            print(json.dumps(wrapper.get_issue(args[0]), indent=2))

        elif command == 'my-issues':
            result = wrapper.get_my_issues(project_filter=project_filter)
            print(json.dumps(result, indent=2))

        elif command == 'boards':
            print(json.dumps(wrapper.list_boards(), indent=2))

        elif command == 'create':
            if len(args) < 2:
                print("Usage: jira_wrapper.py create PROJ 'Summary' [--type Story] [--description 'MD'] [--priority High] [--assignee email]", file=sys.stderr)
                sys.exit(1)
            project, summary = args[0], args[1]
            issue_type, description, priority, assignee = "Task", None, None, None
            rest = args[2:]
            i = 0
            while i < len(rest):
                if rest[i] == '--type' and i + 1 < len(rest):
                    issue_type = rest[i + 1]; i += 2
                elif rest[i] == '--description-file' and i + 1 < len(rest):
                    with open(rest[i + 1], encoding='utf-8') as f:
                        description = f.read()
                    i += 2
                elif rest[i] == '--description' and i + 1 < len(rest):
                    description = rest[i + 1]; i += 2
                elif rest[i] == '--priority' and i + 1 < len(rest):
                    priority = rest[i + 1]; i += 2
                elif rest[i] == '--assignee' and i + 1 < len(rest):
                    assignee = rest[i + 1]; i += 2
                else:
                    i += 1
            result = wrapper.create_issue(project, summary, issue_type, description, priority, assignee)
            print(f"Created: {result.get('key')}")
            print(json.dumps(result, indent=2))

        elif command == 'update':
            if not args:
                print("Usage: jira_wrapper.py update PROJ-123 --description 'MD' | --description-file file.md | --summary 'New title'", file=sys.stderr)
                sys.exit(1)
            issue_key = args[0]
            description_md, summary = None, None
            rest = args[1:]
            if '--description-file' in rest:
                idx = rest.index('--description-file')
                with open(rest[idx + 1], encoding='utf-8') as f:
                    description_md = f.read()
            if '--description' in rest:
                idx = rest.index('--description')
                description_md = rest[idx + 1]
            if '--summary' in rest:
                idx = rest.index('--summary')
                summary = rest[idx + 1]
            if not description_md and not summary:
                print("Error: --description, --description-file, or --summary required", file=sys.stderr)
                sys.exit(1)
            wrapper.update_issue(issue_key, description_md=description_md, summary=summary)
            print(f"Updated: {issue_key}")

        elif command == 'comment':
            if len(args) < 2:
                print("Usage: jira_wrapper.py comment PROJ-123 'Comment text'", file=sys.stderr)
                sys.exit(1)
            wrapper.add_comment(args[0], args[1])
            print(f"Comment added to {args[0]}")

        elif command == 'transition':
            if len(args) < 2:
                print("Usage: jira_wrapper.py transition PROJ-123 'In Progress'", file=sys.stderr)
                sys.exit(1)
            wrapper.transition_issue(args[0], args[1])
            print(f"{args[0]} → '{args[1]}'")

        elif command == 'transitions':
            if not args:
                print("Usage: jira_wrapper.py transitions PROJ-123", file=sys.stderr)
                sys.exit(1)
            for t in wrapper.get_transitions(args[0]):
                print(f"  {t.get('name')} → {t.get('to', {}).get('name', '?')}")

        else:
            print(f"Unknown command: {command}", file=sys.stderr)
            sys.exit(1)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
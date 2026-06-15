#!/usr/bin/env python3
"""
Jira Processor for Daily-Ops
Formats Jira issues for readable output.

Usage:
    echo '{"issues": [...]}' | python jira_processor.py
"""

import sys
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List


def process_jira(data: Dict[str, Any]) -> str:
    """Process Jira issues and generate formatted output."""
    sections = []

    config = data.get('config', {})
    issues = data.get('issues', [])
    view = data.get('view', 'my-tasks')

    # Header
    sections.append(generate_header(config, issues, view))

    # Categorize by status
    categorized = categorize_issues(issues)

    # Blocked first (most important)
    if categorized['blocked']:
        sections.append(format_section('🔴 Blocked', categorized['blocked']))

    # In Progress
    if categorized['in_progress']:
        sections.append(format_section('🟡 In Progress', categorized['in_progress']))

    # To Do
    if categorized['to_do']:
        sections.append(format_section('🔵 To Do', categorized['to_do']))

    # In Review
    if categorized['in_review']:
        sections.append(format_section('🟣 In Review', categorized['in_review']))

    # Done (only recent)
    if categorized['done']:
        sections.append(format_section('✅ Done (recent)', categorized['done'][:3]))

    # Summary
    sections.append(generate_summary(issues))

    if not issues:
        sections.append("No tickets found.")

    return "\n\n".join(filter(None, sections))


def generate_header(config: Dict, issues: List, view: str) -> str:
    """Generate header with stats."""
    user_name = config.get('user', {}).get('name', 'User')

    # Count by status
    blocked = sum(1 for i in issues if is_status(i, ['blocked', 'waiting', 'on hold']))
    in_progress = sum(1 for i in issues if is_status(i, ['in progress', 'doing']))
    to_do = sum(1 for i in issues if is_status(i, ['to do', 'open', 'backlog']))
    in_review = sum(1 for i in issues if is_status(i, ['review', 'code review', 'testing']))

    title = "My Tasks" if view == 'my-tasks' else view.title()

    stats_parts = [f"{len(issues)} tickets"]
    if in_progress:
        stats_parts.append(f"{in_progress} in progress")
    if to_do:
        stats_parts.append(f"{to_do} to do")
    if blocked:
        stats_parts.append(f"{blocked} blocked")
    if in_review:
        stats_parts.append(f"{in_review} in review")

    stats = " | ".join(stats_parts)

    return f"📋 Jira — {title}\n\n{stats}"


def categorize_issues(issues: List) -> Dict:
    """Categorize issues by status."""
    result = {
        'blocked': [],
        'in_progress': [],
        'to_do': [],
        'in_review': [],
        'done': []
    }

    for issue in issues:
        formatted = format_issue(issue)

        if is_status(issue, ['blocked', 'waiting', 'on hold', 'impediment']):
            result['blocked'].append(formatted)
        elif is_status(issue, ['in progress', 'doing', 'active']):
            result['in_progress'].append(formatted)
        elif is_status(issue, ['to do', 'open', 'backlog', 'new']):
            result['to_do'].append(formatted)
        elif is_status(issue, ['review', 'code review', 'testing', 'qa']):
            result['in_review'].append(formatted)
        elif is_status(issue, ['done', 'closed', 'resolved', 'complete']):
            result['done'].append(formatted)
        else:
            # Default to to_do
            result['to_do'].append(formatted)

    return result


def is_status(issue: Dict, status_keywords: List[str]) -> bool:
    """Check if issue has a specific status."""
    fields = issue.get('fields', {})
    status = fields.get('status', {}).get('name', '').lower()
    return any(kw in status for kw in status_keywords)


def format_issue(issue: Dict) -> Dict:
    """Format a single issue."""
    fields = issue.get('fields', {})

    priority = fields.get('priority', {}).get('name', 'Medium')
    due_date = fields.get('duedate')
    summary = fields.get('summary', 'No summary')[:60]

    # Check for blockers
    blocked_by = None
    links = fields.get('issuelinks', [])
    for link in links:
        if link.get('type', {}).get('name', '').lower() == 'blocks':
            inward = link.get('inwardIssue', {})
            if inward:
                blocked_by = inward.get('key')
                break

    # Check if subtask and get parent
    is_subtask = fields.get('issuetype', {}).get('subtask', False)
    parent_key = None
    if is_subtask:
        parent_key = fields.get('parent', {}).get('key')

    # Get subtasks
    subtasks_raw = fields.get('subtasks', [])
    subtasks = []
    for st in subtasks_raw:
        st_fields = st.get('fields', {})
        subtasks.append({
            'key': st.get('key', ''),
            'summary': st_fields.get('summary', '')[:50],
            'priority': st_fields.get('priority', {}).get('name', 'Medium'),
            'status': st_fields.get('status', {}).get('name', 'Unknown')
        })

    return {
        'key': issue.get('key', ''),
        'summary': summary,
        'priority': priority,
        'due_date': due_date,
        'blocked_by': blocked_by,
        'status': fields.get('status', {}).get('name', 'Unknown'),
        'is_subtask': is_subtask,
        'parent_key': parent_key,
        'subtasks': subtasks
    }


def format_section(title: str, issues: List) -> str:
    """Format a section of issues with subtask hierarchy."""
    # Filter out subtasks that will be shown under their parents
    parent_keys = {i.get('key') for i in issues if i.get('subtasks')}

    # Separate: parents with subtasks, standalone issues, orphan subtasks
    parents_with_subtasks = []
    standalone = []

    for issue in issues:
        if issue.get('is_subtask'):
            # Only show subtask standalone if parent not in this section
            if issue.get('parent_key') not in parent_keys:
                standalone.append(issue)
        elif issue.get('subtasks'):
            parents_with_subtasks.append(issue)
        else:
            standalone.append(issue)

    # Count total including subtasks
    total = len(standalone) + len(parents_with_subtasks)
    for p in parents_with_subtasks:
        total += len(p.get('subtasks', []))

    lines = [f"{title} ({total})"]

    # First show parents with their subtasks
    for issue in parents_with_subtasks[:10]:
        lines.extend(format_issue_line(issue))
        subtasks = issue.get('subtasks', [])
        for idx, st in enumerate(subtasks):
            is_last = idx == len(subtasks) - 1
            prefix = "└─" if is_last else "├─"
            p_short = st.get('priority', 'M')[0]
            lines.append(f"    {prefix} {st['key']} [{p_short}] {st['summary']}")

    # Then show standalone issues
    for issue in standalone[:10]:
        lines.extend(format_issue_line(issue))

    return "\n".join(lines)


def format_issue_line(issue: Dict) -> List[str]:
    """Format a single issue as lines."""
    lines = []
    key = issue.get('key', '')
    summary = issue.get('summary', '')
    priority = issue.get('priority', 'Medium')
    due_date = issue.get('due_date')
    blocked_by = issue.get('blocked_by')

    # Priority indicator
    priority_short = priority[0] if priority else 'M'  # H/M/L

    lines.append(f"  • {key} [{priority_short}] {summary}")

    # Due date and blocker info
    extras = []
    if due_date:
        due_formatted = format_due_date(due_date)
        extras.append(f"⏳ Due: {due_formatted}")
    if blocked_by:
        extras.append(f"⛔ Blocked by: {blocked_by}")

    if extras:
        lines.append(f"    {' | '.join(extras)}")

    return lines


def format_due_date(due_date: str) -> str:
    """Format due date with overdue indicator."""
    try:
        due = datetime.strptime(due_date, '%Y-%m-%d').date()
        today = datetime.now().date()
        diff = (due - today).days

        if diff < 0:
            return f"{due.strftime('%b %d')} ⚠️ OVERDUE"
        elif diff == 0:
            return "Today"
        elif diff == 1:
            return "Tomorrow"
        elif diff <= 7:
            return f"{due.strftime('%b %d')} ({diff}d)"
        else:
            return due.strftime('%b %d')
    except:
        return due_date


def generate_summary(issues: List) -> str:
    """Generate summary statistics."""
    today = datetime.now().date()
    week_end = today + timedelta(days=7)

    overdue = 0
    due_this_week = 0

    for issue in issues:
        fields = issue.get('fields', {})
        due_date = fields.get('duedate')
        status = fields.get('status', {}).get('name', '').lower()

        if 'done' in status or 'closed' in status:
            continue

        if due_date:
            try:
                due = datetime.strptime(due_date, '%Y-%m-%d').date()
                if due < today:
                    overdue += 1
                elif due <= week_end:
                    due_this_week += 1
            except:
                pass

    parts = []
    if overdue:
        parts.append(f"⚠️ {overdue} overdue")
    if due_this_week:
        parts.append(f"📅 {due_this_week} due this week")

    if parts:
        return "📊 " + " | ".join(parts)
    return ""


def main():
    """Main entry point."""
    try:
        if sys.stdin.isatty():
            print("Error: No input provided. Pipe JSON data via stdin.", file=sys.stderr)
            sys.exit(1)

        data = json.load(sys.stdin)
        result = process_jira(data)
        print(result)

    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON - {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

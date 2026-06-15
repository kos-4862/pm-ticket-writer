# PM Ticket Writer — Claude Code Agent

A Claude Code agent that writes PM-level Jira tickets. Enforces PM boundary (WHAT/WHY, never HOW), B1 English, and 5 quality gates before output.

## What it does

- Asks discovery questions — only what's missing
- Enforces PM boundary: WHAT and WHY, never HOW
- Generates structured tickets ready to paste into Jira
- Runs 5 quality gates before output
- Validates ticket sizing (Epic vs Story vs Task)

## Repo structure

```
pm-ticket-writer/
├── .claude/
│   ├── agents/
│   │   └── pm-ticket-writer.md   ← main agent (full rules + all templates)
│   └── commands/
│       ├── new-ticket.md          ← /new-ticket — auto-detect type
│       ├── new-story.md           ← /new-story
│       ├── new-epic.md            ← /new-epic
│       ├── new-bug.md             ← /new-bug
│       └── new-change-request.md  ← /new-change-request
├── templates/
│   ├── epic.md
│   ├── story.md
│   ├── task.md
│   ├── subtask.md
│   ├── change-request.md
│   ├── bug-report.md
│   └── e2e-test-case.md
└── examples/
    ├── example-story.md
    └── example-bug-report.md
```

## Ticket types

| Type | When to use |
|------|-------------|
| **Epic** | Multi-sprint initiative with 2-3+ Stories |
| **Story** | User-facing feature, completable in one sprint |
| **Task** | Standalone tech work (tech debt, maintenance only) |
| **Sub-task** | Breakdown of a complex Story by discipline or step |
| **Change Request** | AS-IS → TO-BE behavior change |
| **Bug Report** | Reproducible defect with steps to reproduce |
| **E2E Test Case** | Structured test case with pass/fail criteria |

## Install

Copy to your Claude Code agents directory:

```bash
# Global — works in all projects
cp .claude/agents/pm-ticket-writer.md ~/.claude/agents/

# Global commands (optional)
cp .claude/commands/*.md ~/.claude/commands/

# Project-only
cp -r .claude/ YOUR-PROJECT/.claude/
```

## Configure

Edit the agent file — replace these placeholders:

```
YOUR-ORG.atlassian.net  →  your Jira domain (e.g. mycompany.atlassian.net)
PROJECT                 →  your project key (e.g. SCRUM, DEV, PROD)
```

Add your team's modules and personas in the **Configuration** section at the top of the agent file.

## Usage

**Via slash commands** (fastest):
```
/new-story  users want to filter products by category
/new-bug    login button stops working after password reset
/new-epic   build a self-serve onboarding flow
/new-change current export only supports CSV, need to add Excel
/new-ticket (auto-detects type from your description)
```

**Via agent directly:**
```
/pm-ticket-writer
Create a story: user wants to see their order history
```

Or just describe the ticket — the agent asks clarifying questions for anything missing.

## PM Boundary

The agent enforces strict separation between PM and engineering work:

| PM writes (WHAT/WHY) ✅ | Engineer decides (HOW) ❌ |
|------------------------|--------------------------|
| "Button accessible to screen readers" | "Add aria-label to button" |
| "Filter selections persist across pages" | "Store in Redux state" |
| "Wait for user to finish typing before searching" | "Implement debounce 300ms" |
| "Show error when product not found" | "Return 404 status code" |
| "System gets product data from API" | "Call GET /api/products" |

Bug Reports and E2E Test Cases use a **relaxed** boundary — user-visible error messages, URLs, and UI element names are acceptable.

## 5 Quality Gates

Every ticket passes these gates before output:

| Gate | What it checks |
|------|----------------|
| **PM Boundary** | No code, HTML, CSS, framework names, or implementation details |
| **B1 English** | Sentences < 20 words, simple vocabulary, active voice, specific numbers |
| **Completeness** | All sections filled, AC present as last section, Out of Scope not empty |
| **Template Compliance** | Correct template used, AC extracted from requirements |
| **Sizing & Hierarchy** | Epic = multi-sprint, Story = 1 sprint, sub-tasks only for complex Stories |

## Examples

See [`examples/`](examples/) for fully filled tickets:
- [`example-story.md`](examples/example-story.md) — product filter feature
- [`example-bug-report.md`](examples/example-bug-report.md) — login bug after password reset

## Stack

Claude Code agent — works with Claude Sonnet or better.
No dependencies. No API calls. Runs locally in Claude Code CLI or IDE extension.

---

Built by [Kostiantyn Solovtsov](https://linkedin.com/in/kostiantyn-solovtsov-476155233)
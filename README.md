# PM Ticket Writer — Claude Code Agent

A Claude Code agent that writes PM-level Jira tickets. Handles 6 ticket types with structured templates, PM boundary enforcement, B1 English rules, and 5 quality gates.

## What it does

- Asks discovery questions — only what's missing
- Enforces PM boundary: WHAT and WHY, never HOW
- Generates structured tickets ready to paste into Jira
- Runs 5 quality gates before output
- Validates ticket sizing (Epic vs Story vs Task)

## Ticket types

| Type | When to use |
|------|-------------|
| **Epic** | Multi-sprint initiative with 2-3+ Stories |
| **Story** | User-facing feature, completable in one sprint |
| **Task** | Standalone tech work (tech debt, maintenance) |
| **Sub-task** | Breakdown of a complex Story |
| **Change Request** | AS-IS → TO-BE behavior change |
| **Bug Report** | Reproducible defect with steps |
| **E2E Test Case** | Structured test case with pass/fail criteria |

## Install

Copy the agent file to your Claude Code agents directory:

```bash
# Global (all projects)
cp .claude/agents/pm-ticket-writer.md ~/.claude/agents/

# Project-only
cp .claude/agents/pm-ticket-writer.md YOUR-PROJECT/.claude/agents/
```

## Configure

Edit the agent file — update these placeholders:

```
YOUR-ORG.atlassian.net   → your Jira instance
PROJECT                  → your Jira project key (e.g. SCRUM, DEV, PROD)
```

Add your modules and personas in the Configuration section.

## Usage

```
/pm-ticket-writer

Create a story: user wants to filter products by category
```

Or just describe the ticket — the agent asks clarifying questions for anything missing.

## PM Boundary Rules

The agent enforces strict separation between PM and engineering work:

| PM writes (WHAT/WHY) | Engineer decides (HOW) |
|---------------------|------------------------|
| "Button accessible to screen readers" | "Add aria-label to button" |
| "Filter selections persist across pages" | "Store in Redux state" |
| "Wait for user to finish typing before searching" | "Implement debounce 300ms" |
| "Show error when product not found" | "Return 404 status code" |

## Quality Gates

Every ticket passes 5 gates before output:

1. **PM Boundary** — no code, no implementation details
2. **B1 English** — sentences < 20 words, simple vocabulary, active voice
3. **Completeness** — all sections filled, AC present, Out of Scope not empty
4. **Template Compliance** — correct template, AC is last section
5. **Sizing & Hierarchy** — Epic spans multiple sprints, Stories fit one sprint

## B1 English Standard

All ticket content uses simple, clear language:

- Sentences under 20 words
- Active voice: "Users filter products" not "Products are filtered"
- Specific numbers: "Load in 2 seconds" not "Load quickly"
- Simple words: "use" not "utilize", "show" not "render"

## Stack

Claude Code agent — works with any Claude model (Sonnet recommended).
No dependencies. No API calls. Runs locally via Claude Code CLI.

---

Built by [Kostiantyn Solovtsov](https://linkedin.com/in/kostiantyn-solovtsov-476155233)
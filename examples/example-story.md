# Example: Filled Story Ticket

> This is a real-output example from the PM Ticket Writer agent.
> Input given: "Users need to filter their product list by status"

---

# User Story
As an **End User**, I want to filter my product list by status, so that I can quickly find products that need my attention.

# Problem / Context
- Users have large product catalogs with hundreds of items
- Currently users must scroll through all products to find ones with specific status
- This wastes 10–15 minutes per review session

# Solution Outline
Add a status filter to the product list page. Users select one or more status values from a dropdown. The product list updates to show only matching items. Selected filters stay active when user navigates to a product detail page and returns.

**UI requirements:**
- TBD — mockup required before dev starts
- Filter dropdown positioned above product list
- Active filter shows as a visible tag with an "X" to remove it
- Empty state shown when no products match the filter

**Data requirements:**
- Status values come from existing product data
- Available status values: Active, Paused, Archived, Draft
- Filter applies only to products the user owns

# Connected Work Items
**Blocks:** None
**Is Blocked By:** None
**Relates To:** [PROJECT-42](https://YOUR-ORG.atlassian.net/browse/PROJECT-42) — Product list pagination

✅ No blocking dependencies. Can start once mockup is ready.

# Implementation Notes
- Filter must work alongside existing search
- Pagination should reset to page 1 when filter changes
- Filter state should persist during the same session

# Out of Scope
- Saving filter preferences between sessions
- Bulk actions on filtered results
- Filtering by fields other than status

# Test Cases
| Scenario | Precondition | Expected Outcome |
|----------|-------------|------------------|
| Select one status filter | User has products with multiple statuses | List shows only products with selected status |
| Select multiple statuses | User has products with multiple statuses | List shows products matching any selected status |
| Clear filter | Active filter is applied | List returns to full unfiltered view |
| No matching products | Filter applied, no products match | Empty state message shown |
| Navigate away and return | Filter is active | Filter remains active on return |

# Acceptance Criteria
- [ ] Users can filter product list by one or more status values
- [ ] Product list updates immediately when filter changes
- [ ] Active filters are visible and can be removed individually
- [ ] Empty state is shown when no products match the filter
- [ ] Filter persists when user navigates to product detail and returns
- [ ] Filter works alongside existing search without conflict
- [ ] UI matches approved mockup
- [ ] Tests passed (unit + integration)
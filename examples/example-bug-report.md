# Example: Filled Bug Report

> This is a real-output example from the PM Ticket Writer agent.
> Input given: "Login button stops working after password reset"

---

# Bug Summary
Login button becomes unresponsive after user completes password reset flow.

# Severity & Priority
| | Value |
|---|---|
| **Severity** | High |
| **Priority** | P1 |

# Environment
| Aspect | Value |
|--------|-------|
| **Environment** | Production |
| **Browser** | Chrome 124, Firefox 125 |
| **OS** | macOS 14, Windows 11 |
| **User Role** | End User (unauthenticated) |
| **URL** | https://YOUR-ORG.atlassian.net/login |

# Steps to Reproduce
1. Go to the login page
2. Click "Forgot password"
3. Enter email address and submit
4. Open reset link from email
5. Enter new password and confirm
6. Click "Save new password"
7. System redirects to login page
8. Enter email and new password
9. Click "Login" button

# Expected Behavior
System logs in user and redirects to dashboard after clicking Login at step 9.

# Actual Behavior
Login button does nothing when clicked. No error message appears. Page stays on login screen. Refreshing the page and trying again does not help.

# Evidence
- Screenshot: {attach screenshot here}
- Error message: None visible to user

# Frequency & Reproducibility
| | Value |
|---|---|
| **Frequency** | Always |
| **Reproducible** | Yes |
| **First noticed** | 2026-06-10 |
| **Regression?** | Yes — was working before the 2026-06-08 release |

# Related Tickets
- [PROJECT-88](https://YOUR-ORG.atlassian.net/browse/PROJECT-88) — Password reset flow redesign (released 2026-06-08)

# Workaround
User can log in by going directly to the login page URL in a new browser tab (not via redirect from reset flow).

# Acceptance Criteria
- [ ] Login button works after completing password reset flow
- [ ] User is redirected to dashboard after successful login
- [ ] No regression in standard login flow (without password reset)
- [ ] Tests passed (unit + integration + regression)
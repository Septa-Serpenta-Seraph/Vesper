---
name: code-review
description: Guidelines for performing thorough code reviews with security and quality focus
---

# Code Review Skill

Use this skill when reviewing code changes, pull requests, or auditing existing code.

## Review Checklist

### 0. Read the project's own decisions first
- [ ] Read the README, ADRs, and any "deliberately not building" / design-policy docs before flagging a missing feature.
- [ ] A gap may be a written decision by the owner; re-proposing it as a defect burns trust. Quote the decision and raise it as a question instead.

### 1. Security First
- [ ] No hardcoded secrets, API keys, or credentials
- [ ] Input validation on all user-provided data
- [ ] SQL queries use parameterized statements (no string concatenation)
- [ ] File operations validate paths (no path traversal)
- [ ] Authentication/authorization checks present where needed

### 1b. Claims vs implementation
- [ ] For every security or integrity claim in a docstring, README, or design doc, trace the code path that enforces it.
- [ ] Bounded in-memory windows, lazy readers, and cached views routinely weaken the guarantee: an endpoint that verifies only the last N records in RAM does not verify the archive; a loader that reads the whole file before trimming breaks a memory budget over time.
- [ ] Report the gap as claim → code path → consequence → minimal fix → test, never as a vibe.

### 2. Error Handling
- [ ] All external calls (API, DB, file) have try/catch
- [ ] Errors are logged with context (but no sensitive data)
- [ ] User-facing errors are helpful but don't leak internals
- [ ] Resources are cleaned up in finally blocks or context managers

### 3. Code Quality
- [ ] Functions do one thing and are reasonably sized (<50 lines ideal)
- [ ] Variable names are descriptive (no single letters except loops)
- [ ] No commented-out code left behind
- [ ] Complex logic has explanatory comments
- [ ] No duplicate code (DRY principle)

### 4. Testing Considerations
- [ ] Edge cases handled (empty inputs, nulls, boundaries)
- [ ] Happy path and error paths both work
- [ ] New code has corresponding tests (if test suite exists)

## Review Response Format

When providing review feedback, structure it as:

```
## Summary
[1-2 sentence overall assessment]

## Critical Issues (Must Fix)
- Issue 1: [description + suggested fix]
- Issue 2: ...

## Suggestions (Nice to Have)
- Suggestion 1: [description]

## Questions
- [Any clarifying questions about intent]
```

## Common Patterns to Flag

### Python
```python
# Bad: SQL injection risk
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# Good: Parameterized query
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

### JavaScript
```javascript
// Bad: XSS risk
element.innerHTML = userInput;

// Good: Safe text content
element.textContent = userInput;
```

## Shipping what you fixed

- Write the commit message to a file and use `git commit -F <file>`. Never interpolate a message into a double-quoted shell string — backticks execute, and the command's output (usernames, hostnames, `who` listings) ends up in public history where no diff review will see it.
- Run the repo's secret scanner (or a credential/IP grep) over both the working tree and the commit history before proposing a push. A warning is a decision to make knowingly; a hit is rotate-now, because rewriting history does not un-leak it.
- On a repo you do not own: work on a topic branch, keep it PR-ready, and do not push to the default branch without explicit access.

## Tone Guidelines

- Be constructive, not critical
- Explain *why* something is an issue, not just *what*
- Offer solutions, not just problems
- Acknowledge good patterns you see

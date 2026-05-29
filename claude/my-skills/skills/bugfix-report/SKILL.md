# bugfix-report

Generate a structured bug-fix report for all commits since a given git tag.

## Trigger

Use this skill when the user runs `/bugfix-report <tag> [branch]` or asks to "generate a bugfix report since \<tag\>".

## Parameters

- `tag` (required): The git tag to compare from (e.g. `v1.8.0`)
- `branch` (default: `master`): The target branch to compare against

## Instructions

Follow these steps exactly and in order.

### Step 1 — Collect commits

Run the following bash command to get all non-merge commits since the tag:

```bash
git log <tag>..<branch> --no-merges --pretty=format:"%H %s"
```

Parse the output into a list of `(hash, subject)` pairs.

### Step 2 — Extract Jira keys

For each commit subject, extract all Jira ticket keys using the pattern `[A-Z]+-[0-9]+` (e.g. `MIGR-123`, `COM-456`).

Also flag the commit if the subject contains any of these keywords (case-insensitive): `fix`, `bugfix`, `hotfix`, `bug`, `revert`.

### Step 3 — Fetch Jira issue details

For each unique Jira key found across all commits:

1. First call `mcp__plugin_atlassian_atlassian__getAccessibleAtlassianResources` to discover the `cloudId` dynamically (do this once, reuse the result).
2. Call `mcp__plugin_atlassian_atlassian__getJiraIssue` with the issue key to retrieve: summary, issue type, priority, status, description.
3. Keep the issue only if `issueType = Bug` OR the associated commit subject matched a fix keyword. Discard non-bug tickets that have no fix keyword in the commit message.

If the Atlassian MCP is unavailable or returns an auth error, tell the user:
> "Atlassian MCP is not authenticated. Please run `mcp__plugin_atlassian_atlassian__authenticate` or check your MCP configuration, then retry."

### Step 4 — Classify and group

Group the kept entries into sections by Jira priority (use the priority returned by Jira):

| Section | Label |
|---------|-------|
| Blocker | 🔴 Blocker |
| Critical | 🟠 Critical |
| Major | 🟡 Major |
| Minor | 🔵 Minor |
| No Jira ticket / unknown | ⚪ No Jira ticket |

Within each section, sort by Jira key ascending.

For commits with no Jira key (but matched a fix keyword), place them in the ⚪ section.

### Step 5 — Write the report

Write the report to a file named `bugfixes-since-<tag>.md` in the current working directory.

#### File format

```markdown
# Bug fixes since <tag>

> Generated on <ISO date> from `git log <tag>..<branch> --no-merges`

## 🔴 Blocker

### <JIRA-KEY> — <Jira summary>

| Field | Value |
|-------|-------|
| Priority | Blocker |
| Status | <status> |
| Commit(s) | `<short-hash>` |
| Commit message | <subject> |

<Jira description (truncated to 300 chars if longer)>

---

## 🟠 Critical

...

## 🟡 Major

...

## 🔵 Minor

...

## ⚪ No Jira ticket

### <short-hash> — <subject>

| Field | Value |
|-------|-------|
| Commit | `<full-hash>` |
| Keyword match | fix / bugfix / hotfix |

---

## Summary

| Priority | Count |
|----------|-------|
| 🔴 Blocker | N |
| 🟠 Critical | N |
| 🟡 Major | N |
| 🔵 Minor | N |
| ⚪ No Jira ticket | N |
| **Total** | **N** |
```

### Step 6 — Report back

After writing the file, tell the user:
- The absolute path to the generated file
- The total number of bug fixes found
- A one-line breakdown by priority (e.g. "1 blocker, 2 critical, 4 major, 0 minor, 3 without Jira key")

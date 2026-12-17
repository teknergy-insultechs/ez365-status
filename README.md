# EZ365 status

Live status page for Jira IIL-687 subtasks plus the Hypercare deck.
A scheduled GitHub Action reads Jira (key, title, status, priority only) and deploys `site/` to GitHub Pages.
Secrets required: `JIRA_EMAIL`, `JIRA_TOKEN` (Atlassian API token).

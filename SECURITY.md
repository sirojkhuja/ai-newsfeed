# Security

This repository is public. What keeps it safe:

| Risk | What stops it |
|---|---|
| The Claude subscription token leaks | It is an Actions secret, given to the one `Run` step only. No workflow runs on pull requests with secrets (`ci.yml` has a read-only token and no secrets), and pull requests from outside contributors need approval before any workflow runs. |
| A web page tells Claude to do something (prompt injection) | Claude runs with no tools, no MCP servers and no hooks (`--tools ""`, `--strict-mcp-config`, hooks disabled), so text can change only the wording of a summary. Answers are checked against what was sent (`schema.py`): unknown item indexes and ids are dropped, values are clamped. |
| A summary carries a harmful link | Every URL on a card comes from the fetched feed, never from Claude's answer, and only plain `http(s)` URLs are stored (`clean.safe_url`). |
| A summary carries a script into the web page | `docs/index.html` writes every value as text (`textContent`), never as HTML, and makes only `http(s)` links clickable. |
| A third-party action is changed under us | Only `actions/checkout`, pinned to a commit hash; Dependabot proposes updates. Claude Code is pinned to an exact version. |
| Someone pushes to `main` | Branch rules: no force pushes or deletion on `main`; only the owner can push. The `data` branch is rewritten by the hourly job only. |
| Secrets committed by mistake | GitHub secret scanning with push protection is on. |

Nothing personal is stored: the digests hold public article titles, links and summaries only.

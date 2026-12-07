# Contributing public context

1. Read [AGENTS.md](AGENTS.md), [governance](governance/README.md) and the existing domain content. Work on a branch and inspect issues and recent commits for related changes.
2. Open and read public solvatten.org evidence. Use the final URL and a specific section locator. Record source limitations; do not represent search snippets, unavailable pages or unreviewed reports as verified evidence.
3. Add or update the canonical claim and source records. Preserve stable IDs. Include conditions, status, dates and a resolution for gaps. Keep unresolved structured values null.
4. Link domain, terminology and project records to the canonical claim IDs. Update `context.json` open items, version and date, plus [CHANGELOG.md](CHANGELOG.md).
5. Run `python3 scripts/validate_context.py`. Read the full diff for unsupported facts, confidential data, personal information and unlicensed assets. The validator cannot replace this review.
6. Create a pull request with the problem, resulting behaviour, sources read, unresolved items and validation result. Request owner review; merging makes the change canonical.

All JSON uses UTF-8, two-space indentation and ISO `YYYY-MM-DD` dates. Paths in `context.json` and project index records are relative to the repository root. Markdown links are relative to their containing file. Do not add automatic publishing, messaging or private-system ingestion as part of a knowledge edit.

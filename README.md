# Solvatten-context

Solvatten’s canonical context repository for AI, humans and automation — brand, technology, evidence, impact, terminology and communication guidelines.

This repository is the intended official, version-controlled source for **reviewed public context**. Changes become canonical through maintainer review and merge to `main`. A branch or open pull request is a proposal. This project is separate from signal-engine.

## Start here

| Need | Entry point |
| --- | --- |
| Machine-readable index and consumption contract | [context.json](context.json) |
| Agent instructions | [AGENTS.md](AGENTS.md) |
| Compact navigation for language models | [llms.txt](llms.txt) |
| Claims, sources and unresolved questions | [Evidence](evidence/README.md) |
| Identity and visual asset gaps | [Brand](brand/README.md) |
| Product scope and limitations | [Technology](technology/README.md) |
| Outcomes and measurement rules | [Impact](impact/README.md) |
| Swedish and English language guidance | [Terminology](terminology/README.md) |
| Writing and attribution rules | [Communication](communication/README.md) |
| Selected public cases and record template | [Projects](projects/README.md) |
| Ownership, reviews and privacy | [Governance](governance/README.md) |

## Use the evidence correctly

The authoritative claim records are in [evidence/claims.json](evidence/claims.json); source records are in [evidence/sources.json](evidence/sources.json). Topic pages guide interpretation without creating separate numerical fact lists.

`verified_public_source` means a statement was checked against a public source. It does **not** mean an independent evaluation was performed. Keep each claim’s conditions, source attribution and review date. Exclude `needs_verification`, `needs_completion` and `deprecated` records from factual output.

Consumers should pin a commit SHA, record `context_version`, resolve claim/source IDs and check `review_due`. A newer website page does not silently override this repository: reconcile it through a pull request. Read [the open items](evidence/backlog.md) before publishing quantitative or safety-related claims.

## Contribute and validate

Follow [CONTRIBUTING.md](CONTRIBUTING.md). Run from the repository root with Python 3.9 or later; no packages or network access are required:

```sh
python3 scripts/validate_context.py
```

Validation checks structure, dates, source domains, references and local links. It does not establish scientific accuracy, detect all confidential information or check live external URLs. Human source and privacy review remain necessary. No GitHub Actions workflow is configured in this initial foundation.

The initial source review was on 2026-12-07. Named domain owners, asset permissions and a reuse licence remain to be confirmed in [COMPLETE-001 and COMPLETE-002](evidence/backlog.md). Public availability does not grant an open licence to website text, images or trademarks.

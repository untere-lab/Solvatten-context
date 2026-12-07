# Evidence

Use [claims.json](claims.json) for canonical statements and [sources.json](sources.json) for public source metadata. [backlog.md](backlog.md) explains the unresolved records. All factual source records in this foundation are public solvatten.org pages read on 2026-12-07. Summaries are paraphrased; complete website pages and media are not reproduced.

## Status contract

| Status | Meaning | Use in factual output |
| --- | --- | --- |
| `verified_public_source` | Checked against the identified public source and locator | With attribution, conditions and unexpired review date |
| `needs_verification` | Evidence is conflicting or insufficient | Exclude; it may be discussed explicitly as an unresolved question |
| `needs_completion` | Required information is missing | Exclude; request the missing evidence |
| `deprecated` | Retained for history and traceability | Exclude from current output |

The status checks source agreement, not independent scientific validation. First-party website copy is evidence of what Solvatten publishes. It does not establish causality, regulatory approval, independent certification or an audited result. Prefer the actual public report for such claims; its authorship, method, date and limitations must be recorded.

## Record contract

Each claim has a stable ID, domain, status, statement, optional structured `value`, source IDs, source locator, conditions, check date, next review date and resolution field. Unresolved claims keep `value: null` and state what would resolve them. Source-free records are allowed only for missing repository governance information, never verified factual claims.

Each source records a canonical public URL, publisher, type, language, access method, access/review dates, section locators and access or evidence limitations. Access dates indicate when content was read, not when it was published or the end of a reporting period. A readable page does not mean linked PDFs, dynamic data or original reports were checked.

Conflicts remain visible until a reviewed change reconciles them. Do not take a newer crawl date as proof that a number is correct. If a link redirects, record the final URL and reevaluate the claim. An unavailable source must not receive a new verification date.

## Automated use

Resolve the paths in `context.json` from the repository root. Read each claim with all its fields and referenced sources. Exclude unresolved and deprecated records, reject expired reviews, and retain claim IDs and the repository commit in generated output or its provenance log. Follow [governance](../governance/README.md) for change control.

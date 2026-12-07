# Governance

## Authority and ownership

The repository owner approves the official knowledge baseline by reviewing and merging the foundation pull request. Subsequent changes use the same review process. Only the canonical `main` branch represents reviewed repository content; consumers should pin a commit SHA. Repository instructions do not imply that GitHub branch protection is configured.

Named editorial owners and domain reviewers remain to be confirmed in COMPLETE-002. Do not infer assignments from website staff listings. The repository owner is the review contact until public maintainer handles are designated. No CODEOWNERS file or invented approval assignment is added.

## Review cycle

Review sources and claims within 90 days, earlier for changing figures or known discrepancies. `review_due` is a deadline to recheck evidence, not an automatic extension of validity. After it expires, consumers should exclude the claim pending review. Do not change check dates without reading the source again.

Reconcile conflicts explicitly. Promote unresolved claims only after the recorded resolution is satisfied; preserve the explanation in the pull request and changelog. Deprecate materially replaced claims rather than recycling IDs for a different meaning. When removing a source or claim, update all references and explain the migration.

`context_version` is the content release version; `schema_version` is the data contract version. Use patch changes for corrections, minor changes for additive compatible content, and major changes for incompatible contracts. The Git commit remains the exact revision identifier.

## Public information boundary

Include only approved public context and editorial policy. Never publish CRM exports, personal donor or beneficiary records, private correspondence, non-public financial or commercial plans, contracts or credentials. Public access to a source does not establish permission to copy its text or media. COMPLETE-001 and COMPLETE-002 track asset permissions and licensing.

If sensitive material is discovered, stop its publication and notify the owner without repeating the content. If already committed, editing the latest file alone does not remove it from history: the owner must coordinate removal and credential rotation where applicable. Do not rewrite shared history on your own.

## Project boundary

Signal-engine is a separate project. Its implementation, operational signals, CRM integrations and pipeline data do not belong in this public context repository. The pre-existing issue titled Signal-engine is not an instruction to import that project here.

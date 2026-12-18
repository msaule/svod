# 002 Local research review and evidence

The executable release check is intentionally read-only. It inspects the two private candidates and their exact SHA-256 pins, the source capture and receipt, asset decisions and any owner-provided evidence. A missing field or signature leaves a hold. Exit code 2 is a hold, 0 means the listed records were present and 1 is a technical failure. No status automatically permits publication. Replacing a file changes the pin and requires a new review. Changes after preflight require a new signed file list before deposit.

## Source status on 13 December 2026

S01 still needs a second person to read the publication independently. The yearbook page displays a default [CC BY-SA notice](https://istmat.org/node/19967). The specific rights holder, exceptions, licensing of translations and permission for each channel need evidence. The earlier shared transcription, sighted review and programmatic comparisons cannot replace that second reader.

For S24 the [Russian HMD series](https://www.mortality.org/Country/Country?cntr=RUS) lists a 1959–2014 annual period life expectancy file with quality caveats. The [file link](https://www.mortality.org/File/GetDocument/hmd.v6/RUS/STATS/E0per.txt) led to sign-in. No account created, agreement accepted or extract retrieved. Do not reuse provider inputs as HMD estimates. Recheck the [product terms](https://www.mortality.org/Data/UserAgreement) for a future authorized file.

S29 is the guide's alternative. The [indicator](https://data.worldbank.org/indicator/SP.DYN.LE00.IN) identifies CC BY 4.0. Verify provider exceptions and the [additional acknowledgment requirements](https://data.worldbank.org/summary-terms-of-use) before a release. No independent rights decision has been recorded.

## Evidence protocol

Keep review files outside Git under the sibling svod-private directory. A reviewer who has never seen the first entry needs only the approved source and blank materials in blind-review. Record the return privately. Run python curation/blind_review.py compare once on the completed independent entry. Review each discrepancy with the source, review definitions even on exact numeric matches and document adjudication. Never fill a missing form from an earlier reading.

The private decisions.json file, when supplied, maps the actual checksum pin to an object keyed by role names from qa/release_audit.py. Each entry includes reviewer, decision, decision_date (ISO date), reason, evidence (relative private file path), evidence_sha256 and release_pin. Only named people can supply approvals. Retain reviewer independence, provenance and signature verification as human tasks. Do not store private evidence in this repo. File detection alone cannot establish identity or permission.

The ledger distinguishes a candidate that works locally from one cleared for publication. No archive, package or catalog has a public approval. The workflow is manual, and no workflow run, deposit, URL reservation, third-party message or submission is authorized.

## 15 December 2026 evidence update

The earlier instruction to obtain an independent entry predates receipt of the owner's submission. Preserve that submission. Run python -X utf8 qa/pilot_chain.py to regenerate the private trace and python -X utf8 qa/pilot_chain_test.py for negative controls. The release audit now verifies all seven evidence digests in the existing confirmation and checks the expected identities of all five S01 and three S29 assets. This is specific to these frozen submissions. A replacement submission requires a separately reviewed evidence contract. No comparison recovers undocumented facts about the earlier machine extraction.

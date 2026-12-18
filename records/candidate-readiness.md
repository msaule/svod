# Svod per-candidate release readiness report (read-only)

NOTICE: Rehearsal/audit only. This report never issues approvals or stages/publishes files.

## Candidate: ussr_population 0.1.1 [HOLD]
- release_pin: `339a607b442e3324e83f1955bdfb243cca0046bdc19a203ac44157b0c8680772`
- approval_issued: `False`
- dimensions:
  - technical_validity: hold
  - source_review: hold
  - rights_public_archive: hold
  - rights_cran: hold
  - identifiers: hold
  - accessibility: hold
  - external_authorization: hold
- assets_by_channel:
  - S01-1 (chapter PDF / S01-1990): public_archive=hold, cran=hold
  - S01-2 (rendered page images / S01-1990): public_archive=hold, cran=hold
  - S01-3 (transcribed counts / S01-1990): public_archive=hold, cran=hold
  - S01-4 (translated English labels / S01-1990): public_archive=hold, cran=hold
  - S01-5 (derived changes / S01-1990): public_archive=hold, cran=hold
- missing_items (28):
  - [technical_validity] validation_check:independent_review (hold) -> next_role=domain_reviewer | check outcome is 'review' (expected 'pass') | evidence: ussr_population/validation.json, ussr_population/LICENSE.txt
  - [source_review] validation_review_state (hold) -> next_role=domain_reviewer | validation.json review_state is 'local_only', expected 'approved' | evidence: ussr_population/validation.json
  - [source_review] role:scope_and_credits (hold) -> next_role=collection_editor | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:domain (hold) -> next_role=domain_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:privacy (hold) -> next_role=privacy_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [rights_by_asset_and_channel] role:rights (hold) -> next_role=rights_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:reproduction (hold) -> next_role=independent_reproducer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:original_entry (hold) -> next_role=collection_editor | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:reconciliation (hold) -> next_role=domain_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:translation (hold) -> next_role=bilingual_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] transcription_independence (hold) -> next_role=independent_transcriber | both blind_transcription and original_entry must be verified with distinct reviewers | evidence: svod-private/decisions.json, svod-private/REVIEW.md
  - [rights_by_asset_and_channel] manifest_license_id (hold) -> next_role=rights_reviewer | manifest license_id is 'local-only' | evidence: ussr_population/manifest.json, ussr_population/LICENSE.txt
  - [rights_by_asset_and_channel] asset:S01-1:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-1:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-2:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-2:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-3:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-3:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-4:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-4:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-5:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [rights_by_asset_and_channel] asset:S01-5:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S01-6aa36a2a7f7d550596fdf463773b8132131176814fc6479ad2615593eb28952e/record.json
  - [identifiers] role:identifier_reservation (hold) -> next_role=owner | missing decision record | evidence: svod-private/decisions.json
  - [identifiers] persistent_id (hold) -> next_role=owner | manifest persistent_id is null (unassigned) | evidence: ussr_population/manifest.json
  - [identifiers] landing_url (hold) -> next_role=owner | manifest landing_url is null | evidence: ussr_population/manifest.json
  - [identifiers] publication_utc (hold) -> next_role=owner | manifest publication_utc is null | evidence: ussr_population/manifest.json
  - [accessibility] human_accessibility_review (hold) -> next_role=accessibility_reviewer | automated checks recorded (5 logs), but human screen-reader/WCAG review not recorded (missing decision record) | evidence: records/axe.txt, records/reading.txt, records/site-check.txt, records/workspace-access.txt, records/workspace-contrast.txt, svod-private/decisions.json
  - [external_authorization] role:owner (hold) -> next_role=owner | missing decision record | evidence: svod-private/decisions.json

## Candidate: wdi_life_expectancy 0.1.1 [HOLD]
- release_pin: `e19e1f11b5e2c9a1fa5e6c255a0bee7df19abfdc382308dddb1b6c397e44340e`
- approval_issued: `False`
- dimensions:
  - technical_validity: hold
  - source_review: hold
  - rights_public_archive: hold
  - rights_cran: hold
  - identifiers: hold
  - accessibility: hold
  - external_authorization: hold
- assets_by_channel:
  - S29-1 (API response / WDI-2026-11-11): public_archive=hold, cran=hold
  - S29-2 (country-year subset / WDI-2026-11-11): public_archive=hold, cran=hold
  - S29-3 (recovery results / WDI-2026-11-11): public_archive=hold, cran=hold
- missing_items (20):
  - [technical_validity] validation_check:independent_review (hold) -> next_role=domain_reviewer | check outcome is 'review' (expected 'pass') | evidence: wdi_life_expectancy/validation.json, wdi_life_expectancy/LICENSE.txt
  - [source_review] validation_review_state (hold) -> next_role=domain_reviewer | validation.json review_state is 'local_only', expected 'approved' | evidence: wdi_life_expectancy/validation.json
  - [source_review] role:scope_and_credits (hold) -> next_role=collection_editor | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:domain (hold) -> next_role=domain_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:privacy (hold) -> next_role=privacy_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [rights_by_asset_and_channel] role:rights (hold) -> next_role=rights_reviewer | missing decision record | evidence: svod-private/decisions.json
  - [source_review] role:reproduction (hold) -> next_role=independent_reproducer | missing decision record | evidence: svod-private/decisions.json
  - [rights_by_asset_and_channel] manifest_license_id (hold) -> next_role=rights_reviewer | manifest license_id is 'local-only' | evidence: wdi_life_expectancy/manifest.json, wdi_life_expectancy/LICENSE.txt
  - [rights_by_asset_and_channel] asset:S29-1:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S29-cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791/record.json
  - [rights_by_asset_and_channel] asset:S29-1:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S29-cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791/record.json
  - [rights_by_asset_and_channel] asset:S29-2:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S29-cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791/record.json
  - [rights_by_asset_and_channel] asset:S29-2:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S29-cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791/record.json
  - [rights_by_asset_and_channel] asset:S29-3:public_archive (hold) -> next_role=rights_reviewer | public_archive='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S29-cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791/record.json
  - [rights_by_asset_and_channel] asset:S29-3:cran (cran_hold) -> next_role=rights_reviewer | cran='hold'; missing reviewer; missing/invalid decision_date (None); redistribution='unresolved'; modification='unresolved'; commercial='unresolved'; database_rights='unresolved'; rights_holder='unconfirmed'; unconfirmed or invalid expiry ('unknown') | evidence: svod-private/rights.json, svod-private/captures/S29-cc1825f5b4727831dd56836a94f0f921bb4358f408622b165310e034a7d6b791/record.json
  - [identifiers] role:identifier_reservation (hold) -> next_role=owner | missing decision record | evidence: svod-private/decisions.json
  - [identifiers] persistent_id (hold) -> next_role=owner | manifest persistent_id is null (unassigned) | evidence: wdi_life_expectancy/manifest.json
  - [identifiers] landing_url (hold) -> next_role=owner | manifest landing_url is null | evidence: wdi_life_expectancy/manifest.json
  - [identifiers] publication_utc (hold) -> next_role=owner | manifest publication_utc is null | evidence: wdi_life_expectancy/manifest.json
  - [accessibility] human_accessibility_review (hold) -> next_role=accessibility_reviewer | automated checks recorded (5 logs), but human screen-reader/WCAG review not recorded (missing decision record) | evidence: records/axe.txt, records/reading.txt, records/site-check.txt, records/workspace-access.txt, records/workspace-contrast.txt, svod-private/decisions.json
  - [external_authorization] role:owner (hold) -> next_role=owner | missing decision record | evidence: svod-private/decisions.json

## Package readiness: pkg/svod [HOLD]
- approval_issued: `False`
- [package_readiness] bundled_example_license (hold) -> next_role=owner | bundled example license_id is 'local-only'; MIT applies to software only | evidence: pkg/svod/inst/extdata/example/manifest.json, pkg/svod/inst/extdata/example/LICENSE.txt
- [package_readiness] cross_platform_checks (hold) -> next_role=maintainer | Windows R 4.6.1 and R 4.2.0 passed locally (1 NOTE for CITATION.bib); Linux, macOS and R-devel unexecuted | evidence: records/check012.txt, records/minimum012.txt, records/matrix.txt, .github/workflows/client.yml


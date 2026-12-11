# Changelog

## 0.2.0 — 2026-12-11

- Route prune (breaking): StallRow goes from 57 to 31 priced routes;
  this wrapper now sells 30 priced tools (the $5 Fleet Pass purchase
  remains deliberately unwrapped) plus 2 free reads. Removed tools:
  `stall_pre_trade_guard`, `stall_job_scout`, `stall_index_changes`, `stall_sign_read`, `stall_score_book`, `stall_counterparty_report_deep`, `stall_counterparty_report_refresh`, `stall_counterparty_report_batch`, `stall_grade_my_stall`, `stall_flagged_paytos`, `stall_agent_card_verify`, `stall_page_metadata`, `stall_feed_digest`, `stall_url_unshorten`, `stall_tube_search_batch`, `stall_page_to_markdown_batch`, `stall_repo_readme`, `stall_recheck_plus`, `stall_alert_pack`, `stall_watch_subscription`, `stall_orchestrate_deep`, `stall_physical`, `stall_toolkit_pack`, `stall_ledger_dataset`.
- New tool: `stall_company_lookup` for POST /v1/company-lookup ($0.03);
  `query` required (company name, ticker, SEC CIK, or LEI), optional
  2-letter `country`. Spend guard defaults to 30000 units.
- Schemas regenerated verbatim from the service discovery table.

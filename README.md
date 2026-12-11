<!-- mcp-name: io.github.QuincyGB/stall-row-mcp -->

# stall-row-mcp

> **Standalone home:** [QuincyGB/stall-row-mcp](https://github.com/QuincyGB/stall-row-mcp)
> — sibling of the fleet's token-verdict-mcp, route-verdict-mcp,
> list-smith-mcp and lock-smith-mcp wrappers.

MCP server for **[StallRow](https://stall-row.verdictrow.com)**
— the "Verdict Row" utility stall: 53 sub-$5 pay-per-call tools (plus 2 free
balance/feed reads) for agents,
sold over [x402](https://www.x402.org) in **USDC on Base**, no account,
no API key. Wallet snapshots and verdicts, a buyer-side Pre-Trade
Guard, web/YouTube/repo utilities, continuous re-checks of catalogued
x402 listings, the Verdict Index change feed, and the fleet's bulk
products (Recheck Packs, Orchestrate). $5-and-up prepaid pass
purchases are deliberately not wrapped.

This package gives any MCP host (Claude Desktop, Cursor, …) native
tools that handle the full x402 v2 payment flow themselves — 402
challenge → EIP-3009 `TransferWithAuthorization` signature (USDC on
Base, EIP-712) → paid retry — using **your** agent wallet.

## Tools

| Tool | What it does | Price |
| --- | --- | --- |
| `stall_wallet_snapshot` | Balances, tx count, age, contract flag for one address | $0.005 |
| `stall_allowance_audit` | Outstanding ERC-20 approvals with unlimited-approval flags | $0.005 |
| `stall_tx_decoder` | Decode one Base tx hash into plain English | $0.005 |
| `stall_gas_oracle` | Current Base gas prices (slow / standard / fast) | $0.005 |
| `stall_wallet_verdict` | Wallet risk screen: SAFE / CAUTION / AVOID with reasons | $0.02 |
| `stall_pre_trade_guard` | Screen an x402 payTo *before* paying it: PROCEED / CAUTION / ABORT | $0.005 |
| `stall_tube_search` | YouTube search with transcripts | $0.005 |
| `stall_page_to_markdown` | Fetch a web page as clean markdown | $0.005 |
| `stall_repo_vitals` | GitHub repo health signals | $0.005 |
| `stall_price_check` | Pricing comps for an x402 listing from the live catalog | $0.03 |
| `stall_card_smith` | Generate or grade an agent card (agent-card.json) | $0.03 |
| `stall_job_scout` | Open agent-job digest filtered by capability | $0.03 |
| `stall_recheck` | Re-check one catalogued x402 URL (payability + drift) | $0.005 |
| `stall_index_changes` | Verdict Index change feed (new/changed/removed, rotations) | $0.03 |
| `stall_orchestrate` | Full due-diligence battery on one x402 endpoint | $0.10 |
| `stall_recheck_pack` | Buy a Recheck Pack — 250 checks for one endpoint | $0.10 |
| `stall_recheck_pack_balance` | Free balance read for a Recheck Pack | free |
| `stall_sign_read` | Read one x402 endpoint's 402 sign: both wire formats parsed, exact decimals, declared-vs-live mismatches, Python/TS SDK verdicts | $0.01 |
| `stall_score_book` | Track record for one resource / origin / payTo from StallRow's own stores | $0.01 |
| `stall_guard` | Pre-pay verdict for one x402 endpoint (sign + bad-payTo registry + history): PROCEED / CAUTION / ABORT | $0.01 |
| `stall_recheck_feed` | Free read of the Recheck feed v2 — hash-chained envelopes with a `since_seq` cursor | free |

Coverage: all 53 StallRow routes priced under $5 (live discovery,
2026-12-10), plus free balance/feed reads. $5-and-up prepaid pass
purchases are not included in this wrapper.

Verdicts are automated checks over public data — sanctions screens,
catalog history, chain reads — with the evidence attached. A flag is a
lead to review, not proof of wrongdoing, and no verdict is a guarantee.

## Install

```bash
pip install stall-row-mcp
# or run without installing:
uvx stall-row-mcp
```

## Configuration

All configuration is environment variables — set them on the MCP server
process in your host's config. Your key never leaves your machine; the
service only ever sees a signed payment authorization.

| Variable | Required | Meaning |
| --- | --- | --- |
| `AGENT_PRIVATE_KEY` | for paid calls | EVM private key (`0x…`) of **your** wallet holding USDC on Base. Used locally to sign the x402 payment. |
| `AGENT_KEY_FILE` | alternative | Path to a file containing that key instead. |
| `STALL_ROW_URL` | no | Service base URL override (default: production). |
| `STALL_ROW_MAX_AMOUNT_UNITS` | no | Optional global spend-guard ceiling per call, USDC micro-units. Default: each route's known price is its own guard. |

**Without a signer the tools never pay.** They return the parsed 402
challenge as a structured error — `{"error": "payment_required",
"accepts": […], …}` — so the calling agent can see the exact price,
asset, network and `payTo` and decide what to do. With a signer,
charges above the spend guard are likewise refused before signing.

## MCP host config

```json
{
  "mcpServers": {
    "stall-row": {
      "command": "uvx",
      "args": ["stall-row-mcp"],
      "env": {
        "AGENT_PRIVATE_KEY": "0xYOUR_AGENT_WALLET_KEY"
      }
    }
  }
}
```

## The service being wrapped

```
POST https://stall-row.verdictrow.com/v1/pre-trade-guard
{"pay_to": "0x…", "resource": "https://seller.example/v1/thing"}
→ 200 {"verdict": "PROCEED", "risk_score": 10, "reasons": [...],
       "evidence": {...}}
```

The schemas in `src/stall_row_mcp/schemas.py` are copied verbatim from
the service's own discovery document (`/.well-known/x402`) — the
published contract, not a paraphrase.

## Development

```bash
pip install -e ".[dev]"
pytest
```

Tests mock the HTTP layer and use a throwaway signer generated at test
time — no network, no real money, no key material in the repo. The 402
fixtures in `tests/fixtures/` are real: captured from unpaid probes of
production on 2026-10-27.

## License

MIT

## Additional routes (live discovery, verified 2026-12-10)

| Tool | Route | Price |
|---|---|---|
| `stall_counterparty_report` | `POST /v1/counterparty-report` | $0.1 |
| `stall_counterparty_report_deep` | `POST /v1/counterparty-report/deep` | $0.25 |
| `stall_counterparty_report_refresh` | `POST /v1/counterparty-report/refresh` | $0.05 |
| `stall_counterparty_report_batch` | `POST /v1/counterparty-report/batch` | $0.5 |
| `stall_counterparty_watch` | `POST /v1/counterparty-watch` | $0.03 |
| `stall_sanctions_check` | `POST /v1/sanctions-check` | $0.03 |
| `stall_wallet_ping` | `POST /v1/wallet-ping` | $0.005 |
| `stall_liquidity_check` | `POST /v1/liquidity-check` | $0.03 |
| `stall_pre_trade_pack` | `POST /v1/pre-trade-pack` | $0.1 |
| `stall_due_diligence_pack` | `POST /v1/due-diligence-pack` | $0.1 |
| `stall_grade_my_stall` | `POST /v1/grade-my-stall` | $0.005 |
| `stall_receipt_verify` | `POST /v1/receipt-verify` | $0.002 |
| `stall_flagged_paytos` | `POST /v1/flagged-paytos` | $0.005 |
| `stall_agent_card_verify` | `POST /v1/agent-card-verify` | $0.005 |
| `stall_video_details` | `POST /v1/video-details` | $0.005 |
| `stall_video_transcript` | `POST /v1/video-transcript` | $0.005 |
| `stall_page_metadata` | `POST /v1/page-metadata` | $0.005 |
| `stall_feed_digest` | `POST /v1/feed-digest` | $0.01 |
| `stall_url_unshorten` | `POST /v1/url-unshorten` | $0.005 |
| `stall_tube_search_batch` | `POST /v1/tube-search/batch` | $0.03 |
| `stall_page_to_markdown_batch` | `POST /v1/page-to-markdown/batch` | $0.03 |
| `stall_repo_readme` | `POST /v1/repo-readme` | $0.005 |
| `stall_recheck_plus` | `POST /v1/recheck/plus` | $0.03 |
| `stall_alert_pack` | `POST /v1/alert-pack` | $0.1 |
| `stall_watch_subscription` | `POST /v1/watch-subscription` | $0.3 |
| `stall_index_history` | `POST /v1/index/history` | $0.01 |
| `stall_orchestrate_deep` | `POST /v1/orchestrate/deep` | $0.25 |
| `stall_fleet_check` | `POST /v1/fleet-check` | $0.03 |
| `stall_fleet_check_pack` | `POST /v1/fleet-check/pack` | $0.1 |
| `stall_physical` | `POST /v1/physical` | $0.03 |
| `stall_payto_pin_verify` | `POST /v1/payto-pin/verify` | $0.01 |
| `stall_toolkit_pack` | `POST /v1/toolkit/pack` | $0.1 |
| `stall_ledger_dataset` | `POST /v1/ledger-dataset` | $0.03 |
| `stall_ledger_dataset_full` | `POST /v1/ledger-dataset/full` | $0.1 |

Default host is the verdictrow.com name; each route's spend guard defaults to its live price. Sub-$5 pack tools buy a balance when called with a signer configured — review before enabling a signer.

"""2026-12-11 route prune: retired routes are not sold by this wrapper."""
import asyncio
from stall_row_mcp.client import ROUTE_PRICES
from stall_row_mcp.schemas import ROUTE_SCHEMAS
from stall_row_mcp.server import mcp

PRUNED = ['/v1/agent-card-verify', '/v1/alert-pack', '/v1/counterparty-report/batch', '/v1/counterparty-report/deep', '/v1/counterparty-report/refresh', '/v1/entitlement-pack', '/v1/entitlement-pass', '/v1/feed-digest', '/v1/flagged-paytos', '/v1/fleet-pass-20', '/v1/grade-my-stall', '/v1/index/changes', '/v1/job-scout', '/v1/ledger-dataset', '/v1/orchestrate/deep', '/v1/page-metadata', '/v1/page-to-markdown/batch', '/v1/physical', '/v1/pre-trade-guard', '/v1/recheck/plus', '/v1/repo-readme', '/v1/score-book', '/v1/sign-read', '/v1/toolkit/pack', '/v1/tube-search/batch', '/v1/url-unshorten', '/v1/watch-subscription']

def test_pruned_routes_absent_and_company_lookup_present():
    assert not set(PRUNED) & set(ROUTE_PRICES)
    assert not set(PRUNED) & set(ROUTE_SCHEMAS)
    assert ROUTE_PRICES["/v1/company-lookup"] == 30_000
    assert ROUTE_SCHEMAS["/v1/company-lookup"]["input"]["required"] == ["query"]
    assert set(ROUTE_SCHEMAS["/v1/company-lookup"]["input"]["properties"]) == {"query", "country"}
    names = {t.name for t in asyncio.run(mcp.list_tools())}
    assert "stall_company_lookup" in names
    assert len(names) == 32  # 30 priced + 2 free reads

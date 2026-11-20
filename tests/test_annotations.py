"""Annotation tests: every tool declares all four MCP behaviour hints
 as explicit booleans (mirrors the published sibling wrappers).
 Purchase tools (recheck pack, fleet pass) create a prepaid balance,
 so readOnly/idempotent are False for those two only."""

from __future__ import annotations

import asyncio

from stall_row_mcp.server import mcp

EXPECTED = {
    "stall_wallet_snapshot": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_allowance_audit": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_tx_decoder": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_gas_oracle": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_wallet_verdict": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_pre_trade_guard": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_tube_search": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_page_to_markdown": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_repo_vitals": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_price_check": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_card_smith": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_job_scout": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_recheck": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_index_changes": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_orchestrate": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_sign_read": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_score_book": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_guard": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_recheck_feed": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_recheck_pack": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": True},
    "stall_fleet_pass": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": True},
    "stall_recheck_pack_balance": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
    "stall_fleet_pass_balance": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True},
}


def test_all_tools_declare_all_four_hints():
    tools = asyncio.run(mcp.list_tools())
    assert {t.name for t in tools} == set(EXPECTED)
    for tool in tools:
        ann = tool.annotations
        assert ann is not None, tool.name
        got = {"readOnlyHint": ann.readOnlyHint, "destructiveHint": ann.destructiveHint, "idempotentHint": ann.idempotentHint, "openWorldHint": ann.openWorldHint}
        assert all(isinstance(v, bool) for v in got.values()), (tool.name, got)
        assert got == EXPECTED[tool.name]

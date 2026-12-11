"""MCP server (stdio) exposing StallRow's routes as tools.

Run it with an MCP host (Claude Desktop, Cursor, any MCP client):

    stall-row-mcp            # after pip install
    python -m stall_row_mcp  # from a checkout

Configuration is entirely from the environment of whoever runs it:

    AGENT_PRIVATE_KEY   EVM private key (0x...) of YOUR wallet holding
                        USDC on Base — used to pay the per-call x402
                        charges automatically. Never shared with the
                        tool author; the key stays on your machine.
    AGENT_KEY_FILE      Alternative: path to a file containing the key.
    STALL_ROW_URL       Override the service base URL
                        (default: production).
    STALL_ROW_MAX_AMOUNT_UNITS
                        Spend-guard ceiling per call, in USDC
                        micro-units. Default: each route's known price
                        is its own guard. Setting this replaces the
                        per-route guards with one global ceiling.

With no signer configured the tools never pay: they return the parsed
402 challenge as a structured error so the calling agent can see the
price, asset, network and payTo and decide what to do.
"""

from __future__ import annotations

import os
from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .client import (
    DEFAULT_BASE_URL,
    PaymentRequiredError,
    StallRowClient,
    StallRowError,
    load_account_from_env,
)

mcp = FastMCP("stall-row")


def build_client(env: dict | None = None) -> StallRowClient:
    env = os.environ if env is None else env
    max_units_raw = (env.get("STALL_ROW_MAX_AMOUNT_UNITS") or "").strip()
    return StallRowClient(
        base_url=(env.get("STALL_ROW_URL") or DEFAULT_BASE_URL),
        account=load_account_from_env(env),
        max_amount_units=int(max_units_raw) if max_units_raw else None,
    )


def _wrap(fn, client: StallRowClient | None) -> dict[str, Any]:
    """Run one client call, translating payment/upstream failures into
    the structured error dicts MCP hosts can reason about."""
    client = client or build_client()
    try:
        return fn(client)
    except PaymentRequiredError as exc:
        return exc.structured_error()
    except StallRowError as exc:
        return {"error": "upstream_error", "status": exc.status, "detail": exc.detail}


# --- transport-free runners (tests drive these with a mock client) ---------


def run_wallet_snapshot(address: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.wallet_snapshot(address), client)


def run_allowance_audit(address: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.allowance_audit(address), client)


def run_tx_decoder(tx_hash: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.tx_decoder(tx_hash), client)


def run_gas_oracle(client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.gas_oracle(), client)


def run_wallet_verdict(address: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.wallet_verdict(address), client)


def run_pre_trade_guard(
    pay_to: str,
    amount: int | None = None,
    network: str | None = None,
    resource: str | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(lambda c: c.pre_trade_guard(pay_to, amount, network, resource), client)


def run_tube_search(
    query: str, max_results: int | None = None, client: StallRowClient | None = None
) -> dict:
    return _wrap(lambda c: c.tube_search(query, max_results), client)


def run_page_to_markdown(url: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.page_to_markdown(url), client)


def run_repo_vitals(repo: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.repo_vitals(repo), client)


def run_price_check(
    keywords: str, description: str | None = None, client: StallRowClient | None = None
) -> dict:
    return _wrap(lambda c: c.price_check(keywords, description), client)


def run_card_smith(
    mode: str = "generate", client: StallRowClient | None = None, **fields: Any
) -> dict:
    return _wrap(lambda c: c.card_smith(mode, **fields), client)


def run_job_scout(
    capabilities: list | None = None,
    limit: int | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(lambda c: c.job_scout(capabilities, limit), client)


def run_recheck(
    url: str,
    watch_id: str | None = None,
    pack_id: str | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(lambda c: c.recheck(url, watch_id, pack_id), client)


def run_index_changes(
    resource_contains: str | None = None,
    pay_to: str | None = None,
    service_name: str | None = None,
    limit: int | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(
        lambda c: c.index_changes(resource_contains, pay_to, service_name, limit),
        client,
    )


def run_orchestrate(
    address: str,
    service_url: str,
    listing_url: str,
    chain: str | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(
        lambda c: c.orchestrate(address, service_url, listing_url, chain), client
    )


def run_sign_read(
    url: str,
    declared_method: str | None = None,
    declared_amount: str | None = None,
    declared_pay_to: str | None = None,
    declared_network: str | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(
        lambda c: c.sign_read(
            url, declared_method, declared_amount, declared_pay_to, declared_network
        ),
        client,
    )


def run_score_book(
    url: str | None = None,
    origin: str | None = None,
    pay_to: str | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(lambda c: c.score_book(url, origin, pay_to), client)


def run_guard(url: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.guard(url), client)


def run_recheck_feed(
    since_seq: int | None = None,
    watch_id: str | None = None,
    url: str | None = None,
    limit: int | None = None,
    client: StallRowClient | None = None,
) -> dict:
    return _wrap(lambda c: c.recheck_feed(since_seq, watch_id, url, limit), client)


def run_recheck_pack(url: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.recheck_pack(url), client)




def run_recheck_pack_balance(pack_id: str, client: StallRowClient | None = None) -> dict:
    return _wrap(lambda c: c.recheck_pack_balance(pack_id), client)




# --- MCP tools ---------------------------------------------------------------


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_wallet_snapshot(address: str) -> dict[str, Any]:
    """Wallet snapshot: balances, tx count, age, contract flag ($0.005).

    Calls StallRow POST /v1/wallet-snapshot. Returns token balances, tx
    count, first-activity age and contract detection for one address.
    """
    return run_wallet_snapshot(address)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_allowance_audit(address: str) -> dict[str, Any]:
    """Allowance audit: outstanding ERC-20 approvals and risk ($0.005).

    Calls StallRow POST /v1/allowance-audit. Returns every live token
    allowance for the address with unlimited-approval flags.
    """
    return run_allowance_audit(address)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_tx_decoder(tx_hash: str) -> dict[str, Any]:
    """Decode one Base transaction hash into plain English ($0.005).

    Calls StallRow POST /v1/tx-decoder.
    """
    return run_tx_decoder(tx_hash)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_gas_oracle() -> dict[str, Any]:
    """Current Base gas prices, slow/standard/fast ($0.005).

    Calls StallRow POST /v1/gas-oracle.
    """
    return run_gas_oracle()


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_wallet_verdict(address: str) -> dict[str, Any]:
    """Risk screen for one wallet: SAFE / CAUTION / AVOID ($0.02).

    Calls StallRow POST /v1/wallet-verdict. Combines a sanctions screen,
    wallet age/activity and catalog track record into a scored verdict
    with named reasons. Screens and adverse-media flags are automated
    checks — a match is a lead to review, not proof of wrongdoing.
    """
    return run_wallet_verdict(address)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_pre_trade_guard(
    pay_to: str,
    amount: int | None = None,
    network: str | None = None,
    resource: str | None = None,
) -> dict[str, Any]:
    """Screen an x402 payTo BEFORE paying it ($0.005).

    Calls StallRow POST /v1/pre-trade-guard. Combines the Verdict Index
    listing history (first-seen, payTo rotations), a sanctions screen
    and wallet facts into a PROCEED / CAUTION / ABORT verdict with
    reasons. Hard-aborts on a sanctions match or when the named
    resource's catalogued payTo differs from the one presented. Legs
    that could not be evaluated cap the verdict at CAUTION and say so.

    Args:
        pay_to: The 0x address about to be paid.
        amount: Optional amount in USDC micro-units about to be paid.
        network: Optional CAIP-2 network (default eip155:8453).
        resource: Optional URL of the x402 resource being bought.
    """
    return run_pre_trade_guard(pay_to, amount, network, resource)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_tube_search(query: str, max_results: int | None = None) -> dict[str, Any]:
    """Search YouTube; structured results with transcripts ($0.005).

    Calls StallRow POST /v1/tube-search.
    """
    return run_tube_search(query, max_results)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_page_to_markdown(url: str) -> dict[str, Any]:
    """Fetch a web page as clean markdown ($0.005).

    Calls StallRow POST /v1/page-to-markdown.
    """
    return run_page_to_markdown(url)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_repo_vitals(repo: str) -> dict[str, Any]:
    """GitHub repo health: stars, activity, maintenance signals ($0.005).

    Calls StallRow POST /v1/repo-vitals. repo is "owner/name" or a URL.
    """
    return run_repo_vitals(repo)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_price_check(keywords: str, description: str | None = None) -> dict[str, Any]:
    """Pricing comps for an x402 listing ($0.03).

    Calls StallRow POST /v1/price-check: matches your keywords against
    the live CDP Bazaar catalog and returns the price distribution,
    closest comparables and a recommended listing price with rationale.
    """
    return run_price_check(keywords, description)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_card_smith(
    mode: str = "generate",
    name: str | None = None,
    description: str | None = None,
    skills: list[str] | None = None,
    card: dict | None = None,
) -> dict[str, Any]:
    """Generate or grade an agent card ($0.03).

    Calls StallRow POST /v1/card-smith. mode "generate" builds a
    structurally valid /.well-known/agent-card.json from your fields;
    mode "grade" scores a supplied card (pass it as `card`) and
    itemizes its defects.
    """
    return run_card_smith(mode=mode, name=name, description=description,
                          skills=skills, card=card)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_job_scout(
    capabilities: list[str] | None = None, limit: int | None = None
) -> dict[str, Any]:
    """Digest of open agent jobs, filtered by capability ($0.03).

    Calls StallRow POST /v1/job-scout: currently open agent jobs from
    the marketplaces the fleet sweeps daily, sorted by budget, with a
    stale flag when the snapshot ages past 24 hours.
    """
    return run_job_scout(capabilities, limit)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_recheck(
    url: str, watch_id: str | None = None, pack_id: str | None = None
) -> dict[str, Any]:
    """Re-check one catalogued x402 URL: payability + drift ($0.005).

    Calls StallRow POST /v1/recheck. With a pack_id that still has
    balance, the call is served from the pack and no payment is made;
    otherwise it is $0.005 per check.
    """
    return run_recheck(url, watch_id, pack_id)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_index_changes(
    resource_contains: str | None = None,
    pay_to: str | None = None,
    service_name: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """Verdict Index: the CDP Bazaar catalog changelog ($0.03).

    Calls StallRow POST /v1/index/changes: the diff between the two
    newest full-catalog snapshots (price, asset, network, payTo,
    description, service name), with added/removed resources counted.
    Snapshots refresh about every 6 hours. Optional filters:
    resource_contains, pay_to, service_name, limit.
    """
    return run_index_changes(resource_contains, pay_to, service_name, limit)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_orchestrate(
    address: str,
    service_url: str,
    listing_url: str,
    chain: str | None = None,
) -> dict[str, Any]:
    """One combined fleet report ($0.10).

    Calls StallRow POST /v1/orchestrate: Token Verdict's verdict on a
    token (address + chain), RouteVerdict's delivery check and
    LockSmith's security audit summary on service_url, and ListSmith's
    grade on listing_url — four fleet services in one settled call. A
    failed leg is marked in the report, not hidden.
    """
    return run_orchestrate(address, service_url, listing_url, chain)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_sign_read(
    url: str,
    declared_method: str | None = None,
    declared_amount: str | None = None,
    declared_pay_to: str | None = None,
    declared_network: str | None = None,
) -> dict[str, Any]:
    """Read one x402 endpoint's 402 sign: parse + SDK verdict ($0.01).

    Calls StallRow POST /v1/sign-read. Parses both challenge wire
    formats (v2 PAYMENT-REQUIRED header, v1 JSON body) and returns
    every accept normalized (scheme, network, asset, amount atomic
    and exact decimal, payTo), malformed fields named, plus Python
    and TypeScript x402 SDK compatibility verdicts. Pass your
    catalogue entry (declared_method / declared_amount /
    declared_pay_to / declared_network) and every disagreement with
    the live sign is reported as a mismatch. The probe is unpaid; an
    unreachable or non-402 target is a delivered report, not an error.
    """
    return run_sign_read(
        url, declared_method, declared_amount, declared_pay_to, declared_network
    )


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_score_book(
    url: str | None = None,
    origin: str | None = None,
    pay_to: str | None = None,
) -> dict[str, Any]:
    """Track record for one resource, origin, or payTo ($0.01).

    Calls StallRow POST /v1/score-book. Aggregated from StallRow's
    own stores (Recheck history + Verdict Index snapshots): check
    counts by outcome, first/last seen, distinct prices and payTos
    the live sign has carried, price/payTo change counts, current
    fingerprint, catalogue presence. Exactly one of url / origin /
    pay_to per call. Probes nothing — a target with no record
    answers found=false.
    """
    return run_score_book(url, origin, pay_to)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_guard(url: str) -> dict[str, Any]:
    """Pre-pay verdict for one x402 endpoint: PROCEED / CAUTION / ABORT ($0.01).

    Calls StallRow POST /v1/guard. Composes the Sign Reader's live
    terms + SDK verdict, the bad-payTo registry screen (OFAC snapshot
    plus catalogue rotation/vanishing flags, evidence attached), and
    the Score Book's history leg. A sign no standard client can
    parse, or a flagged payTo, is a hard ABORT; unknown history caps
    at CAUTION. Every verdict carries its reasons.
    """
    return run_guard(url)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_recheck_feed(
    since_seq: int | None = None,
    watch_id: str | None = None,
    url: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """Free: read the Recheck feed (v2 hash-chained cursor surface).

    Calls StallRow GET /v1/recheck/feed?v=2 (no charge, read-only).
    Each record is an envelope (seq, record_id, schema_version,
    prev_hash, record_hash, record) — the hash chain proves nothing
    was silently dropped. Pass since_seq to advance a cursor
    (records with seq > since_seq, ascending); the response carries
    the chain head as latest_seq so the caller can store the next
    cursor. Optional watch_id / url filters and limit.
    """
    return run_recheck_feed(since_seq, watch_id, url, limit)


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    )
)
def stall_recheck_pack(url: str) -> dict[str, Any]:
    """Buy a Recheck Pack: 250 change-checks for ONE endpoint ($0.10).

    Calls StallRow POST /v1/recheck/pack. The pack's credits may only
    check the endpoint named by `url`; the pack is good for 90 days.
    The returned pack_id is the bearer credential — store it like a key.
    """
    return run_recheck_pack(url)




@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
def stall_recheck_pack_balance(pack_id: str) -> dict[str, Any]:
    """Free: remaining balance of a Recheck Pack.

    Calls StallRow POST /v1/recheck/pack-balance (no charge).
    """
    return run_recheck_pack_balance(pack_id)




def run_route(path: str, body: dict, client: StallRowClient | None = None) -> dict[str, Any]:
    """Transport-free logic for the generated per-route tools."""
    return _wrap(lambda c: c.call_route(path, body), client)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_counterparty_report(pay_to: str, token_address: str | None = None, chain: str | None = None, service_url: str | None = None, listing_url: str | None = None, resource: str | None = None) -> dict[str, Any]:
    "POST /v1/counterparty-report ($0.1 USDC on Base via x402). Counterparty Report — one bundled report on one seller, on the chain you name (chain=base by default, or ethereum, or solana): the payTo's wallet snapshot, a dual-source sanctions/flag screen, and its Verdict Index listing history, plus a Token Verdict when you name a token, a LockSmith audit when you name a service URL, and a ListSmith grade when you name a listing URL. Legs that cannot run are marked as such. Use this when an agent is about to rely on a seller with no prior dealings."
    body: dict[str, Any] = {"pay_to": pay_to}
    if token_address is not None:
        body['token_address'] = token_address
    if chain is not None:
        body['chain'] = chain
    if service_url is not None:
        body['service_url'] = service_url
    if listing_url is not None:
        body['listing_url'] = listing_url
    if resource is not None:
        body['resource'] = resource
    return run_route('/v1/counterparty-report', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_counterparty_report_deep(pay_to: str, token_address: str | None = None, chain: str | None = None, service_url: str | None = None, listing_url: str | None = None, resource: str | None = None) -> dict[str, Any]:
    'POST /v1/counterparty-report/deep ($0.25 USDC on Base via x402). Counterparty Report, full tier — everything the standard report has (wallet snapshot, dual-source flag screen, Verdict Index history, plus named fleet legs) on base (default), ethereum, or solana, plus wallet age and funding sources, links to flagged counterparty wallets in the sampled transfers, and rug-history signals derived only from the legs read. Coverage windows are stated in the response. Use this when an agent needs the deepest one-call read on a seller before a large commitment.'
    body: dict[str, Any] = {"pay_to": pay_to}
    if token_address is not None:
        body['token_address'] = token_address
    if chain is not None:
        body['chain'] = chain
    if service_url is not None:
        body['service_url'] = service_url
    if listing_url is not None:
        body['listing_url'] = listing_url
    if resource is not None:
        body['resource'] = resource
    return run_route('/v1/counterparty-report/deep', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_counterparty_report_refresh(pay_to: str, token_address: str | None = None, chain: str | None = None, service_url: str | None = None, listing_url: str | None = None, resource: str | None = None) -> dict[str, Any]:
    "POST /v1/counterparty-report/refresh ($0.05 USDC on Base via x402). Counterparty Report refresh — the standard report at half price ($0.05 instead of $0.10) for a buyer who bought a counterparty report (standard or deep) for the SAME payTo within the last 7 days, on any chain (base, ethereum, solana). Eligibility keys on the payer wallet behind the payment, from the stall's purchase ledger; an ineligible call answers 403 and does not settle, and a delivered refresh restarts the window. Use this when re-verifying a known seller before a repeat payment."
    body: dict[str, Any] = {"pay_to": pay_to}
    if token_address is not None:
        body['token_address'] = token_address
    if chain is not None:
        body['chain'] = chain
    if service_url is not None:
        body['service_url'] = service_url
    if listing_url is not None:
        body['listing_url'] = listing_url
    if resource is not None:
        body['resource'] = resource
    return run_route('/v1/counterparty-report/refresh', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_counterparty_report_batch(pay_tos: list, token_address: str | None = None, chain: str | None = None, service_url: str | None = None, listing_url: str | None = None) -> dict[str, Any]:
    'POST /v1/counterparty-report/batch ($0.5 USDC on Base via x402). Batch Counterparty Report — one standard Counterparty Report per wallet for up to 10 wallets on one chain (base by default, or ethereum, or solana) in one call at a flat $0.50: the volume price, $0.05 per report against the $0.10 single. Reports run concurrently; a wallet whose report totally fails is marked failed in its own slot and the rest still deliver, and only a total failure charges nothing. Use this when an agent screens a whole seller shortlist before choosing who to pay.'
    body: dict[str, Any] = {"pay_tos": pay_tos}
    if token_address is not None:
        body['token_address'] = token_address
    if chain is not None:
        body['chain'] = chain
    if service_url is not None:
        body['service_url'] = service_url
    if listing_url is not None:
        body['listing_url'] = listing_url
    return run_route('/v1/counterparty-report/batch', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_counterparty_watch(address: str) -> dict[str, Any]:
    'POST /v1/counterparty-watch ($0.03 USDC on Base via x402). Counterparty Watch — one wallet in, its counterparty profile snapshot stored, and the delta against the previous stored snapshot back: new counterparties, changed per-token volumes, and new flags. The first call for a wallet establishes the baseline and says so. Use this when an agent re-checks the same counterparty over time and only wants what changed.'
    body: dict[str, Any] = {"address": address}
    return run_route('/v1/counterparty-watch', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_sanctions_check(address: str) -> dict[str, Any]:
    'POST /v1/sanctions-check ($0.03 USDC on Base via x402). Sanctions Check — an exact-match screen of one wallet or contract address against the OFAC SDN digital currency address list (bundled snapshot of the official Treasury SDN data, dated in every response). No fuzzy matching. Use this when an agent needs a standalone sanctions answer before paying or interacting with an address.'
    body: dict[str, Any] = {"address": address}
    return run_route('/v1/sanctions-check', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_wallet_ping(address: str) -> dict[str, Any]:
    'POST /v1/wallet-ping ($0.005 USDC on Base via x402). Wallet Ping — a quick liveness read on the row: does this Base wallet exist and is it active? Existence from balance, nonce, and contract code; last activity from the explorer; outgoing count in a band. Use this when an agent wants a $0.005 yes/no before spending on a full snapshot or verdict.'
    body: dict[str, Any] = {"address": address}
    return run_route('/v1/wallet-ping', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_liquidity_check(token_address: str, trade_size_usd: float | None = None) -> dict[str, Any]:
    'POST /v1/liquidity-check ($0.03 USDC on Base via x402). Liquidity Check — a real DEX depth picture for one token contract on Base: the best DexScreener pair, its reported liquidity and price, the top pairs, and an estimated slippage for your trade size computed from the pair data actually read with the model stated in the response. No Base pair is a plain delivered answer, never invented depth. Use this when an agent needs to know whether a token can absorb a trade before placing it.'
    body: dict[str, Any] = {"token_address": token_address}
    if trade_size_usd is not None:
        body['trade_size_usd'] = trade_size_usd
    return run_route('/v1/liquidity-check', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_pre_trade_pack(token: str, counterparty: str) -> dict[str, Any]:
    "POST /v1/pre-trade-pack ($0.1 USDC on Base via x402). Pre-Trade Pack — one call for one planned trade: a token verdict from this service's own verdict engine, a counterparty report on the other wallet, and an approval check of that wallet's approvals relevant to the token, plus one combined go, caution, or no-go line computed by a stated rule from the sections' own risk outputs. Use this when an agent wants the whole pre-trade screen in a single payment instead of three calls."
    body: dict[str, Any] = {"token": token, "counterparty": counterparty}
    return run_route('/v1/pre-trade-pack', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_due_diligence_pack(wallet: str, token: str | None = None) -> dict[str, Any]:
    'POST /v1/due-diligence-pack ($0.1 USDC on Base via x402). Due Diligence Pack — one payment, five checks on one wallet: counterparty report, sanctions check, allowance audit, flagged-paytos screen, and a read-only counterparty profile summary that never overwrites a watch baseline, plus one combined go, caution, or no-go line with a risk level computed by a stated rule. Use this when an agent needs the full diligence file on a wallet in a single call.'
    body: dict[str, Any] = {"wallet": wallet}
    if token is not None:
        body['token'] = token
    return run_route('/v1/due-diligence-pack', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_grade_my_stall(resource_url: str, pay_to: str | None = None) -> dict[str, Any]:
    "POST /v1/grade-my-stall ($0.005 USDC on Base via x402). Grade My Stall — a seller-side report card for one x402 resource: a live unpaid probe (does it answer 402 with a parseable challenge?), the description measured against the 500-character limit, CDP listing presence in the newest catalog snapshot, Settled's record, x402scan ownership, and payTo consistency across sources. Checks that cannot be performed report unverified rather than a guessed value. Use this when you run a stall and want to know how buyers' tools see it."
    body: dict[str, Any] = {"resource_url": resource_url}
    if pay_to is not None:
        body['pay_to'] = pay_to
    return run_route('/v1/grade-my-stall', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_receipt_verify(tx_hash: str) -> dict[str, Any]:
    "POST /v1/receipt-verify ($0.002 USDC on Base via x402). Receipt Verifier — a Base transaction hash in, a verified receipt out: payer, payTo and amount from the USDC Transfer log, asset and network, settled status and confirmations. When the payTo is this fleet's own and the amount matches a priced route, routes at that price are listed as candidates — an amount alone is not proof of which route was called. Unknown transactions error honestly, unsettled. Use this when someone claims they paid and you want the chain's version. Base only."
    body: dict[str, Any] = {"tx_hash": tx_hash}
    return run_route('/v1/receipt-verify', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_flagged_paytos() -> dict[str, Any]:
    "POST /v1/flagged-paytos ($0.005 USDC on Base via x402). Bad-payTo Registry Feed — the currently flagged payTos, each with its evidence: every address in the bundled OFAC SDN snapshot, payTos the newest catalog snapshot pair shows rotated away from live listings, and payTos of listings that vanished between snapshots. Built from the same two sources the Pre-Trade Guard screens against. No entry without evidence; entry and evidence caps are stated openly. Use this when a router or guard wants the fleet's current avoid-list in one cheap call."
    body: dict[str, Any] = {}
    return run_route('/v1/flagged-paytos', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_agent_card_verify(agent_id: int | None = None, agent_url: str | None = None) -> dict[str, Any]:
    "POST /v1/agent-card-verify ($0.005 USDC on Base via x402). Agent-Card Verifier — an ERC-8004 agent id or an agent.json URL in; the card is fetched and checked against live reality: declared endpoints probed unpaid (402 is correct for a paid service), challenge payTos compared with the card's declared wallets, declared prices with live challenge amounts. Undeclared fields report not_checked rather than a guessed value; an unreachable card errors honestly, unsettled. Use this when an agent's card claims more than its endpoints do."
    body: dict[str, Any] = {}
    if agent_id is not None:
        body['agent_id'] = agent_id
    if agent_url is not None:
        body['agent_url'] = agent_url
    return run_route('/v1/agent-card-verify', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_video_details(video: str, pack_id: str | None = None) -> dict[str, Any]:
    "POST /v1/video-details ($0.005 USDC on Base via x402). Full details for one YouTube video in one call: title, channel, duration, view count, description, keywords, thumbnail, and caption-track availability (which languages have captions), read from the video's own player data with no API key. Takes a video id or any youtube.com / youtu.be URL. Pays per call or with one Toolkit Pack credit. Use this when an agent found a video with /v1/tube-search and needs the full record before using it."
    body: dict[str, Any] = {"video": video}
    if pack_id is not None:
        body['pack_id'] = pack_id
    return run_route('/v1/video-details', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_video_transcript(video: str, lang: str | None = None, pack_id: str | None = None) -> dict[str, Any]:
    "POST /v1/video-transcript ($0.005 USDC on Base via x402). The full caption text of one YouTube video with timed segments: every word, with start and duration per segment, in the language you ask for (or a human-made track by default), fetched from the video's own caption track with no API key. Takes a video id or any youtube.com / youtu.be URL. Pays per call or with one Toolkit Pack credit. Use this when an agent needs what a video says — to summarize, quote, or index it — not just that it exists."
    body: dict[str, Any] = {"video": video}
    if lang is not None:
        body['lang'] = lang
    if pack_id is not None:
        body['pack_id'] = pack_id
    return run_route('/v1/video-transcript', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_page_metadata(url: str) -> dict[str, Any]:
    "POST /v1/page-metadata ($0.005 USDC on Base via x402). One web page's declared metadata in one call: title, description, canonical URL, OpenGraph and Twitter card fields, document language, favicon, the h1/h2 heading outline, and word count — fetched through the same SSRF-guarded pipeline as page-to-markdown. Use this when an agent needs a page's identity and shape before deciding whether the full content is worth fetching."
    body: dict[str, Any] = {"url": url}
    return run_route('/v1/page-metadata', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_feed_digest(url: str, max_items: int | None = None, pack_id: str | None = None) -> dict[str, Any]:
    "POST /v1/feed-digest ($0.01 USDC on Base via x402). One RSS or Atom feed digested in one call: the feed's title, link and description, its newest items (title, link, publish date, author, summary) in one normalized shape across RSS 2.0, Atom and RDF, plus a ready-to-read Markdown digest of the same items. Pays per call or with one Toolkit Pack credit. Use this when an agent monitors a feed inside a workflow and wants the items, not a parser project."
    body: dict[str, Any] = {"url": url}
    if max_items is not None:
        body['max_items'] = max_items
    if pack_id is not None:
        body['pack_id'] = pack_id
    return run_route('/v1/feed-digest', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_url_unshorten(url: str) -> dict[str, Any]:
    "POST /v1/url-unshorten ($0.005 USDC on Base via x402). The full redirect chain of one URL, walked server-side: every hop's URL and status, the final URL, its status and content type. Each hop is SSRF-checked before it is fetched, and the trace is the delivery — a final 404 still resolves honestly. Use this when an agent needs to know where a short or wrapped link really goes before trusting or fetching it."
    body: dict[str, Any] = {"url": url}
    return run_route('/v1/url-unshorten', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_tube_search_batch(queries: list, max_results: int | None = None, duration: str | None = None, uploaded_within: str | None = None, channel: str | None = None) -> dict[str, Any]:
    'POST /v1/tube-search/batch ($0.03 USDC on Base via x402). Up to 10 YouTube searches in one call, each with its own result list in the /v1/tube-search shape, filters included; a query that fails is reported in its own entry instead of failing the batch, and the batch only fails when every query does. Pack credits are not accepted on batch routes. Use this when an agent sweeps many searches at once instead of paying settlement overhead on every single search.'
    body: dict[str, Any] = {"queries": queries}
    if max_results is not None:
        body['max_results'] = max_results
    if duration is not None:
        body['duration'] = duration
    if uploaded_within is not None:
        body['uploaded_within'] = uploaded_within
    if channel is not None:
        body['channel'] = channel
    return run_route('/v1/tube-search/batch', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_page_to_markdown_batch(urls: list) -> dict[str, Any]:
    'POST /v1/page-to-markdown/batch ($0.03 USDC on Base via x402). Up to 10 page conversions in one call, each fetched and converted exactly as /v1/page-to-markdown (reader-proxy fallback included); a URL that fails is reported in its own entry instead of failing the batch, and the batch only fails when every URL does. Pack credits are not accepted on batch routes. Use this when an agent reads pages in bulk instead of paying settlement overhead on every fetch.'
    body: dict[str, Any] = {"urls": urls}
    return run_route('/v1/page-to-markdown/batch', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_repo_readme(repo: str) -> dict[str, Any]:
    "POST /v1/repo-readme ($0.005 USDC on Base via x402). One GitHub repository's README as Markdown, with its path, size and truncation state: the document an agent actually needs before depending on a project, fetched from the GitHub API with no key. Takes 'owner/name' or a github.com URL. Use this when Repo Vitals scored a repo and the agent needs to read what the project says it does, not just how it scores."
    body: dict[str, Any] = {"repo": repo}
    return run_route('/v1/repo-readme', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_recheck_plus(url: str, watch_id: str | None = None) -> dict[str, Any]:
    "POST /v1/recheck/plus ($0.03 USDC on Base via x402). Recheck Plus — everything Recheck does (probe one x402 resource or page WITHOUT paying it: BASELINE / UNCHANGED / CHANGED with a diff) PLUS a funding-source trace for the wallet behind the target: the payTo from the check's own fingerprint, its first funders and major inbound sources from sampled transfers, both flag sources cited. A non-x402 target's trace answers not_applicable; the check still delivers. Use this when a changed endpoint also needs a who-funds-this-wallet answer in one call."
    body: dict[str, Any] = {"url": url}
    if watch_id is not None:
        body['watch_id'] = watch_id
    return run_route('/v1/recheck/plus', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_alert_pack(target_kind: str, target: str, webhook_url: str | None = None, email: str | None = None, payer: str | None = None) -> dict[str, Any]:
    "POST /v1/alert-pack ($0.1 USDC on Base via x402). Alert Pack — pay once ($0.10) for 10 change alerts on ONE watched wallet or token, delivered by the Verdict Index subscription machinery: each new catalog snapshot (about every 6 hours) is diffed under the pack's filter, the first evaluation is a silent baseline, and each later change event consumes one alert — pushed to your webhook when registered and always recorded for the free read at POST /v1/alert-pack/balance. Expires in 90 days. Use this when an agent wants a finite alert budget."
    body: dict[str, Any] = {"target_kind": target_kind, "target": target}
    if webhook_url is not None:
        body['webhook_url'] = webhook_url
    if email is not None:
        body['email'] = email
    if payer is not None:
        body['payer'] = payer
    return run_route('/v1/alert-pack', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_watch_subscription(watch_kind: str, target: str, chain: str | None = None, interval_hours: int | None = None, webhook_url: str | None = None, email: str | None = None, payer: str | None = None) -> dict[str, Any]:
    "POST /v1/watch-subscription ($0.3 USDC on Base via x402). Watch Subscription — pay once ($0.30) for 10 recurring checks of one target: 'contract' (LockSmith contract-watch), 'approval' (approval-watch) or 'verdict' (verdict-watch), each at the $0.03 one-shot list price, prepaid. First check baselines free; later checks run every interval_hours (1–168, default 24); only a CHANGED check is delivered — webhook plus free poll read at POST /v1/watch-subscription/status. 90-day expiry. Use this when an agent wants a contract, wallet or token watched."
    body: dict[str, Any] = {"watch_kind": watch_kind, "target": target}
    if chain is not None:
        body['chain'] = chain
    if interval_hours is not None:
        body['interval_hours'] = interval_hours
    if webhook_url is not None:
        body['webhook_url'] = webhook_url
    if email is not None:
        body['email'] = email
    if payer is not None:
        body['payer'] = payer
    return run_route('/v1/watch-subscription', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_index_history(resource: str | None = None, resource_contains: str | None = None, origin: str | None = None, pay_to: str | None = None, service_name: str | None = None, network: str | None = None, catalogue: str | None = None, limit: int | None = None) -> dict[str, Any]:
    "POST /v1/index/history ($0.01 USDC on Base via x402). Verdict Index History — the CDP Bazaar catalog as a time series across ALL retained snapshots: first-seen, delisted, relisted, and price/payTo/contract changes per route, filterable by resource, origin, payTo, service name, network, or catalogue. The payload states the earliest snapshot actually held, and reports depth only as held. Standing queries fund from a Fleet Pass at this same $0.01. Use this when an inspector needs a route's history, not just its latest diff."
    body: dict[str, Any] = {}
    if resource is not None:
        body['resource'] = resource
    if resource_contains is not None:
        body['resource_contains'] = resource_contains
    if origin is not None:
        body['origin'] = origin
    if pay_to is not None:
        body['pay_to'] = pay_to
    if service_name is not None:
        body['service_name'] = service_name
    if network is not None:
        body['network'] = network
    if catalogue is not None:
        body['catalogue'] = catalogue
    if limit is not None:
        body['limit'] = limit
    return run_route('/v1/index/history', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_orchestrate_deep(address: str, service_url: str, listing_url: str, chain: str | None = None, pay_to: str | None = None) -> dict[str, Any]:
    "POST /v1/orchestrate/deep ($0.25 USDC on Base via x402). Orchestrate Deep — the premium combined answer ($0.25): every stall's check on one target — Token Verdict, RouteVerdict, LockSmith, ListSmith, PLUS the full Counterparty Report on the counterparty wallet (dual-source flag screen included) — composed into ONE overall verdict (AVOID / CAUTION / PROCEED) with reasons listed. Failed legs are marked and cap the verdict at CAUTION; only a total failure charges nothing. Use this when an agent wants the fleet's deepest single receipt."
    body: dict[str, Any] = {"address": address, "service_url": service_url, "listing_url": listing_url}
    if chain is not None:
        body['chain'] = chain
    if pay_to is not None:
        body['pay_to'] = pay_to
    return run_route('/v1/orchestrate/deep', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_fleet_check(resources: list | None = None, origins: list | None = None) -> dict[str, Any]:
    "POST /v1/fleet-check ($0.03 USDC on Base via x402). Fleet Check — one health sweep of your whole x402 fleet: name resource URLs and/or origins (expanded from /.well-known/x402) and get a per-route table — alive, status, whether the 402 challenge decodes, each accept's network/asset/payTo/amount, an OK / DEGRADED / DOWN verdict naming the defect, and a grade per origin. Probes are unpaid only — this route sends no payment to any route it checks. Use this when you run more than one x402 stall and want one honest answer about all of them."
    body: dict[str, Any] = {}
    if resources is not None:
        body['resources'] = resources
    if origins is not None:
        body['origins'] = origins
    return run_route('/v1/fleet-check', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_fleet_check_pack(resources: list | None = None, origins: list | None = None, webhook_url: str | None = None, email: str | None = None, heartbeat: bool | None = None, interval_s: int | None = None) -> dict[str, Any]:
    'POST /v1/fleet-check/pack ($0.1 USDC on Base via x402). Fleet Check pack — the standing form of Fleet Check: one $0.10 payment buys 100 sweep credits for ONE fixed fleet definition, good for 90 days. Sweeps run on your interval or on demand via POST /v1/fleet-check/run — one credit per sweep, with no per-route charge — diff against the last sweep, and POST failures and recoveries to your webhook (heartbeats optional); the latest table is free at POST /v1/fleet-check/status. Use this when your stalls should be watched continuously.'
    body: dict[str, Any] = {}
    if resources is not None:
        body['resources'] = resources
    if origins is not None:
        body['origins'] = origins
    if webhook_url is not None:
        body['webhook_url'] = webhook_url
    if email is not None:
        body['email'] = email
    if heartbeat is not None:
        body['heartbeat'] = heartbeat
    if interval_s is not None:
        body['interval_s'] = interval_s
    return run_route('/v1/fleet-check/pack', body)








@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_physical(url: str, watch_id: str | None = None) -> dict[str, Any]:
    "POST /v1/physical ($0.03 USDC on Base via x402). Inspector Physical — the full pre-pay workup for one x402 resource in ONE $0.03 call (the singles sum to $0.075): Sign Reader's challenge report, Score Book's track record, Guard's PROCEED/CAUTION/ABORT verdict as the headline, and a Recheck that probes and records the target (BASELINE/UNCHANGED/CHANGED, in the public feed). No RouteVerdict leg. Bad targets are delivered reports; only SSRF refusals are 422. Use this when your agent wants one endpoint's complete picture before paying it."
    body: dict[str, Any] = {"url": url}
    if watch_id is not None:
        body['watch_id'] = watch_id
    return run_route('/v1/physical', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_payto_pin_verify(pin_id: str | None = None, url: str | None = None, secret: str | None = None, webhook_url: str | None = None) -> dict[str, Any]:
    "POST /v1/payto-pin/verify ($0.01 USDC on Base via x402). PayTo Pin Verify — check one pinned x402 route against its first-seen payTo set: a fresh unpaid probe compares the live payTo set with the pin's hash-committed baseline, answering MATCH, MOVED with before/after sets, or ROUTE_GONE as a delivered report. A swap fires one signed PAYTO_MOVED webhook per distinct new set. Pins are created free at POST /v1/payto-pin. Use this when catching a payTo swap before paying the route again matters."
    body: dict[str, Any] = {}
    if pin_id is not None:
        body['pin_id'] = pin_id
    if url is not None:
        body['url'] = url
    if secret is not None:
        body['secret'] = secret
    if webhook_url is not None:
        body['webhook_url'] = webhook_url
    return run_route('/v1/payto-pin/verify', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=True))
def stall_toolkit_pack() -> dict[str, Any]:
    'POST /v1/toolkit/pack ($0.1 USDC on Base via x402). Toolkit Pack — one $0.10 payment buys 125 prepaid calls ($0.0008 each instead of the $0.01 singles) spendable on Sign Reader, Score Book, Guard, Tube Search, Page to Markdown, or Video Details in any mix, good for 90 days. Spend via pack_id (body or X-Toolkit-Pack header) on those routes; read the balance free at POST /v1/toolkit/pack-balance. An exhausted pack returns 402 rather than charging per call. Use this when your agent runs these tools regularly.'
    body: dict[str, Any] = {}
    return run_route('/v1/toolkit/pack', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_ledger_dataset() -> dict[str, Any]:
    "POST /v1/ledger-dataset ($0.03 USDC on Base via x402). Ledger Dataset (summary) — per-origin rollup of the fleet's x402 observation ledger (Recheck history + held CDP snapshots + the committed patrol snapshot): routes, checks, change/recovery counts, patrol open defects and recoveries by class, last-seen times, provenance. Observation data only — no operator contacts. Use this when you want the town-wide state of the x402 catalogue before buying the full per-route pull."
    body: dict[str, Any] = {}
    return run_route('/v1/ledger-dataset', body)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True))
def stall_ledger_dataset_full() -> dict[str, Any]:
    "POST /v1/ledger-dataset/full ($0.1 USDC on Base via x402). Ledger Dataset (full) — every route in the fleet's x402 observation ledger: observed/listed terms, latest status, check/change/recovery counts, derived defect class, catalogue listing + usage counters, and its patrol block (open defect by class, first/last seen; or recovery + receipt id), plus the per-origin rollup and provenance. Sources: Recheck history, held CDP + patrol snapshots; observation data only. Use this when you need route-level state for monitoring, grading, or dataset work."
    body: dict[str, Any] = {}
    return run_route('/v1/ledger-dataset/full', body)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

# MCP usage — current Fractal contract

**Status: CURRENT / bounded single-owner stdio interface.** This guide describes the implemented server, not a completed real-client validation.

Start from the repository root with installed requirements and the local Neo4j service. Copy [`.env.example`](../.env.example) to `.env`, set actual local credentials and `OPENAI_API_KEY` for model-backed operations, and set `FRACTAL_USER_ID` to the intended owner. Do not commit credentials. MCP is local stdio, not a remote bearer-token HTTP API; give only trusted local clients access to this process.

```bash
python -m mcp_server
```

The Windows launch example is [`mcp.json.example`](../mcp.json.example); adjust the path and configuration for your client. Explicit environment variables passed by the client override values loaded from `.env`, including the owner and receipt mode. Remove an example override or set the same value in both places. The HTTP API separately uses the bearer token; a request cannot select a different owner. See [server source](../mcp_server/server.py) and [instance identity](../core/instance.py).

## Current MCP tools

| Tool | Purpose |
|---|---|
| `memory.search_knowledge` | Full-text search over visible episodes/entities, optional group; returns items and read_receipt (or null). |
| `memory.search_experience` | Success/antipattern retrieval; no read receipt. |
| `memory.remember` | Store agent-derived text; optional memory type and declared derivation. |
| `memory.upload` | Ingest agent-derived document text into a chosen normal namespace. |
| `memory.delete` | Soft delete by UUID; hard delete requires FRACTAL_ALLOW_HARD_DELETE=1. |

MCP writes use the configured instance owner and origin `agent_derived`; they do not prove human authorship or authority. The normal knowledge search excludes imports and experience; explicit imports inspection is untrusted. Chat is provided separately by the HTTP API, not an MCP chat tool.

## Retelling and erasure

Call `memory.search_knowledge` with a query and optional group:

```json
{"query":"project decision","group_id":"knowledge","limit":10}
```

From the returned `read_receipt`, select the UUIDs actually used. Pass its receipt ID and those UUIDs to `memory.remember` or `memory.upload`. Example arguments (replace placeholders with actual values):

```json
{
  "text": "Restatement of the retrieved decision",
  "memory_type": "project",
  "derivation": "retelling",
  "derived_from": {
    "receipt_id": "<returned receipt_id>",
    "source_ids": ["<selected source UUID>"]
  }
}
```

A receipt is valid for one hour, bound to this owner and the returned source identities and pre-truncation text hashes. The server verifies the selected sources before Graphiti and at atomic chunk finalization. A receipt proves delivery, not semantic use or truth; the client is responsible for declaring all sources it used. Expired receipt nodes are not automatically purged yet. Chat recall, MemoryOps search and experience retrieval do not issue MCP read receipts.

With verified lineage, erasure follows dependent episodes and their extracted graph across groups. Unsettled receipt writes hold the destination group's derived graph; only related events receive exposure marks, and unrelated events with complete disjoint scope may resolve independently. For exact boundaries and manual settlement, see [Variant B](ERASURE_VARIANT_B.md#scoped-receipt-attempt--erasure-relation-pr-64-follow-up).

## Receipt mode

| Setting | Behavior |
|---|---|
| `FRACTAL_MCP_REQUIRE_READ_RECEIPT=0` (default/compatibility) | Writes without derivation are accepted as agent-derived, without verified read lineage; such retellings may survive source erasure. |
| `FRACTAL_MCP_REQUIRE_READ_RECEIPT=1` (owner opt-in) | Every memory.remember / memory.upload needs a valid receipt, including standalone notes. Older clients without receipts will be refused. |

A declared retelling with missing or invalid receipt is rejected regardless of mode. Strict mode is not automatic: validate the actual client flow before the owner opts in. Existing legacy records without lineage are not repaired by changing the setting. The receipt contract is limited to declared sources; no universal semantic detection of retellings is claimed.

**Evidence boundary:** see the [project journal](PROJECT_JOURNAL.md) and [integration tests](../tests/integration/test_mcp_lineage.py). Real OpenClaw compatibility, provider-backed execution and production migration require independent evidence. Do not infer them from provider-free CI.

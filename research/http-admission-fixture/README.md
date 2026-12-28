# Synthetic native HTTP admission — Blood research only

This pure Blood decision machine is grounded in the public Rust reference at [commit 975519c139b3dd1c315767230f5d208bd7bd2100](https://github.com/LordGnomish/homelab-mcp-rs/commit/975519c139b3dd1c315767230f5d208bd7bd2100), not in private device traffic:

- [server.rs](https://github.com/LordGnomish/homelab-mcp-rs/blob/975519c139b3dd1c315767230f5d208bd7bd2100/crates/mcp-core/src/server.rs), blob fd358aeb45613f32f890c0ea3e30524a023257c9, handlers/router around lines 162–331.
- [security.rs](https://github.com/LordGnomish/homelab-mcp-rs/blob/975519c139b3dd1c315767230f5d208bd7bd2100/crates/mcp-core/src/security.rs), blob 10b630d74435c9eb7739f5e7665e54e293467f11, default allowlists and authorization around lines 6–200.
- [protocol.rs](https://github.com/LordGnomish/homelab-mcp-rs/blob/975519c139b3dd1c315767230f5d208bd7bd2100/crates/mcp-core/src/protocol.rs), blob d79a55ead67ac5e234b265474a131eb98e894bbd, ID presence, cancellation, version and tool filtering/dispatch.
- [error.rs](https://github.com/LordGnomish/homelab-mcp-rs/blob/975519c139b3dd1c315767230f5d208bd7bd2100/crates/mcp-core/src/error.rs), blob 6919847c6d5adbf5e830c2c94af0f82c51de0b23, forbidden error mapping.

**Scope:** no HTTP listener/client, no TLS or cryptography, no token bytes, no external process, no actual tool dispatch, no actual session store, no device access or production changes. Package capabilities and test capabilities are both empty. The output is a typed proposed HTTP status/RPC error/body kind/transition, not a rendered or sent response. Fixed synthetic read result identifiers cannot reach devices.

## Compatibility and intentional strengthening

| Aspect | Rust reference | Native candidate |
|---|---|---|
| Routes | POST /mcp, GET /healthz (no SSE route) | Explicit GET /mcp => 405; other route/method classes denied. Synthetic /healthz fixed liveness, never real upstream probe. |
| Outer middleware | Timeout 408, rate limit 429 + Retry-After, body max 256 KiB | Preserves trusted timeout/rate and extractor outcomes; no scheduler, rate-bucket store or actual parser. |
| Host/Origin | Default localhost/127.0.0.1/[::1] wildcard ports; Origin omitted accepted | Default loopback rules only, same ASCII normalization and numeric-port matching; missing host, invalid encoding, duplicate/ambiguous header facts denied. No production allowlists or DNS resolution. |
| Authorization | Constant-time Bearer token verifier in Rust | Verifies syntax classification plus externally established verifier result; no imitation crypto or token comparison. A transport adapter must derive all facts from trusted source, not client JSON. 401 + WWW-Authenticate Bearer for failed gate. |
| Protocol | Initialize always responds 2025-03-26 | Negotiates that legacy version even on newer requested version; missing post-init header allowed for existing legacy clients; explicit mismatched header rejected. |
| Notifications | Initialized returns 202; cancellation with absent ID + valid params returns 202 | Ready transition only for phase 1 with missing ID and valid params; cancellation accepted after ready only. Malformed cancellation returns -32601 as reference; unsupported/no-ID requests do not dispatch. 202 body is empty. |
| Tool registry | List hides writes; lookup distinguishes known hidden write -32003 vs unknown -32601 | Two fixed synthetic read identifiers only, hidden write -32003 vs unknown -32601; arguments-shape rejection before lookup and schema validation after hidden/unknown classification. |
| Operational trust | Rust source has no lifecycle/session/replay gate in dispatch, and 256 KiB HTTP max | Stricter 64 KiB native admission cap; session binding, phase 2 and nonreplayed valid request ID mandatory for synthetic tool admission. |

The default fixture `RequestFacts` has **no public field defaults**. The private test helper constructs explicitly fictional verified facts. Only the server-side trusted adapter may supply header-parse status, authenticated provider evidence, session binding, ID/replay classification, registry classification and schema results. Denied decisions never contain a synthetic-read identifier. A future adapter must bind the decision atomically to the authenticated session and actual request/registry entry before any execution. The existing native PQC policy remains separate: no provider output is bound here.

Remaining gates before real HTTP service: actual bounded HTTP parser and body extractor, exact header multiplicity handling, trusted URI/media-type/version negotiation, response ID/JSON renderer and security headers, real constant-time verifier and authenticated channel/provider binding, replay/session storage, cancellation/timeout/rate enforcement with trusted proxy provenance, negative network tests, read-only shadow pilot. The 2025-03-26 transport specification also permits batching and requires Accept negotiation; this candidate does not implement batching or content negotiation and is not full Streamable HTTP conformance. See [2025-03-26 transports](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports) and [lifecycle](https://modelcontextprotocol.io/specification/2025-03-26/basic/lifecycle).

## Verification

Use the verified Blood v0.0.23 compiler archive and Clang 16+ in an isolated disposable Linux x86-64 workspace:

```sh
blood check --all-errors
blood lint
blood test main.blood --engine native
```

Actual native result: check OK, lint 0, picked/executed/passed 89/89, failed/skipped/refused zero. This includes 88 named header/state/status cases and a 4,096-assertion (1,024 masks × 4 tool classes) finite trusted-gate matrix. `wire-admission-cases.json` records equivalent neutral synthetic inputs and expected classifications for companion language work. These are native policy tests—not HTTP request/response exchanges over the network, installed server, credential tests, or a proof of universal correctness.

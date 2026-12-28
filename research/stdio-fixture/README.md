# Blood stdio fixture: research only

This standalone package is a native Blood implementation of a deliberately restricted MCP 2025-11-25 JSON-RPC newline-delimited profile. Only `fixture.status` and `fixture.health` are advertised; both return fixed synthetic literals. This package has **Stdio only** capability and does not connect to any network, read credentials, authenticate a peer, invoke a device, authorize production requests or establish PQC service-plane evidence. The existing typed admission library remains separate: this untrusted local subprocess does not fabricate its authentication facts.

Run in an isolated disposable Linux x86-64 workspace with the verified Blood v0.0.23 archive (SHA256 `22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a`) and Clang 19.1.7 (or tested Clang 16+), no production secrets/data/device network.

```sh
blood check --all-errors
blood lint
blood test main.blood --engine native
blood build --dev -o fixture-server
python3 stdio_conformance.py "$PWD/fixture-server"
python3 interactive_edges.py "$PWD/fixture-server"
```

Wire constraints: 65,536 bytes/line inclusive before LF, bounded 16-level JSON parse and 32 object/array members, duplicate decoded object key rejection, string IDs 1–64 printable ASCII bytes or exact i64 integers, no null/floating IDs, canonical same-session replay rejection, maximum 256 distinct IDs then explicit error and close. Unknown notifications have no response. Only valid initialized notification transitions the session; call and list require phase 2. Partial EOF is never dispatched. This is a local synthetic research profile, not full MCP certification. Because the fixture tests intentionally send malformed input, the tests exercise defensive behavior beyond compliant client usage. UTF-8 bytes are validated before the native standard-library parser; its RFC8259 surrogate-decoding policy is not claimed to be a general strict Unicode conformance guarantee.

Actual isolated verification: Blood 0.0.23 (#304e45c1, store vintage #ce5d0f30), independently hash-verified compiler binary; locally extracted Debian-signed Clang 19.1.7 without system installation; native tests 4/4; check OK; lint 0; standalone Linux x86-64 ELF built; common harness 18 response checks and 2 silent notifications; separate interactive harness 277 assertions including 256 bounded ID responses. No production service or real transport beyond stdio pipes.

# homelab-mcp-blood

**Research prototype — not an installable or deployed MCP server.** This project explores a native Blood admission and security core for local-first homelab integrations. The production aim is a standalone, offline-capable MCP server with provider-bound identity, read-only adapters first, and explicit authorization for future writes.

## Repository layout and maturity

The current default branch is the project entry point. The implementation is under development on [`prototype-blood-mcp-admission-v1`](https://github.com/LordGnomish/homelab-mcp-blood/tree/prototype-blood-mcp-admission-v1); the evidence discussed here is tied to [commit `def233f7`](https://github.com/LordGnomish/homelab-mcp-blood/commit/def233f79ad717692924c22cb03a19b651feeec5), not necessarily to the moving branch tip.

| Layer | Current evidence |
| --- | --- |
| Typed admission | Native source, finite synthetic fixture tests; authenticated, schema-valid, initialized, non-replayed, read-only requests for fictional tool IDs 1–2 only |
| Service-plane PQC gate | Native policy checks caller-established TLS 1.3, hybrid key agreement, identity/binding/freshness; not a cryptography implementation |
| Hybrid mTLS | Separate OpenSSL provider fixture with synthetic certificates; no binding to live native MCP transport |
| JSON-RPC/stdio/HTTP | Not implemented as a server on the audited revision |
| Device adapters / production | Not implemented / no deployment or release claim |

Architecture and contracts: [admission model](https://github.com/LordGnomish/homelab-mcp-blood/blob/def233f79ad717692924c22cb03a19b651feeec5/docs/admission-v1.md), [PQC service-plane model](https://github.com/LordGnomish/homelab-mcp-blood/blob/def233f79ad717692924c22cb03a19b651feeec5/docs/pqc-admission-v1.md). Language parity: [homelab-mcp-rattle](https://github.com/LordGnomish/homelab-mcp-rattle).

**Trust boundary:** a future transport authenticates a peer and derives schema, session, replay and tool facts. The policy core consumes trusted facts, never client-supplied booleans. A separate bounded dispatcher may return fixed synthetic read results first. Device integration must remain outside the research fixture. Hybrid key agreement does not imply post-quantum signatures, and a passing provider test does not imply a deployed PQC service.

## Reproduce the research

There is no production installation command. Research only: use a disposable Linux x86-64 workspace without production data, credentials, or device-network access.

```sh
git clone https://github.com/LordGnomish/homelab-mcp-blood.git
cd homelab-mcp-blood
git checkout --detach def233f79ad717692924c22cb03a19b651feeec5
```

The [native CI run](https://github.com/LordGnomish/homelab-mcp-blood/actions/runs/52081169441) used the Linux x86-64 Blood v0.0.23 archive from its [upstream release](https://github.com/anomalyco/blood/releases/tag/v0.0.23), with a verified archive SHA-256 of `22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a`. Verify this exact compiler archive before extracting to a disposable directory; do not run unverified binaries. From the repository directory, using that verified Blood executable:

```sh
blood test main.blood --engine native
cat expected-native-tests.txt
```

The audited application run reported 97 picked/executed/passed, 0 failed/skipped/refused; the compiler-smoke job also passed. See the [native source](https://github.com/LordGnomish/homelab-mcp-blood/blob/def233f79ad717692924c22cb03a19b651feeec5/main.blood) and [test-count gate](https://github.com/LordGnomish/homelab-mcp-blood/blob/def233f79ad717692924c22cb03a19b651feeec5/expected-native-tests.txt). Hosted [PQC provider result](https://github.com/LordGnomish/homelab-mcp-blood/actions/runs/52081169475) is separate evidence. Native test success does not prove a JSON-RPC transport exists.

The [PQC fixture](https://github.com/LordGnomish/homelab-mcp-blood/blob/def233f79ad717692924c22cb03a19b651feeec5/research/pqc_tls/test_pqc.sh) requires OpenSSL 3.5+ with development headers, pkg-config and a C compiler:

```sh
bash research/pqc_tls/test_pqc.sh
```

This creates temporary synthetic certificates and uses memory BIOs, not an external device. Prefer distribution-signed packages; no testing on home network or production systems.

## Acceptance gates before a release

- Compile native executables and run shared subprocess JSON-RPC tests against actual stdin/stdout: initialization, ping, exact synthetic read registry, valid calls, unknown/write denials, malformed data, replay and bounded request size. No connection to real devices.
- Implement Streamable HTTP separately, with admission facts derived from authenticated connection/session state, origin protection, request limits, and negative tests of actual provider-binding. Enforce one read-only route with no write path before widening scope.
- Publish CI evidence for exact commit + toolchain + executable/artifact hash, discovery/execution/pass counts, parity against the companion implementation, SBOM, and independent source review. GitHub-hosted CI for public repositories; never expose production home data or networks to public runners.
- Provide reproducible packaging, a least-privilege deployment guide, rollback and offline recovery tests; require an isolated read-only pilot and explicit operator approval before live production changes.

Contributions should use synthetic fixtures only. Do not commit household identifiers, floorplans, host addresses, passwords, device tokens, private keys or real telemetry. Changes to tool schemas/admission contracts require matching tests in both native implementations. Keep actual CI evidence separate from expected tests; do not treat a successful compile or merge as a deployed service.

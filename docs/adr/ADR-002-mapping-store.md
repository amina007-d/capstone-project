# ADR-002. Where the mapping lives: on the gateway, behind a store interface, 15-minute expiry

**Status:** Accepted. **Owner:** Dossan Amina.
**Linked requirements:** FR-3.3, FR-4.1, FR-4.2, NFR-2, BR-1, BR-3. **Risks:** R10, R11.

## Context
Restoring an answer needs the mapping placeholder → original value. Whoever holds the mapping holds
the personal data. It must be deletable on time (BR-3) and never reach disk or logs (NFR-2).

## Alternatives
1. **Gateway store keyed by a random session_id** (in memory now, Redis later); the client keeps
   only the session_id.
2. **Stateless gateway; the extension keeps the mapping** in browser memory and restores locally.
3. **Stateless gateway; encrypted mapping returned to the client** (server key), sent back on /restore.

## Criteria
Original values outside the server (BR-1); guaranteed deletion (BR-3, NFR-2); restore latency
≤ 0.1 s (NFR-1); works with several workers or restarts (R11); effort.

| | 1 Gateway store | 2 Extension keeps mapping | 3 Encrypted token |
|---|---|---|---|
| Values outside server | no | yes, in browser memory | ciphertext only |
| Deletion guaranteed | yes, TTL on server | depends on the browser | no: token can be replayed until expiry check |
| Restore latency | one local call | none | one call |
| Restart / workers | needs Redis (B-13) | not affected | not affected |
| Effort | done (in memory) | +6 h in extension | +8 h, key management |

## Decision
Option 1. `MappingStore` has two methods, `put(mapping) → session_id` and `get(session_id)`.
`InMemoryStore` (done) is used in the MVP with one worker; `RedisStore` (B-13) keeps values
encrypted with AES-GCM, key from an environment variable, Redis without disk persistence, `EXPIRE 900`.

## Trade-offs
+ Values stay on one server and are deleted after 15 minutes; one place to secure and test.
− The session_id is a bearer secret: anyone who has it can restore the values. It is 128-bit
  random, sent only over HTTPS inside the network and kept in the extension's service worker,
  never in the ChatGPT page.
− The gateway is stateful; in-memory mode loses mappings on restart (R11).

## Consequences
* One uvicorn worker until B-13; AT-15 is repeated with Redis.
* After 15 minutes the answer is shown with placeholders (BR-3), and the panel says why.

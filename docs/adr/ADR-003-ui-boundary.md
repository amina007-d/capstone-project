# ADR-003. Original text is typed and read only in the extension's panel, not in the ChatGPT page

**Status:** Accepted by the team, 25 Dec 2026; to be confirmed with the supervisor at the design review. **Owner:** Abzhamal Nazerke.
**Linked requirements:** FR-5.1, FR-5.2, FR-5.4, FR-4.1, BR-1, NFR-5. **Risks:** R2, R14.

## Context
The October design intercepted the prompt in ChatGPT's own input box and wrote the restored
answer back into the ChatGPT page. But the input box and the page belong to chatgpt.com: its
scripts can read what is typed there before Send (for example to save drafts) and can read
restored values written into its page. We cannot verify what the page does with this text, so
the design must not depend on it. This breaks BR-1 even when the network request is masked.

## Alternatives
1. **Intercept ChatGPT's input box and restore in its page** (October design).
2. **Extension panel** (Chrome side panel, extension origin): the user writes and reviews there;
   the adapter puts only the masked text into ChatGPT and shows the restored answer in the panel.
3. **Separate gateway web page**: the user writes there, copies the masked text to ChatGPT by hand
   and pastes the answer back.

## Criteria
Original values never enter chatgpt.com (BR-1); number of page selectors that can break (R2);
user effort (NFR-5); effort to build.

| | 1 Intercept page | 2 Extension panel | 3 Separate page |
|---|---|---|---|
| Values reach chatgpt.com scripts | yes, before masking and after restore | no | no |
| Page selectors needed | input, send, every answer node, streaming | input, send, last answer | none |
| User effort | lowest | one extra panel | copy and paste twice |
| Effort | 18 + 16 + 14 h | about the same | lower, poorer usability |

## Decision
Option 2. The panel holds the original text, the detections and the restored answer; the
ChatGPT page only ever contains placeholders. Option 3 stays the fallback if ChatGPT blocks the
adapter (R2 contingency, already in the risk register).

## Trade-offs
+ No original value is exposed to chatgpt.com scripts; fewer selectors to maintain.
− The ChatGPT history shows placeholders; the restored answer is visible only in the panel
  while the mapping lives (15 min).
− A user can still type directly into ChatGPT (R14); the adapter shows a notice on the input box,
  and an organizational policy is needed.

## Consequences
* FR-5.1 is reworded and AT-12 gets a check that no original value appears in the ChatGPT DOM or
  in requests to chatgpt.com (Playwright DOM search and network log).
* B-07…B-09 keep their estimates; their descriptions change (compose panel instead of interception).
* `/anonymize` gets optional `include` and `exclude` lists for the review edits (FR-5.3, B-08).

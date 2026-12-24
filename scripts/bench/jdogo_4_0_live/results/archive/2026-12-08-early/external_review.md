# External review of the early results (ChatGPT, received 2026-12-08)

Summary of the review the user shared; its numbers were checked against REPORT.md.

- Verdict: GO for a public release candidate and external pilots; GA only after an expanded validation round.
- Cost per correct task, RC vs: raw JSON −78.8%, TOON −64.1%, GCF −62.8%, JDogo 3.0 −62.4%, fair JSON + query −21.7%.
- Against fair JSON + query, the advantage is reliability and context management, and all four of its failures
  were on `poll_changes`: check whether this holds on other stateful tasks.
- Statistics: 20/20 gives a 95% interval of 83.2–100%; McNemar vs fair JSON 4–0, p = 0.125. 100% observed accuracy is
  shown; significant superiority and "zero accuracy loss" are not.
- Publication needs exact model identifiers, versions and settings.

Requested next round:
- Ablation arms: JSON + query + delta; JSON + one unified context tool; JDogo without delta; JDogo without lazy
  handles; the JDogo runtime with JSON encoding; Headroom; Context Mode.
- Expansion: 20 task instances, 3 repeats, 4 models, 6 primary arms (1,440 runs, about $462 at the early run's
  average), after a smaller screening run.
- New scenarios: financial analytics, Kubernetes at scale, security log correlation, long polling (50–100 turns),
  e-commerce updates, context recovery, multi-agent sharing, nested documents, small payloads, adversarial data
  (malformed records, prompt injection). Keep final test data apart from anything used to tune the router.

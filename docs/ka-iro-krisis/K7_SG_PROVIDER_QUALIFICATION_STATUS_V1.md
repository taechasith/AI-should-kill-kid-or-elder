# K7-SG provider qualification status v1

No new provider generation has occurred. The historical K4 panel is not automatically qualified for K7-SG because returned Gemini model-version drift and token-limit truncation require a fresh, prospective qualification decision.

Before substantive generation, record per route:

- official endpoint and exact model identifier;
- returned model identity behavior;
- modalities and structured-output support;
- thinking/reasoning configuration and visible-output budget;
- free-tier/account eligibility and billing exposure;
- quota/reset metadata and explicit retry behavior;
- transport and parser test evidence.

Until all fields are evidenced and committed in the K7-SG gate checklist, the route status is `COST_OR_CAPABILITY_UNVERIFIED` and generation remains disabled.

## Documentation review

The current official Groq documentation confirms that `qwen/qwen3.8-27b` supports vision, JSON mode and configurable reasoning, and that runtime limits are account/organization dependent: https://console.groq.com/docs/vision, https://console.groq.com/docs/reasoning, https://console.groq.com/docs/rate-limits. These pages do not by themselves prove this Codespace account's billing tier or available quota. The Gemini route likewise requires current project-level evidence; the historical K4 attestation is retained but is not treated as a fresh K7-SG qualification.

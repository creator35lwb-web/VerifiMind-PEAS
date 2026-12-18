# Current Production Status

> **Document boundary — pointer page.** This page names where the current facts live and records only what changes rarely. It deliberately does not copy build IDs, revisions or smoke totals, because a copied number goes stale with the next deploy. If anything here disagrees with a live source, the live source wins; preserve the discrepancy and open a bounded truth correction.

**Last reviewed:** 2026-12-18

**Production hostname:** [https://verifimind.ysenseai.org](https://verifimind.ysenseai.org)

## Where the current facts live

Use these in order, and preserve any disagreement between them:

1. **[Live `/health`](https://verifimind.ysenseai.org/health)** — the running version, protocol, tool counts, hosted routes, failover state and service health, read at the moment you open it.
2. **[`SERVER_STATUS.md`](https://github.com/creator35lwb-web/VerifiMind-PEAS/blob/main/SERVER_STATUS.md)** — the dated operational snapshot: the exact merge, Cloud Build, image digest, serving revision, rollback target and post-deploy verification for the current deployment, plus the deployment history.
3. **[`CHANGELOG.md`](https://github.com/creator35lwb-web/VerifiMind-PEAS/blob/main/CHANGELOG.md)** and **[GitHub Releases](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases)** — what each version changed, and the immutable release targets.
4. **[Live `/setup`](https://verifimind.ysenseai.org/setup)** — client-facing setup and tool availability.
5. **[Public Statements](Public-Statements)** — durable disclosures and their remaining risks.

## At the last review (2026-12-18)

These were checked against the live service on the review date. Treat them as a dated reading, not a guarantee.

| Field | Value at review |
|---|---|
| Production version | **0.5.72** ("BYOK Catalogue Refresh", deployed 17 December 2026 UTC from [PR #421](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/421)); [Release v0.5.72](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.72). The advisory BYOK model list drops five model names that their providers are retiring or redirecting, and five providers were re-verified on 17 December 2026. No hosted routing, default-model, policy or dependency change. Privacy Policy v2.8 and Terms v2.7 are unchanged: they state how the hosted providers use what you send, and that BYOK applies stage by stage. `/health` also reports the serving revision name |
| MCP transport endpoint | `https://verifimind.ysenseai.org/mcp/` (Streamable HTTP, stateless) |
| MCP protocol | **2026-07-28**; older handshake eras up to 2025-11-25 are still accepted |
| MCP Registry package | **3.49.0** |
| Tool inventory | **13 defined / 8 active / 5 temporarily unavailable** |
| Runtime failover | **false** |
| Authentication | An OAuth 2.1 layer is deployed **dark**: off by default, and every active tool works anonymously |

`runtime failover: false` reports the deployed configuration. It does not mean failure handling is absent: an incomplete run keeps the stages that succeeded and is marked incomplete (see below). It does mean documentation must not claim that automatic runtime provider failover is enabled.

## Default Trinity routes

| Seat | Provider | Model |
|---|---|---|
| X | Gemini | `gemini-3.5-flash-lite` |
| Z | Groq | `openai/gpt-oss-120b` |
| CS | Groq | `openai/gpt-oss-120b` |

These are the hosted defaults at the last review; `/health` reports the current ones. BYOK can select a supported request-scoped provider. Two seats using the same provider and model weakens failure-domain diversity, and must not be described as three-provider independence.

## Tool availability

### Active: 8

Trinity:

- `consult_agent_x`
- `consult_agent_z`
- `consult_agent_cs`
- `run_full_trinity`

Built-in template reads:

- `list_prompt_templates`
- `get_prompt_template`
- `export_prompt_template`
- `get_template_statistics`

### Temporarily unavailable: 5

Custom-template writes and imports:

- `register_custom_template`
- `import_template_from_url`

Contained coordination tools:

- `coordination_handoff_create`
- `coordination_handoff_read`
- `coordination_team_status`

The defined tool count includes unavailable tools, so clients receive an explicit status instead of a silently changing schema. A call to an unavailable tool is refused and stores nothing.

## How an incomplete run is reported

When a Trinity stage does not complete, the result:

- keeps the stages that succeeded and withholds the failed stage's reasoning;
- marks the run incomplete and withholds the overall score and aggregate confidence;
- caps the recommendation at `revise` (or `reject` when a real ethics stage found a red line), and requires human review;
- shows **"Score unavailable"** in the plain-language founder summary (since 1 December 2026; earlier responses showed an internal 4.0 cap there); and
- is not written to shared history.

This describes failure reporting. It does not prove every provider failure mode, permanent availability, model independence, legal compliance or general decision-quality improvement.

## Trust and disclosure state

| Matter | State |
|---|---|
| [Public Statement 001](Statement-001-Trinity-Integrity) | **Live / current** |
| `VM-IR-2026-07-28-COORD-01` | **CONTAINED, NOT CLOSED** |
| Coordination tools | Unavailable, pending owner-scoped authorization and a separate restoration approval |
| Custom-template registration and import | Unavailable, pending owner-scoped storage and URL-fetch protections |

Containment does not establish that no unauthorized access occurred, and does not settle any separate legal-notification question. See [Trust and Safety](Trust-and-Safety) and [Public Statements](Public-Statements).

## Update rule

Update this page only when a rarely changing fact changes: the production **version**, the protocol era, tool availability, the default routes, the failover state, the authentication state, or an incident's status. Record the review date and link the evidence. Never copy build IDs, revisions or smoke totals here; they belong in `SERVER_STATUS.md`.

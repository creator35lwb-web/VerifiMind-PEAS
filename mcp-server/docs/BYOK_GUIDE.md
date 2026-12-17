# BYOK (Bring Your Own Key) Guide — v0.4.5+

Use your own LLM API keys for any or all agents, or use the server's free defaults.
Keys are **ephemeral** — used per-tool-call, never stored, never logged.

---

## Step 1: Connect (Required — Clears Schema Cache)

MCP clients cache tool schemas. You must reconnect to see the BYOK parameters:

```bash
# Remove stale connection
claude mcp remove verifimind-gcp -s user

# Re-add with fresh connection
claude mcp add -s user verifimind-gcp -- npx -y mcp-remote https://verifimind.ysenseai.org/mcp/

# IMPORTANT: Start a NEW Claude Code session after reconnecting
```

---

## ⚠️ Important: Where to Enter Your API Key

**DO NOT paste your API key into the Claude.ai web chat window.**

Since Opus 4.7, Claude's safety classifier actively detects and blocks API keys,
secrets, and credentials typed in conversation text — this is an Anthropic privacy
protection at the conversation layer.

**BYOK only works through the MCP tool parameter in Claude Code.** The key travels
as a JSON tool argument to the VerifiMind server — a completely separate code path
that the conversation-layer classifier does not scan.

| Surface | How to use BYOK | Works? |
|---------|-----------------|:------:|
| **Claude Code (CLI)** | Pass `api_key` as tool argument | ✅ Correct |
| **Claude.ai web chat** | Do NOT type key in chat window | ❌ Blocked |

**In Claude Code, use it like this:**

```
run_full_trinity(
  query="Your validation question",
  api_key="gsk_..."   ← goes as tool argument, not chat text
)
```

---

## Step 2: Use BYOK

### Single Agent

In `consult_agent_x`, `consult_agent_z`, or `consult_agent_cs`:

```
api_key: "gsk_..."          # Your key — auto-detected as Groq from gsk_ prefix
llm_provider: "groq"        # Optional — auto-detected if omitted
```

### Full Trinity — Global Key (All Agents)

In `run_full_trinity`:

```
api_key: "gsk_..."          # All agents (X, Z, CS) use your Groq key
```

### Full Trinity — Per-Agent Override

```
x_api_key: "gsk_..."        # X uses your Groq key
z_api_key: "sk-ant-..."     # Z uses your Anthropic key
# cs_api_key omitted        # CS uses server default (free Groq)
```

---

## Auto-Detection (Key Prefix → Provider)

| Key Prefix | Provider Auto-Detected |
|-----------|------------------------|
| `sk-ant-` | Anthropic (Claude) |
| `gsk_`    | Groq (gpt-oss-120b) |
| `sk-`     | OpenAI (GPT) |
| `AIza`    | Gemini |
| `csk_`    | Cerebras |

> **Note:** `sk-ant-` is checked before `sk-` to prevent Anthropic keys being misrouted to OpenAI.

---

## Response Fields

Every BYOK response includes:

| Field | Type | Description |
|-------|------|-------------|
| `_byok` | bool | `true` if your key was used for this call |
| `_provider_used` | string | Model that served this agent (e.g. `groq/openai/gpt-oss-120b`) |
| `_byok_agents` | dict | *(Trinity only)* Per-agent BYOK status: `{X: true, Z: false, CS: false}` |
| `_providers_used` | dict | *(Trinity only)* Per-agent model name |
| `_session_id` | string | *(Trinity only)* 8-char unique run ID for log correlation |

---

## Free Providers (No Key Needed)

The server runs on free-tier APIs by default — no key required:

| Provider | Free Tier | Sign Up |
|----------|-----------|---------|
| **Groq** | ✅ Free (rate limited) | [console.groq.com](https://console.groq.com) |
| **Gemini** | ✅ Free (rate limited) | [aistudio.google.com](https://aistudio.google.com) |
| **Cerebras** | ✅ Free tier (limits vary by account) | [cloud.cerebras.ai](https://cloud.cerebras.ai) |

---

## Supported Providers (BYOK)

| `llm_provider` value | Model Used | Notes |
|----------------------|------------|-------|
| `groq` | `openai/gpt-oss-120b` | Open-source flagship, free tier (v0.5.49; also `qwen/qwen3.8-27b` fast) |
| `anthropic` | `claude-sonnet-4-6` | High quality, paid |
| `openai` | `gpt-5.5` | Paid (v0.5.47 currency) |
| `gemini` | `gemini-3.5-flash-lite` | Free tier available (v0.5.51 currency) |
| `cerebras` | `gpt-oss-120b` | Free tier available (limits vary by account) |
| `mistral` | `mistral-medium-3.5` | Paid — EU-sovereignty lane (v0.5.53 currency) |
| `mock` | `mock/test-model` | Testing only (no real inference) |

---

## Troubleshooting

**"No `api_key` parameter in tool schema"**
→ Your MCP client has a stale cache. Follow Step 1 above to reconnect.

**`error_code: BYOK_AUTH_FAILED`**
→ Your key is invalid or expired. Check the key matches the provider (e.g. `gsk_` = Groq).

**`error_code: PROVIDER_TIMEOUT`**
→ The LLM provider timed out. Try again, or switch to `llm_provider: "groq"` for lower latency.

**BYOK result looks identical to non-BYOK**
→ Check `_byok: true` in the response. If `false`, the key was not accepted (possibly empty string).

---

## Model Freshness

We check each provider's live model list and its deprecation page at least every
90 days. If a check gets older than that,
[`/health`](https://verifimind.ysenseai.org/health) shows `review_required`.
Last check: 17 December 2026.

| Provider | Default | What the provider says |
|----------|---------|------------------------|
| Groq | `openai/gpt-oss-120b` | [No retirement announced](https://console.groq.com/docs/deprecations). We last checked the live model list on 4 November 2026. |
| Gemini | `gemini-3.5-flash-lite` | [No shutdown date announced](https://ai.google.dev/gemini-api/docs/deprecations) |
| Anthropic | `claude-sonnet-4-6` | [Active, with no retirement before 17 February 2027](https://platform.claude.com/docs/en/about-claude/model-deprecations) |
| OpenAI | `gpt-5.5` | [No shutdown announced](https://developers.openai.com/api/docs/deprecations) |
| Cerebras | `gpt-oss-120b` | [No retirement announced](https://inference-docs.cerebras.ai/support/deprecation) |
| Mistral | `mistral-medium-3.5` | [Deprecated; retires on 30 April 2027](https://docs.mistral.ai/getting-started/models/models_overview/). We will change this default before then. |

To use a different model, name it after the provider, for example
`llm_provider: "openai/gpt-5.4"`. The provider decides whether your key can use it.

We no longer suggest these models:

| Model | What happens if you ask for it |
|-------|--------------------------------|
| `gpt-4.1`, `gpt-4.1-mini` | OpenAI shuts them down on 14 January 2027 |
| `gemini-2.5-flash` | Google answers with `gemini-3.5-flash-lite` |
| `gemini-3.5-flash` | Google answers with `gemini-3.6-flash` |
| `mistral-medium-3` | Mistral answers with `mistral-medium-3.5` |

If you hit `model_not_found` errors, check our
[changelog](https://verifimind.ysenseai.org/changelog) for the latest default models.

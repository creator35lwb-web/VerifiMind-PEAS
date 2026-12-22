"""
HTTP Server Entry Point for VerifiMind MCP Server
Designed for GCP Cloud Run deployment with HTTP transport
Properly handles FastMCP lifespan context for session management

v0.5.1 Features (Sentinel — Genesis Master Prompt v4.1):
- Z-Protocol v1.1: 21 regulatory frameworks across 4 jurisdictional tiers (International, EU/EEA, US, ASEAN)
- Z Guardian enhanced: jurisdiction detection, content marking validation, multi-agent governance, compliance timeline
- Z Guardian scoring: 5-dimension weighted framework (Ethical 25%, Regulatory 25%, Transparency 20%, Data 15%, Multi-Agent 15%)
- Z Guardian 6th red line veto: undisclosed AI-generated content in regulated contexts
- CS Agent v1.1: 6-stage, 12-dimension security verification (expanded from 4-stage, 6-dimension)
- CS Agent Stage 2: OWASP Agentic Top 10 (ASI01-ASI10) full mapping
- CS Agent Stage 5: Reasoning-Layer Audit (tool poisoning, shadowing, rugpull)
- CS Agent Stage 3: prove/disprove methodology with per-finding confidence scores
- CS Agent Socratic Framework: 5 minimum questions across 4 categories
- X Agent: 7th analysis dimension — competitive positioning vs LangChain/CrewAI/AutoGen

Carried forward from v0.4.1/v0.5.0:
- Markdown-first report generation (Accept: text/markdown)
- Unified Prompt Templates (6 new MCP tools)
- Input sanitization for prompt injection protection
- CORS middleware for browser-based MCP clients
- Rate limiting for EDoS protection (Economic Denial of Sustainability)
- Health check endpoint with rate limit stats
- MCP configuration endpoint
- Streamable HTTP transport for MCP protocol
- Per-agent provider routing (construction-time fallback; no runtime failover yet)
"""
import logging
import os
import time
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
from fastapi.responses import JSONResponse
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.middleware.cors import CORSMiddleware
from verifimind_mcp.server import create_http_server
from verifimind_mcp.middleware import RateLimitMiddleware, get_rate_limit_stats, check_tier, IPBlocklistMiddleware
from verifimind_mcp.middleware.mcp_auth_boundary import McpAuthBoundary
from verifimind_mcp.oauth.config import EnvironmentMisconfigured
from verifimind_mcp.oauth.stores import StoreUnavailable
from verifimind_mcp.registration import RegistrationStoreUnavailable
from verifimind_mcp.oauth.endpoints import (
    authorization_server_metadata_handler,
    oauth_authorize_get_handler,
    oauth_authorize_post_handler,
    oauth_pat_handler,
    oauth_register_handler,
    oauth_revoke_handler,
    oauth_token_handler,
    protected_resource_metadata_handler,
)
from verifimind_mcp.registration import (
    EarlyAdopterRegistration,
    FeedbackRequest,
    SlotCapReachedError,
    register_early_adopter,
    firestore_health,
)
from verifimind_mcp.registration import (
    get_ea_status,
    submit_feedback,
    process_optout,
    build_optout_unavailable_response,
    UserRegistrationRequest,
    register_user,
)
from verifimind_mcp.contract import (
    get_public_contract,
    free_tier_models_display,
)
from verifimind_mcp.policies import (
    PRIVACY_POLICY,
    PRIVACY_POLICY_VERSION,
    TERMS_AND_CONDITIONS,
    TERMS_VERSION,
)
from verifimind_mcp.policies.privacy_policy import PRIVACY_POLICY_EFFECTIVE_DATE
from verifimind_mcp.policies.terms import TERMS_EFFECTIVE_DATE
from verifimind_mcp.pages import get_register_page, get_optout_page, get_privacy_page, get_terms_page, get_research_page, get_library_page, get_dashboard_page, get_paradox_page, get_cowork_page, get_evaluation_roadmap_page
from verifimind_mcp.utils.trinity_history import read_trinity_history
from verifimind_mcp.security_containment import LEGACY_UUID_INCIDENT_REFERENCE
from verifimind_mcp.middleware.tool_invocation import INSTRUMENTED_TOOL_NAMES
from verifimind_mcp.llm.provider import PROVIDER_CONFIGS, PROVIDER_DEFAULT_GEMINI_MODEL
from verifimind_mcp.availability import (
    COORDINATION_MAINTENANCE_PREFIX,
    CUSTOM_TEMPLATE_MAINTENANCE_PREFIX,
    DEFINED_TOOL_COUNT,
    get_tool_availability,
)

COORDINATION_MAINTENANCE_USE_FOR = (
    "Temporarily unavailable; keep handoff state in your own repository"
)


def _tool_availability() -> dict:
    """Canonical current availability projected onto every public surface."""
    return get_tool_availability()

# v0.5.51 (D-85-2): display copy for the free-tier Gemini default is projected
# from the runtime constant - a model migration updates every surface at once.
GEMINI_DEFAULT_DISPLAY = f"Gemini ({PROVIDER_DEFAULT_GEMINI_MODEL})"
from verifimind_mcp.registration import _get_firestore

# Create MCP server instance
mcp_server = create_http_server()

# Get ASGI app from FastMCP - use path='/' so the route is at root of mounted app
# When mounted at /mcp, requests to /mcp will go to / in the app
#
# Mounted STATELESS. With the sessionful default, an `initialize` on one Cloud Run
# instance mints a session id that a follow-up request landing on a different instance
# cannot resolve: measured as four HTTP 404s (tools/list, resources/list, resources/read,
# tools/call) across two independently mounted apps, and the likely cause of the
# same-shape `POST /mcp` 404s in production telemetry (T S173). With stateless_http=True
# the same probe returns four 200s, because each request carries its own context.
#
# Scope of this flag, measured rather than assumed:
#   - the legacy leg (<=2025-11-25) NEEDS it to survive an instance switch;
#   - the 2026-07-28 era is sessionless either way and is unaffected by it;
#   - no server-initiated session feature is used anywhere in this codebase - no
#     elicitation, sampling, notifications, roots or progress - so the flag costs no
#     capability that is actually in use. The one session-dependent path,
#     `ctx.session_config` in config_helper, already yields None over HTTP and carries a
#     separate disposition; per-call BYOK arguments are unaffected.
mcp_app = mcp_server.http_app(path='/', transport='streamable-http', stateless_http=True)

# Server version
SERVER_VERSION = "0.5.73"

# MCP protocol version the server speaks (v0.5.49, AY/AZ ask from the MCP RC
# assessment) — surfaced in /health so clients can check compatibility pre-connect.
try:
    from mcp.types import LATEST_PROTOCOL_VERSION as MCP_PROTOCOL_VERSION
except ImportError:  # never let a health field break the server
    MCP_PROTOCOL_VERSION = "unknown"

# MCP endpoint constants — single source of truth for URL/path strings used in
# JSON responses, quickstart commands, and HTML setup pages. Extracted in v0.5.32
# to remove SonarCloud duplicate-literal smells in http_server.py (5–6× duplicates).
MCP_ENDPOINT_PATH = "/mcp/"
MCP_SERVER_URL = "https://verifimind.ysenseai.org/mcp/"
MCP_REMOTE_QUICKSTART = (
    "claude mcp add -s user verifimind -- npx -y mcp-remote "
    "https://verifimind.ysenseai.org/mcp/"
)

# Endpoint path constants — single source of truth (SonarCloud P2: dup-literal extraction).
# Extracted in v0.5.39 from 16 occurrences across response payloads, route definitions,
# JSON dict values, and HTML template strings.
HEALTH_PATH = "/health"
SETUP_PATH = "/setup"
MCP_CONFIG_PATH = "/.well-known/mcp-config"

# Content-Type constants
CT_JSON = "application/json"
CT_PNG = "image/png"

# Common error-message constants
ERR_INVALID_JSON = "Invalid JSON body"
ERR_VALIDATION = "Validation error"

# Track server start time for uptime reporting (v0.5.0 health v2)
_SERVER_START_TIME = time.time()
_SERVER_START_ISO = datetime.now(timezone.utc).isoformat()

# Custom route handlers
def _get_inference_mode() -> str:
    """Detect actual runtime inference mode: live / degraded / mock.
    Surfaces the 9-day mock-mode blindspot — env var wipe is now immediately visible."""
    primary = os.getenv("LLM_PROVIDER", "mock")
    if primary == "mock":
        return "mock"
    config = PROVIDER_CONFIGS.get(primary, {})
    api_key_env = config.get("api_key_env")
    if api_key_env and os.getenv(api_key_env):
        return "live"
    # Primary key missing — check if a free-tier fallback is available
    for fallback in ["groq", "cerebras"]:
        cfg = PROVIDER_CONFIGS.get(fallback, {})
        key_env = cfg.get("api_key_env")
        if key_env and os.getenv(key_env):
            return "degraded"
    return "mock"


def _hosted_routing_display() -> dict:
    """Per-agent hosted routing, generated from the truth contract (D-85-2)."""
    routing = get_public_contract()["free_tier_routing"]
    display = {
        f"agent_{aid.lower()}": f"{r['model']} ({r['provider']}, developer key - FREE; construction fallback: {r['construction_fallback']})"
        for aid, r in routing.items()
    }
    display["default"] = "Mock provider (no API key needed)"
    return display


async def health_handler(request):
    """Health check endpoint — v2 with uptime and session tracing (v0.5.0)."""
    rate_stats = get_rate_limit_stats()
    uptime_seconds = int(time.time() - _SERVER_START_TIME)
    contract = get_public_contract()

    payload = {
        "status": "healthy",
        "server": "verifimind-genesis",
        "version": SERVER_VERSION,
        # v0.5.69 (A-3): the Cloud Run revision (reserved K_REVISION), so a
        # deploy that keeps the version string is still identifiable. Null
        # outside Cloud Run.
        "revision": os.getenv("K_REVISION", "").strip() or None,
        "health_version": 2,
        "inference_mode": _get_inference_mode(),
        "firestore": firestore_health(),
        # v0.5.51 (D-85-2): the canonical routing truth, projected — external
        # surfaces should read THIS instead of hand-maintaining model copy.
        "free_tier_routing": contract["free_tier_routing"],
        "byok_model_catalog": contract["byok_model_catalog"],
        # v0.5.54 (T S88 D-88-1): construction fallback ≠ request-time
        # failover; this stays false until WP-B ships with failure evidence.
        "runtime_failover_enabled": contract["runtime_failover_enabled"],
        "fallback_semantics": contract["fallback_semantics"],
        "transport": "streamable-http",
        "protocol_version": MCP_PROTOCOL_VERSION,
        "uptime_seconds": uptime_seconds,
        "server_started": _SERVER_START_ISO,
        "endpoints": {
            "mcp": MCP_ENDPOINT_PATH,
            "config": MCP_CONFIG_PATH,
            "health": HEALTH_PATH,
            "setup": SETUP_PATH,
            "changelog": "/changelog"
        },
        "resources": 4,
        "tools": DEFINED_TOOL_COUNT,
        "tool_availability": _tool_availability(),
        "features": {
            "construction_fallback": True,
            "runtime_failover": contract["runtime_failover_enabled"],
            "per_agent_providers": True,
            "multi_model_routing": True,
            "quality_markers": True,
            "rate_limiting": True,
            "free_tier_default": True,
            "input_sanitization": True,
            "byok_live": True,
            "session_id_tracing": True,
        },
        "rate_limits": {
            "per_ip": f"{rate_stats['ip_limit']} req/{rate_stats['window_seconds']}s",
            "global": f"{rate_stats['global_limit']} req/{rate_stats['window_seconds']}s",
            "current_load": f"{rate_stats['global_requests_in_window']}/{rate_stats['global_limit']}"
        },
        "quick_start": f"Run: {MCP_REMOTE_QUICKSTART}"
    }
    # WP-B (D-88-5 + B-90-7): evidence + aggregate circuit state, served ONLY
    # when the runtime flag is on — and the flag itself FAILS CLOSED unless
    # the evidence tuple (tested-at timestamp + build identity) validates, so
    # this block can never advertise enablement with "unset" evidence. The
    # tuple is stamped by the same env update that flips the flag.
    if contract["runtime_failover_enabled"]:
        from verifimind_mcp.llm.failover import (
            ADMISSION_SCOPE, circuit_snapshot, evidence_state,
        )
        evidence = evidence_state()
        payload["failover"] = {
            "failover_contract_tested_at": evidence["tested_at"],
            "build": evidence["build"],
            "circuit": circuit_snapshot(),
            "admission_scope": ADMISSION_SCOPE,
        }
    # v0.5.60 (P3-C): /health is a liveness/version truth surface — it must
    # never be served stale. The origin previously sent NO cache header, which
    # let intermediaries (observed: CDN edge during the v0.5.58 rollout) cache
    # an old version string with a frozen uptime while the MCP surface was
    # already newer.
    return JSONResponse(payload, headers={"Cache-Control": "no-store"})

async def mcp_config_handler(request):
    """MCP configuration endpoint for Claude Desktop and other MCP clients.

    Returns comprehensive setup information including:
    - Ready-to-paste config snippets for Claude Code and Claude Desktop
    - Explicit tool listings
    - BYOK authentication instructions
    """
    # Get the base URL from the request
    scheme = request.headers.get("x-forwarded-proto", request.url.scheme)
    host = request.headers.get("host", request.url.netloc)
    base_url = f"{scheme}://{host}"

    # v0.5.54 (T S88 criterion 4): hosted-route copy is GENERATED from the
    # truth contract so tool descriptions cannot drift from actual routing.
    # B-90-7: the SAME contract read feeds the runtime-failover flag below —
    # every surface projects one live truth, never a hardcoded copy.
    _contract = get_public_contract()
    _routing = _contract["free_tier_routing"]
    _rx, _rz, _rcs = _routing["X"], _routing["Z"], _routing["CS"]

    return JSONResponse({
        "mcpServers": {
            "verifimind-genesis": {
                "url": f"{base_url}/mcp/",
                "iconUrl": f"{base_url}/logo.png",
                "description": "VerifiMind PEAS Genesis Methodology MCP Server - Multi-Model AI Validation with RefleXion Trinity",
                "version": SERVER_VERSION,
                "transport": "streamable-http",
                "resources": 4,
                "tools": DEFINED_TOOL_COUNT,
                "tool_availability": _tool_availability(),
                "features": {
                    "agents": ["X (Innovation)", "Z (Ethics)", "CS (Security)"],
                    # v0.5.51 (D-85-2): generated from the truth contract — never hand-edit
                    "models": free_tier_models_display() + ["BYOK: 6 providers (Gemini, Anthropic, OpenAI, Groq, Cerebras, Mistral)"],
                    "cost_per_validation": "$0 (FREE tier)",
                    "byok": True,
                    "construction_fallback": True,
                    "runtime_failover": _contract["runtime_failover_enabled"],
                    "rate_limiting": True
                },
                "headers": {
                    "Accept": "application/json, text/event-stream, text/markdown"
                }
            }
        },
        # Ready-to-paste config snippets
        "quickstart": {
            "claude_code": {
                "description": "Run this command in your terminal to add the server",
                "command": MCP_REMOTE_QUICKSTART,
                "project_scope": f"claude mcp add -s project verifimind -- npx -y mcp-remote {MCP_SERVER_URL}"
            },
            "claude_desktop": {
                "description": "Add this to your claude_desktop_config.json",
                "config": {
                    "mcpServers": {
                        "verifimind": {
                            "command": "npx",
                            "args": ["-y", "mcp-remote", MCP_SERVER_URL]
                        }
                    }
                },
                "config_path": {
                    "windows": "%APPDATA%\\Claude\\claude_desktop_config.json",
                    "macos": "~/Library/Application Support/Claude/claude_desktop_config.json",
                    "linux": "~/.config/Claude/claude_desktop_config.json"
                }
            },
            "direct_http": {
                "description": "For custom MCP clients using HTTP transport",
                "url": f"{base_url}/mcp/",
                "transport": "streamable-http",
                "method": "POST",
                "headers": {
                    "Content-Type": CT_JSON,
                    "Accept": "application/json, text/event-stream"
                }
            }
        },
        # Explicit tool listings
        "tools": [
            {
                "name": "consult_agent_x",
                "description": f"Innovation & Strategy analysis (hosted: {_rx['model']} via {_rx['provider']}, FREE; any provider via BYOK)",
                "parameters": ["concept_name", "concept_description", "context (optional)"]
            },
            {
                "name": "consult_agent_z",
                "description": f"Ethics & Safety review with VETO power (hosted: {_rz['model']} via {_rz['provider']}, FREE; any provider via BYOK)",
                "parameters": ["concept_name", "concept_description", "context (optional)", "prior_reasoning (optional)"]
            },
            {
                "name": "consult_agent_cs",
                "description": f"Security & Feasibility validation (hosted: {_rcs['model']} via {_rcs['provider']}, FREE; any provider via BYOK)",
                "parameters": ["concept_name", "concept_description", "context (optional)", "prior_reasoning (optional)"]
            },
            {
                "name": "run_full_trinity",
                "description": "Complete X → Z → CS validation with per-agent optimized providers; returns auditable reasoning by default",
                "parameters": ["concept_name", "concept_description", "context (optional)", "save_to_history (default: false)", "detail (summary|standard|full, default: standard)"]
            },
            # v0.4.0 Template Tools
            {
                "name": "list_prompt_templates",
                "description": "List available prompt templates with filtering",
                "parameters": ["agent_id (optional)", "category (optional)", "tags (optional)"]
            },
            {
                "name": "get_prompt_template",
                "description": "Get a specific template by ID",
                "parameters": ["template_id", "include_content (default: true)"]
            },
            {
                "name": "export_prompt_template",
                "description": "Export template to Markdown or JSON",
                "parameters": ["template_id", "format (markdown/json)"]
            },
            {
                "name": "register_custom_template",
                "description": CUSTOM_TEMPLATE_MAINTENANCE_PREFIX + "Register a new custom prompt template",
                "parameters": ["name", "agent_id", "content", "category", "description", "tags"]
            },
            {
                "name": "import_template_from_url",
                "description": CUSTOM_TEMPLATE_MAINTENANCE_PREFIX + "Import template from URL (GitHub Gist, raw file)",
                "parameters": ["url", "validate (default: true)"]
            },
            {
                "name": "get_template_statistics",
                "description": "Get template registry statistics",
                "parameters": []
            },
            # v0.5.16 Coordination Tools (free for everyone since v0.5.28)
            {
                "name": "coordination_handoff_create",
                "description": COORDINATION_MAINTENANCE_PREFIX + "Create a structured agent handoff record",
                "parameters": ["agent_id", "session_type", "completed", "decisions", "artifacts", "pending", "pioneer_key"]
            },
            {
                "name": "coordination_handoff_read",
                "description": COORDINATION_MAINTENANCE_PREFIX + "Read the latest handoff record for a given agent",
                "parameters": ["pioneer_key", "agent_id (optional)", "count (default: 1)"]
            },
            {
                "name": "coordination_team_status",
                "description": COORDINATION_MAINTENANCE_PREFIX + "Get current status of all coordination agents",
                "parameters": ["pioneer_key"]
            }
        ],
        # Resources
        "resources": [
            {"uri": "genesis://config/master_prompt", "description": "Genesis methodology — live X/Z/CS production prompts"},
            {"uri": "genesis://history/latest", "description": "Most recent validation result"},
            {"uri": "genesis://history/all", "description": "Complete validation history"},
            {"uri": "genesis://state/project_info", "description": "Project metadata and agent info"}
        ],
        # BYOK Authentication
        "authentication": {
            "description": "Bring Your Own Key (BYOK) - provide API keys via session config",
            "supported_providers": ["gemini", "groq", "cerebras", "openai", "anthropic", "mistral", "ollama", "mock"],
            "default_provider": "mock",
            "important_note": "BYOK session config applies ONE provider to all agents (X, Z, CS). The hosted free tier routes per-agent (see hosted_server_config, generated from the live routing contract).",
            "hosted_server_config": _hosted_routing_display(),
            "setup_options": {
                "option_1_use_hosted": {
                    "description": "Use the hosted server with developer-provided keys (multi-provider free tier — per-agent routing in hosted_server_config)",
                    "cost": "FREE (covered by developer)",
                    "action": "Just use the tools - no configuration needed"
                },
                "option_2_environment_variables": {
                    "description": "Set environment variables before starting Claude Code",
                    "variables": {
                        "LLM_PROVIDER": "gemini | groq | cerebras | anthropic | openai | mistral | mock",
                        "GEMINI_API_KEY": "your-gemini-api-key",
                        "GROQ_API_KEY": "your-groq-api-key",
                        "CEREBRAS_API_KEY": "your-csk_-prefixed-key",
                        "ANTHROPIC_API_KEY": "your-anthropic-api-key",
                        "OPENAI_API_KEY": "your-openai-api-key",
                        "MISTRAL_API_KEY": "your-mistral-api-key"
                    },
                    "example_bash": "export GEMINI_API_KEY='your-key' && export LLM_PROVIDER='gemini' && claude",
                    "example_powershell": "$env:GEMINI_API_KEY='your-key'; $env:LLM_PROVIDER='gemini'; claude"
                },
                "option_3_claude_desktop_env": {
                    "description": "Add env to Claude Desktop config",
                    "config_example": {
                        "mcpServers": {
                            "verifimind": {
                                "command": "npx",
                                "args": ["-y", "mcp-remote", MCP_SERVER_URL],
                                "env": {
                                    "LLM_PROVIDER": "gemini",
                                    "GEMINI_API_KEY": "your-api-key"
                                }
                            }
                        }
                    }
                }
            },
            "get_free_api_keys": {
                "gemini": "https://aistudio.google.com (FREE tier)",
                "groq": "https://console.groq.com (FREE tier)",
                "cerebras": "https://cloud.cerebras.ai (free tier available; limits vary by account)",
                "anthropic": "https://console.anthropic.com (paid)",
                "openai": "https://platform.openai.com (paid)",
                "mistral": "https://console.mistral.ai (paid)"
            },
            "security_warning": "NEVER share API keys in chat messages. Use environment variables or config files."
        }
    })

ROOT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VerifiMind-PEAS MCP Server</title>
<link rel="icon" type=CT_PNG href="/favicon.ico">
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
         max-width: 720px; margin: 40px auto; padding: 0 20px; color: #1a1a2e;
         background: #f8f9fa; line-height: 1.6; }
  h1 { color: #16213e; border-bottom: 3px solid #0f3460; padding-bottom: 8px; }
  h3 { margin-bottom: 8px; }
  code { background: #e8eaf6; padding: 2px 6px; border-radius: 4px; font-size: 0.9em; }
  .code-wrap { position: relative; margin: 8px 0; }
  pre { background: #1a1a2e; color: #e0e0e0; padding: 16px 50px 16px 16px; border-radius: 8px;
        overflow-x: auto; font-size: 0.85em; margin: 0; }
  .copy-btn { position: absolute; top: 8px; right: 8px; background: #0f3460; color: #fff;
              border: none; border-radius: 5px; padding: 3px 10px; font-size: 0.75em;
              cursor: pointer; opacity: 0.85; transition: opacity 0.15s; }
  .copy-btn:hover { opacity: 1; }
  .copy-btn.copied { background: #2ecc71; }
  .badge { display: inline-block; background: #0f3460; color: #fff; padding: 2px 10px;
           border-radius: 12px; font-size: 0.8em; }
  .badge-free { display: inline-block; background: #2ecc71; color: #fff; padding: 2px 8px;
                border-radius: 12px; font-size: 0.75em; margin-left: 6px; }
  a { color: #0f3460; }
  .card { background: #fff; border: 1px solid #dee2e6; border-radius: 8px;
          padding: 16px; margin: 12px 0; }
  .card-scholar { background: #fff; border: 1px solid #0f3460; border-radius: 8px;
                  padding: 16px; margin: 12px 0; }
  .note { font-size: 0.82em; color: #555; margin-top: 6px; }
  .url-tip { background: #fff3cd; border: 1px solid #ffc107; border-radius: 6px;
             padding: 8px 12px; font-size: 0.85em; margin: 8px 0; }
</style>
</head>
<body>
<h1>VerifiMind-PEAS MCP Server <span class="badge">v""" + SERVER_VERSION + """</span></h1>
<p>This is an <strong>MCP (Model Context Protocol) server</strong>, not a website.
Connect using an MCP client such as Claude Desktop, Claude Code, or Cursor.</p>

<div class="url-tip">
  <strong>MCP endpoint:</strong> <code>https://verifimind.ysenseai.org/mcp/</code>
  &mdash; use this exact URL (with trailing slash) in your config.
</div>

<div class="card">
<h3>Quick Start &mdash; Claude Code <span class="badge-free">FREE</span></h3>
<p>Run this once in your terminal:</p>
<div class="code-wrap">
<pre id="cc-anon">claude mcp add -s user verifimind -- npx -y mcp-remote https://verifimind.ysenseai.org/mcp/</pre>
<button class="copy-btn" onclick="copyCode('cc-anon', this)">Copy</button>
</div>
<p class="note">Use <code>-s project</code> instead of <code>-s user</code> for project-scoped setup.</p>
</div>

<div class="card">
<h3>Quick Start &mdash; Claude Desktop <span class="badge-free">FREE</span></h3>
<p>Add to your <code>claude_desktop_config.json</code>:</p>
<div class="code-wrap">
<pre id="cd-anon">{
  "mcpServers": {
    "verifimind": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://verifimind.ysenseai.org/mcp/"]
    }
  }
}</pre>
<button class="copy-btn" onclick="copyCode('cd-anon', this)">Copy</button>
</div>
<p class="note">Config file location:
  Windows: <code>%APPDATA%\\Claude\\claude_desktop_config.json</code> &middot;
  macOS: <code>~/Library/Application Support/Claude/claude_desktop_config.json</code>
</p>
</div>

<div class="card-scholar" id="account-status">
<h3>Accounts &mdash; Temporarily Unavailable</h3>
<p>Registration and UUID-linked account features are temporarily unavailable
during security maintenance. Every active tool stays free to use with the
Quick Start setup above, with no account and no UUID.</p>
<p class="note">A UUID header in an existing MCP configuration has no effect
while maintenance is in progress. For an access, correction, or deletion
request about data you registered, see
<a href="/optout">Opt Out &amp; Data Deletion</a>.</p>
</div>

<h3>Links</h3>
<ul>
  <li><a href="https://verifimind.io">Landing Page</a></li>
  <li><a href="https://github.com/creator35lwb-web/VerifiMind-PEAS">GitHub Repository</a></li>
  <li><a href=HEALTH_PATH>Health Check</a></li>
  <li><a href=MCP_CONFIG_PATH>Full MCP Configuration (JSON)</a></li>
  <li><a href=SETUP_PATH>Setup Guide (JSON)</a></li>
  <li><a href="/changelog">Changelog</a></li>
</ul>
<p><small>8 active tools &middot; 5 tools temporarily unavailable &middot; 4 resources &middot; X-Z-CS RefleXion Trinity &middot;
<a href="https://doi.org/10.5281/zenodo.17972751">DOI 10.5281/zenodo.17972751</a></small></p>

<script>
function copyCode(id, btn) {
  var text = document.getElementById(id).textContent;
  navigator.clipboard.writeText(text).then(function() {
    btn.textContent = 'Copied!';
    btn.classList.add('copied');
    setTimeout(function() { btn.textContent = 'Copy'; btn.classList.remove('copied'); }, 2000);
  }).catch(function() {
    var ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    btn.textContent = 'Copied!';
    btn.classList.add('copied');
    setTimeout(function() { btn.textContent = 'Copy'; btn.classList.remove('copied'); }, 2000);
  });
}
</script>
</body>
</html>"""


async def root_handler(request):
    """Root endpoint — HTML for browsers, JSON for API clients."""
    accept = request.headers.get("accept", "")
    if "text/html" in accept:
        return HTMLResponse(ROOT_HTML)
    return JSONResponse({
        "name": "VerifiMind PEAS MCP Server",
        "version": SERVER_VERSION,
        "mcp_endpoint": MCP_ENDPOINT_PATH,
        "documentation": "https://github.com/creator35lwb-web/VerifiMind-PEAS",
        "landing_page": "https://verifimind.io",
        "message": f"Connect to {MCP_ENDPOINT_PATH} using an MCP client (Claude Desktop, Cursor, VS Code)",
        "endpoints": {
            "mcp": MCP_ENDPOINT_PATH,
            "config": MCP_CONFIG_PATH,
            "health": HEALTH_PATH,
            "setup": SETUP_PATH
        },
        "quick_start": MCP_REMOTE_QUICKSTART
    })


async def root_post_redirect(request):
    """POST / redirects to /mcp/ — catches misconfigured Claude Desktop clients."""
    return RedirectResponse(url="/mcp/", status_code=307)


async def setup_handler(request):
    # v0.5.52 (T S87 WP-A): descriptive fields project from the truth contract
    _routing = get_public_contract()["free_tier_routing"]
    _x, _z, _cs = _routing["X"], _routing["Z"], _routing["CS"]
    """User-friendly setup page with step-by-step instructions"""
    # Get the base URL from the request
    scheme = request.headers.get("x-forwarded-proto", request.url.scheme)
    host = request.headers.get("host", request.url.netloc)
    base_url = f"{scheme}://{host}"

    return JSONResponse({
        "title": "VerifiMind MCP Server Setup Guide",
        "version": SERVER_VERSION,

        "step_1_choose_client": {
            "description": "Choose your MCP client",
            "options": ["Claude Code (CLI)", "Claude Desktop (App)", "Custom Client"]
        },

        "step_2_claude_code": {
            "title": "Setup for Claude Code",
            "steps": [
                {
                    "step": 1,
                    "action": "Open terminal and run",
                    "command": MCP_REMOTE_QUICKSTART,
                    "note": "Use '-s project' instead of '-s user' for project-specific setup"
                },
                {
                    "step": 2,
                    "action": "Verify connection",
                    "command": "claude mcp list",
                    "expected": "verifimind: ... - Connected"
                },
                {
                    "step": 3,
                    "action": "Restart Claude Code",
                    "command": "Exit and re-run 'claude' in your terminal"
                },
                {
                    "step": 4,
                    "action": "Check available tools",
                    "command": "Type /mcp in Claude Code"
                }
            ]
        },

        "step_2_claude_desktop": {
            "title": "Setup for Claude Desktop",
            "steps": [
                {
                    "step": 1,
                    "action": "Find your config file",
                    "paths": {
                        "windows": "%APPDATA%\\Claude\\claude_desktop_config.json",
                        "macos": "~/Library/Application Support/Claude/claude_desktop_config.json",
                        "linux": "~/.config/Claude/claude_desktop_config.json"
                    }
                },
                {
                    "step": 2,
                    "action": "Add this configuration",
                    "config": {
                        "mcpServers": {
                            "verifimind": {
                                "command": "npx",
                                "args": ["-y", "mcp-remote", MCP_SERVER_URL]
                            }
                        }
                    }
                },
                {
                    "step": 3,
                    "action": "Restart Claude Desktop"
                }
            ]
        },

        "step_3_test": {
            "title": "Test the connection",
            "example_prompts": [
                "Use the run_full_trinity tool to validate a concept called 'AI-powered code review' that uses machine learning to detect bugs",
                "Consult Agent X about the innovation potential of blockchain voting systems",
                "Ask Agent Z to evaluate the ethics of facial recognition in schools"
            ]
        },

        "available_tools": {
            "_total": "13 defined: 8 active (4 Trinity + 4 built-in template reads); 5 tools temporarily unavailable",
            "_availability": _tool_availability(),
            "trinity": {
                "consult_agent_x": {
                    "description": "Innovation & Strategy analysis",
                    "powered_by": f"{_x['model']} ({_x['provider']}, FREE)",
                    "use_for": "Evaluating market potential, competitive positioning, innovation score"
                },
                "consult_agent_z": {
                    "description": "Ethics & Safety review",
                    "powered_by": f"{_z['model']} ({_z['provider']}, FREE; any provider via BYOK)",
                    "use_for": "Privacy concerns, bias detection, social impact, Z-Protocol compliance",
                    "special": "Has VETO POWER - can reject unethical concepts"
                },
                "consult_agent_cs": {
                    "description": "Security & Feasibility validation",
                    "powered_by": f"{_cs['model']} ({_cs['provider']}, FREE; any provider via BYOK)",
                    "use_for": "Security vulnerabilities, attack vectors, Socratic questioning"
                },
                "run_full_trinity": {
                    "description": "Complete validation workflow with per-agent optimized providers",
                    "flow": f"X ({_x['provider']}/{_x['model']}) -> Z ({_z['provider']}/{_z['model']}) -> CS ({_cs['provider']}/{_cs['model']}) -> Synthesis",
                    "use_for": "Comprehensive concept validation with all three agents"
                }
            },
            "coordination": {
                "coordination_handoff_create": {
                    "description": COORDINATION_MAINTENANCE_PREFIX + "Create a structured agent handoff record",
                    "tier": "Free pricing; temporarily unavailable during security maintenance",
                    "use_for": COORDINATION_MAINTENANCE_USE_FOR
                },
                "coordination_handoff_read": {
                    "description": COORDINATION_MAINTENANCE_PREFIX + "Read the latest handoff record for a given agent",
                    "tier": "Free pricing; temporarily unavailable during security maintenance",
                    "use_for": COORDINATION_MAINTENANCE_USE_FOR
                },
                "coordination_team_status": {
                    "description": COORDINATION_MAINTENANCE_PREFIX + "Get the current status of all coordination agents",
                    "tier": "Free pricing; temporarily unavailable during security maintenance",
                    "use_for": COORDINATION_MAINTENANCE_USE_FOR
                }
            }
        },

        "troubleshooting": {
            "no_mcp_servers_found": {
                "problem": "/mcp shows 'No MCP servers configured'",
                "solutions": [
                    "Make sure you ran 'claude mcp add' (not just edited settings.json)",
                    "Check with 'claude mcp list' outside of Claude Code",
                    "Restart Claude Code completely"
                ]
            },
            "connection_failed": {
                "problem": "Server shows as disconnected",
                "solutions": [
                    "Check your internet connection",
                    f"Verify server is online: curl {base_url}/health",
                    "Try removing and re-adding: claude mcp remove verifimind && claude mcp add ..."
                ]
            }
        }
    })

ROBOTS_TXT = """\
User-agent: *
Disallow: /mcp/
Allow: /health
Allow: /.well-known/
Allow: /research
Allow: /research/index.json
Allow: /research/paradox
Allow: /research/cowork
Allow: /research/evaluation-roadmap
Allow: /library
Allow: /library/index.json
Allow: /changelog

Sitemap: https://verifimind.ysenseai.org/sitemap.xml

# VerifiMind-PEAS MCP Server
# Landing page: https://verifimind.io
# GitHub: https://github.com/creator35lwb-web/VerifiMind-PEAS
"""

# VerifiMind PEAS favicon (48x48 PNG, ~4.7KB)
# Generated from docs/assets/branding/VerifiMind-PEAS-Icon.png
# Dark background fill (#0f2d3f) for transparent corners
import base64 as _b64
_FAVICON_B64 = (
    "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"
)
FAVICON_BYTES = _b64.b64decode(_FAVICON_B64)

HELP_URL = "https://github.com/creator35lwb-web/VerifiMind-PEAS#connection-and-tool-troubleshooting"


async def robots_handler(request):
    """Serve robots.txt to suppress crawler 404s."""
    return PlainTextResponse(ROBOTS_TXT)


_SITEMAP_XML = """\
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://verifimind.ysenseai.org/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/research</loc>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/research/paradox</loc>
</url>
<url>
    <loc>https://verifimind.ysenseai.org/research/cowork</loc>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/research/evaluation-roadmap</loc>
    <changefreq>monthly</changefreq>
    <priority>0.95</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/research/index.json</loc>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/changelog</loc>
    <changefreq>weekly</changefreq>
    <priority>0.7</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/library</loc>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/library/index.json</loc>
    <changefreq>weekly</changefreq>
    <priority>0.7</priority>
  </url>
  <url>
    <loc>https://verifimind.ysenseai.org/setup</loc>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
  </url>
</urlset>"""


async def sitemap_handler(request):
    """GET /sitemap.xml — for search engines and AI crawlers."""
    return Response(content=_SITEMAP_XML, media_type="application/xml")


async def favicon_handler(request):
    """Serve the VerifiMind PEAS favicon (48x48 PNG)."""
    return Response(content=FAVICON_BYTES, media_type=CT_PNG)


async def logo_handler(request):
    """Serve the VerifiMind PEAS square logo (high-res PNG) for MCP connectors."""
    import pathlib
    logo_path = pathlib.Path(__file__).parent / "logo.png"
    if logo_path.exists():
        return Response(content=logo_path.read_bytes(), media_type=CT_PNG)
    # fallback to favicon if logo.png not present
    return Response(content=FAVICON_BYTES, media_type=CT_PNG)


async def smithery_server_card_handler(request):
    """MCP server-card.json — general MCP discovery surface.

    Advertised at /.well-known/mcp/server-card.json. Originally per the Smithery
    publish spec; the Smithery listing sunset 2026-03-01, but this endpoint
    remains a valid MCP discovery card served directly at the deployment URL.
    """
    contract = get_public_contract()
    routing = contract["free_tier_routing"]
    x_route = routing["X"]
    z_route = routing["Z"]
    cs_route = routing["CS"]
    hosted_route_display = (
        f"X: {x_route['model']} via {x_route['provider']}; "
        f"Z: {z_route['model']} via {z_route['provider']}; "
        f"CS: {cs_route['model']} via {cs_route['provider']}"
    )

    return JSONResponse({
        "displayName": "VerifiMind-PEAS",
        "description": (
            "Multi-model AI validation framework. Validate concepts end-to-end across "
            "innovation (X Agent), ethics & compliance (Z Agent), and security (CS Agent) "
            "via the X-Z-CS RefleXion Trinity. 8 MCP tools are active; 5 tools "
            "are temporarily unavailable during access-control and custom-template "
            "security maintenance. Auditable reasoning "
            "returned by default — per-step reasoning, framework citations, ethics scoring "
            "breakdown, and Socratic questions. BYOK across 6 providers (Gemini, Anthropic, "
            "OpenAI, Groq, Cerebras, Mistral). Hosted free-tier routing — "
            f"{hosted_route_display}."
        ),
        "version": SERVER_VERSION,
        "iconUrl": "https://verifimind.ysenseai.org/logo.png",
        "connections": [
            {
                "type": "http",
                "deploymentUrl": MCP_SERVER_URL,
                "configSchema": {
                    "type": "object",
                    "properties": {},
                    "description": f"No configuration required. Hosted free-tier routing — {hosted_route_display}. Optional: set LLM_PROVIDER + API key headers for BYOK (gemini, anthropic, openai, groq, cerebras, mistral)."
                }
            }
        ],
        "tools": [
            {
                "name": "run_full_trinity",
                "description": "Complete X → Z → CS Trinity validation. X (Innovation/Strategy) → Z (Ethics/Compliance, VETO power) → CS (Security/Feasibility) → synthesis with proceed/proceed_with_caution/revise/reject recommendation.",
                "inputSchema": {
                    "type": "object",
                    "required": ["concept_name", "concept_description"],
                    "properties": {
                        "concept_name": {"type": "string"},
                        "concept_description": {"type": "string"},
                        "context": {"type": "string"},
                        "save_to_history": {
                            "type": "boolean",
                            "default": False,
                            "description": (
                                "Opt in to shared instance-local full-result history. "
                                "At most 20 newest entries are retained; oldest entries "
                                "are evicted on read/write and instance replacement "
                                "clears the store. Do not enable for sensitive concepts."
                            ),
                        }
                    }
                }
            },
            {
                "name": "consult_agent_x",
                "description": "X Agent — Innovation & Strategy analysis. Market opportunity, competitive positioning (vs LangChain/CrewAI/AutoGen), innovation score.",
                "inputSchema": {
                    "type": "object",
                    "required": ["concept_name", "concept_description"],
                    "properties": {
                        "concept_name": {"type": "string"},
                        "concept_description": {"type": "string"},
                        "context": {"type": "string"}
                    }
                }
            },
            {
                "name": "consult_agent_z",
                "description": "Z Agent — Ethics & Compliance review with VETO POWER. Z-Protocol v1.1: 21 frameworks across 4 jurisdictional tiers (International, EU/EEA, US, ASEAN). Triggers veto on ethical red lines.",
                "inputSchema": {
                    "type": "object",
                    "required": ["concept_name", "concept_description"],
                    "properties": {
                        "concept_name": {"type": "string"},
                        "concept_description": {"type": "string"},
                        "context": {"type": "string"},
                        "prior_reasoning": {"type": "string"}
                    }
                }
            },
            {
                "name": "consult_agent_cs",
                "description": "CS Agent — Security & Feasibility validation. CS Security v1.1: 6-stage, 12-dimension, OWASP Agentic AI (ASI01-ASI10), Socratic interrogation framework.",
                "inputSchema": {
                    "type": "object",
                    "required": ["concept_name", "concept_description"],
                    "properties": {
                        "concept_name": {"type": "string"},
                        "concept_description": {"type": "string"},
                        "context": {"type": "string"},
                        "prior_reasoning": {"type": "string"}
                    }
                }
            },
            {
                "name": "list_prompt_templates",
                "description": "List available Genesis prompt templates with optional filtering by agent, category, or tags.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "agent_id": {"type": "string"},
                        "category": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            {
                "name": "get_prompt_template",
                "description": "Get a specific Genesis prompt template by ID.",
                "inputSchema": {
                    "type": "object",
                    "required": ["template_id"],
                    "properties": {
                        "template_id": {"type": "string"},
                        "include_content": {"type": "boolean", "default": True}
                    }
                }
            },
            {
                "name": "export_prompt_template",
                "description": "Export a Genesis prompt template to Markdown or JSON format.",
                "inputSchema": {
                    "type": "object",
                    "required": ["template_id", "format"],
                    "properties": {
                        "template_id": {"type": "string"},
                        "format": {"type": "string", "enum": ["markdown", "json"]}
                    }
                }
            },
            {
                "name": "register_custom_template",
                "description": CUSTOM_TEMPLATE_MAINTENANCE_PREFIX + "Register a new custom Genesis prompt template.",
                "inputSchema": {
                    "type": "object",
                    "required": ["name", "agent_id", "content", "category", "description"],
                    "properties": {
                        "name": {"type": "string"},
                        "agent_id": {"type": "string"},
                        "content": {"type": "string"},
                        "category": {"type": "string"},
                        "description": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}}
                    }
                }
            },
            {
                "name": "import_template_from_url",
                "description": CUSTOM_TEMPLATE_MAINTENANCE_PREFIX + "Import a Genesis prompt template from a URL (GitHub Gist, raw file).",
                "inputSchema": {
                    "type": "object",
                    "required": ["url"],
                    "properties": {
                        "url": {"type": "string"},
                        "validate": {"type": "boolean", "default": True}
                    }
                }
            },
            {
                "name": "get_template_statistics",
                "description": "Get Genesis prompt template registry statistics.",
                "inputSchema": {"type": "object", "properties": {}}
            },
            {
                "name": "coordination_handoff_create",
                "description": COORDINATION_MAINTENANCE_PREFIX + "Create a structured agent handoff record for multi-agent session continuity.",
                "inputSchema": {
                    "type": "object",
                    "required": ["agent_id", "session_type", "completed", "decisions", "artifacts", "pending", "pioneer_key"],
                    "properties": {
                        "agent_id": {"type": "string"},
                        "session_type": {"type": "string"},
                        "completed": {"type": "array", "items": {"type": "string"}},
                        "decisions": {"type": "array", "items": {"type": "string"}},
                        "artifacts": {"type": "array", "items": {"type": "string"}},
                        "pending": {"type": "array", "items": {"type": "string"}},
                        "pioneer_key": {"type": "string"}
                    }
                }
            },
            {
                "name": "coordination_handoff_read",
                "description": COORDINATION_MAINTENANCE_PREFIX + "Read the latest handoff record for a given agent.",
                "inputSchema": {
                    "type": "object",
                    "required": ["pioneer_key"],
                    "properties": {
                        "pioneer_key": {"type": "string"},
                        "agent_id": {"type": "string"},
                        "count": {"type": "integer", "default": 1}
                    }
                }
            },
            {
                "name": "coordination_team_status",
                "description": COORDINATION_MAINTENANCE_PREFIX + "Get current status of all coordination agents and active handoffs.",
                "inputSchema": {
                    "type": "object",
                    "required": ["pioneer_key"],
                    "properties": {
                        "pioneer_key": {"type": "string"}
                    }
                }
            }
        ],
        "resources": [
            {"uri": "genesis://config/master_prompt", "name": "Genesis Methodology — Live Production Prompts", "description": "Current production prompts defining X/Z/CS agent roles and citation architecture."},
            {"uri": "genesis://history/latest", "name": "Latest Validation", "description": "Privacy-safe summary of the newest retained Trinity validation."},
            {"uri": "genesis://history/all", "name": "Validation History", "description": "Bounded aggregate statistics; no concept text or raw records."},
            {"uri": "genesis://state/project_info", "name": "Project Info", "description": "Project metadata, agent info, and version details."}
        ]
    })


async def _extract_tool_call_metadata(request) -> tuple[str | None, None]:
    """Parse an MCP JSON-RPC POST body without trusting UUID attribution.

    Returns (None, None) if not a POST, body is empty, body is invalid JSON,
    or method is not 'tools/call'. Never raises — callers can rely on the
    no-side-effects contract for structured logging in the 404 path. The
    second tuple member is retained for compatibility but is always ``None``:
    a caller-supplied UUID is not authenticated ownership evidence.
    """
    if request.method != "POST":
        return None, None
    try:
        body = await request.body()
        if not body:
            return None, None
        import json as _json
        payload = _json.loads(body)
    except (ValueError, UnicodeDecodeError):
        # JSON parse / decode failures are expected on probe traffic — no log noise.
        return None, None
    if not isinstance(payload, dict):
        return None, None
    if payload.get("method") != "tools/call":
        return None, None
    params = payload.get("params")
    if not isinstance(params, dict):
        return "unrecognized", None
    candidate = params.get("name")
    tool_name = (
        candidate
        if isinstance(candidate, str) and candidate in INSTRUMENTED_TOOL_NAMES
        else "unrecognized"
    )
    return tool_name, None


def _client_ip_from_request(request) -> str:
    """Best-effort client IP from XFF, falling back to direct client host."""
    return request.headers.get(
        "x-forwarded-for",
        request.client.host if request.client else "unknown",
    )


async def http_exception_handler(request, exc):
    """Return actionable error messages for common HTTP errors."""
    import datetime as _dt
    status = exc.status_code
    if status == 404:
        tool_name, user_uuid = await _extract_tool_call_metadata(request)
        client_ip = _client_ip_from_request(request)
        ts = _dt.datetime.now(_dt.timezone.utc).isoformat()
        if tool_name:
            logger.warning(
                "[TOOL_NOT_FOUND] tool=%s uuid=%s ip=%s ts=%s path=%s",
                tool_name, user_uuid or "anonymous", client_ip, ts, request.url.path,
            )
        else:
            logger.warning("[HTTP_404] ip=%s ts=%s path=%s", client_ip, ts, request.url.path)
        return JSONResponse({
            "error": "Endpoint Not Found",
            "message": (
                "It looks like your MCP client may be misconfigured. "
                f"The correct MCP endpoint is {MCP_ENDPOINT_PATH} — ensure your setup URL is exact. "
                f"Visit {HELP_URL} for troubleshooting."
            ),
            "mcp_endpoint": MCP_ENDPOINT_PATH,
            "quick_start": MCP_REMOTE_QUICKSTART,
            "help": HELP_URL,
        }, status_code=404)
    if status == 405:
        return JSONResponse({
            "error": "Method Not Allowed",
            "message": f"The MCP endpoint is at {MCP_ENDPOINT_PATH} — you may have the wrong URL path.",
            "mcp_endpoint": MCP_ENDPOINT_PATH,
            "help": HELP_URL,
        }, status_code=405)
    if status == 400:
        return JSONResponse({
            "error": "Bad Request",
            "message": "Invalid MCP request. Ensure you are using POST with Content-Type: application/json.",
            "help": HELP_URL,
        }, status_code=400)
    if status == 406:
        return JSONResponse({
            "error": "Not Acceptable",
            "message": "This is an MCP server API, not a website. Use an MCP client to connect.",
            "landing_page": "https://verifimind.io",
            "help": HELP_URL,
        }, status_code=406)
    # Preserve intentional client-facing details only for non-server errors.
    public_error = (
        exc.detail
        if status < 500 and hasattr(exc, "detail")
        else "Internal server error"
    )
    return JSONResponse({
        "error": public_error,
        "help": HELP_URL,
    }, status_code=status)


async def environment_misconfigured_handler(request, exc):
    """T S157 Finding 3: a service whose environment identity cannot be
    resolved (a staging revision without its own origin, an undeclared
    non-production service) must stop BEFORE any user-data read or write and
    must never fall back to production collection names. Every account,
    feedback, and history surface lets ``EnvironmentMisconfigured`` propagate
    here; the answer is an honest, retryable 503 that names no environment
    detail and states that nothing was stored."""
    logger.error(
        "Environment identity unresolved; request refused (error_type=%s)",
        type(exc).__name__,
    )
    return JSONResponse({
        "error": "service_misconfigured",
        "detail": (
            "This service's environment identity is not configured, so the "
            "request was refused before any data was read or written. "
            "Nothing was stored. Retry later."
        ),
    }, status_code=503, headers={"Retry-After": "300", "Cache-Control": "no-store"})


# ─────────────────────────────────────────────────────────────────────────────
# v0.5.6 Gateway: Early Adopter Registration Routes
# Z-Protocol v1.1 compliant — consent-first, data minimization, opt-out
# ─────────────────────────────────────────────────────────────────────────────

async def legacy_identity_maintenance_handler(_request):
    """Fail closed while legacy UUID operations lack authenticated ownership.

    This handler deliberately does not inspect the request. Every request that
    reaches it receives the same non-reflecting response, so the route performs
    no account lookup, write, deletion, tier check, or existence disclosure.
    Core MCP validation tools are unaffected.
    """
    return JSONResponse(
        {
            "error": "account_service_temporarily_unavailable",
            "message": (
                "Account and UUID-linked operations are temporarily unavailable "
                "during security maintenance. No account data was read or changed."
            ),
            "privacy_request": (
                "For an urgent access, correction, or deletion request, email "
                "alton@ysenseai.org (fallback: creator35lwb@gmail.com) and include "
                "your UUID plus enough private information to verify the request. "
                "Do not post an identifier in a public issue or comment."
            ),
            "retryable": True,
            "incident": LEGACY_UUID_INCIDENT_REFERENCE,
        },
        status_code=503,
        headers={
            "Cache-Control": "no-store",
            "Retry-After": "3600",
        },
    )


def _registration_dark_response():
    """CS Finding 1: while issuance is dark, the account-creating registration
    endpoints must perform ZERO Firestore writes — the P0-7 contract is that a
    dark deploy has no public credential/account mutation, and these legacy
    handlers previously bypassed it entirely. Returns a JSONResponse when dark,
    else None. Scoped to account issuance; the feedback channel is not an
    issuance path and is intentionally not gated here — it is instead
    environment-namespaced and fail-closed on an unresolvable identity
    (T S157 Finding 2), so staging feedback never reaches production's store."""
    from verifimind_mcp.oauth import config as _oauth_config
    if _oauth_config.issuance_enabled():
        return None
    return JSONResponse({
        "error": "registration_unavailable",
        "detail": (
            "Registration is not currently open. When it opens, sign in "
            "through your MCP client's Connect flow, which verifies your email "
            "and issues your credentials."
        ),
    }, status_code=503, headers={"Retry-After": "3600"})

async def ea_register_handler(request):
    """POST /early-adopters/register — EA or Pilot registration with T&C + Privacy consent."""
    _dark = _registration_dark_response()
    if _dark is not None:
        return _dark
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": ERR_INVALID_JSON}, status_code=400)

    try:
        data = EarlyAdopterRegistration(**body)
    except Exception:
        return JSONResponse(
            {"error": ERR_VALIDATION, "detail": "Check required fields: email, tc_accepted, privacy_acknowledged."},
            status_code=422,
        )

    try:
        result = await register_early_adopter(data)
    except RegistrationStoreUnavailable as exc:
        # Storage outage mid-request (T S159 F-04): one honest, retryable,
        # non-enumerating receipt for new and existing addresses alike.
        return JSONResponse(exc.receipt.model_dump(), status_code=503, headers=_OUTAGE_HEADERS)
    except SlotCapReachedError as e:
        tier_label = "Pilot Member" if e.tier == "pilot" else "Early Adopter"
        return JSONResponse(
            {
                "error": "slots_full",
                "tier": e.tier,
                "message": (
                    f"All {e.max_slots} {tier_label} slots are currently filled. "
                    f"Join the waitlist — email alton@ysenseai.org or DM @creator35lwb on X with subject '{tier_label} Waitlist'."
                ),
            },
            status_code=410,
        )

    if not result.persisted:
        # Transport and body must agree (T S161 A-3 / F-5): a registration the
        # service could not persist — no Firestore client at all — is a
        # retryable failure, not a 201 whose body happens to say otherwise.
        return JSONResponse(result.model_dump(), status_code=503, headers=_OUTAGE_HEADERS)
    return JSONResponse(result.model_dump(), status_code=201)


async def ea_status_handler(request):
    """GET /early-adopters/status/{uuid} — check EA tier status (D-30-3).

    Returns 200 for any valid UUID:
      - registered EA → full status record
      - valid UUID without EA record → scholar tier response + register CTA
    Only returns 400/404 for missing or invalid UUID format.
    """
    from verifimind_mcp.utils.uuid_tracer import is_valid_uuid
    uuid = request.path_params.get("uuid", "")
    if not uuid:
        return JSONResponse({"error": "UUID required"}, status_code=400)
    if not is_valid_uuid(uuid):
        return JSONResponse({"error": "Invalid UUID format"}, status_code=400)

    status = await get_ea_status(uuid)
    if status is None:
        return JSONResponse({
            "uuid": uuid,
            "tier": "scholar",
            "status": "unregistered",
            "message": (
                "You have a valid Scholar UUID. Register as an Early Adopter to unlock "
                "full benefits and help shape the v0.6.0-Beta roadmap."
            ),
            "register_url": "https://verifimind.ysenseai.org/register",
        }, status_code=200)
    return JSONResponse(status.model_dump())


async def whoami_handler(request):
    """GET /whoami — self-serve UUID tier and registration status (D-30-3).

    Reads UUID from X-VerifiMind-UUID header or ?uuid= query param.
    Returns tier, registration state, and next-step guidance.
    No auth required — privacy-safe (UUID is user's own identifier).
    """
    from verifimind_mcp.utils.uuid_tracer import is_valid_uuid
    uuid = (
        request.headers.get("x-verifimind-uuid", "").strip()
        or request.query_params.get("uuid", "").strip()
    )
    if not uuid or not is_valid_uuid(uuid):
        return JSONResponse({
            "tier": "anonymous",
            "status": "no_uuid",
            "message": (
                "No valid UUID provided. Set VERIFIMIND_UUID in your MCP config or "
                "pass ?uuid=<your-uuid> to check your status."
            ),
            "setup_url": "https://verifimind.ysenseai.org/setup",
            "register_url": "https://verifimind.ysenseai.org/register",
        }, status_code=200)

    ea_status = await get_ea_status(uuid)
    if ea_status is not None:
        return JSONResponse({
            "uuid": uuid,
            "tier": ea_status.tier,
            "status": ea_status.status,
            "registered_at": ea_status.registered_at,
            "availability_notice": ea_status.availability_notice,
            "rate_limit": "100 req/60s",
        }, status_code=200)

    # Bridge repair: lightweight POST /register identities live in the
    # ea_registrations collection, which no reader consulted before — they
    # were reported "unregistered" forever. resolve_registration checks both
    # collections (status-aware) and fails closed on backend outage.
    from verifimind_mcp.registration_lookup import (
        NOT_REGISTERED,
        resolve_registration,
    )
    reg = resolve_registration(uuid)
    if reg.is_registered:
        return JSONResponse({
            "uuid": uuid,
            "tier": reg.tier or "ea",
            "status": "active",
            "registration_source": reg.source,
            "rate_limit": "30 req/60s",
            "message": (
                "This UUID is registered (lightweight registration). "
                "Registration is not a time-limited access entitlement."
            ),
        }, status_code=200)
    if reg.state != NOT_REGISTERED:
        return JSONResponse({
            "uuid": uuid,
            "tier": "scholar",
            "status": "status_check_unavailable",
            "message": (
                "The registration status check is temporarily unavailable — "
                "this is a server-side condition, not a statement about your "
                "UUID. Please retry in a few minutes."
            ),
        }, status_code=200)

    return JSONResponse({
        "uuid": uuid,
        "tier": "scholar",
        "status": "unregistered",
        "rate_limit": "30 req/60s",
        "message": (
            "You have a valid Scholar UUID (30 req/60s, BYOK enabled). "
            "Register as an Early Adopter for higher limits and the feedback cohort. "
            "Registration is not a time-limited access entitlement."
        ),
        "register_url": "https://verifimind.ysenseai.org/register",
    }, status_code=200)


BEARER_ABSENT = "absent"
BEARER_INVALID = "invalid"
BEARER_OK = "ok"

_OUTAGE_HEADERS = {"Retry-After": "60", "Cache-Control": "no-store"}

# Owner-route outage page: names the credential store, states that nothing
# was read, and never blames the caller's session (T S158 Finding 4).
_OWNER_ROUTE_OUTAGE_HTML = (
    "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
    "<title>Temporarily unavailable</title></head><body>"
    "<h1>Temporarily unavailable</h1>"
    "<p>The credential store could not be consulted, so your session could not "
    "be verified. Nothing was read. Please retry shortly.</p>"
    "</body></html>"
)


def _bearer_subject(request):
    """Classify the request's Bearer credential.

    Returns ``(BEARER_ABSENT, None)`` with no Bearer header, ``(BEARER_INVALID,
    None)`` for a credential that is present but rejected, and ``(BEARER_OK,
    subject)`` for a validated one. Raises ``StoreUnavailable`` when the
    credential store cannot be consulted: an outage is NEVER reported as an
    invalid credential (T S158 Finding 4 — dashboard and opt-out used to
    collapse it into 401, telling a healthy caller their session was bad and
    obstructing a rights request). An unresolvable environment identity
    propagates too (T S157 Finding 3)."""
    authorization = request.headers.get("authorization", "")
    if not authorization.lower().startswith("bearer "):
        return BEARER_ABSENT, None
    from verifimind_mcp.oauth.authlib_server import authenticate_bearer
    # Malformed credential material is handled INSIDE authenticate_bearer
    # (the parser returns None; Authlib errors are normalized). Anything that
    # still escapes is a store outage, an environment fault, or a programming
    # error — none of which may be reported to the caller as "your credential
    # is invalid" (S161, Lens A): they propagate.
    record, _err = authenticate_bearer(authorization[7:].strip(), ("mcp",))
    if record is None:
        return BEARER_INVALID, None
    return BEARER_OK, record.subject_uuid


def _authenticated_subject(request):
    """Resolve the authenticated OAuth subject from a Bearer credential, or
    None (absent or invalid). Used to gate owner-scoped surfaces (T P0-2).
    Raises ``StoreUnavailable`` when the credential store is down — callers
    answer a retryable, non-enumerating 503, not 401."""
    return _bearer_subject(request)[1]


async def ea_dashboard_handler(request):
    """GET /early-adopters/dashboard/{uuid} — Scholar validation history dashboard (P0-B)."""
    from verifimind_mcp.utils.uuid_tracer import is_valid_uuid
    from verifimind_mcp.oauth import config as _oauth_config
    uuid = request.path_params.get("uuid", "")
    if not is_valid_uuid(uuid):
        return HTMLResponse(
            get_dashboard_page("invalid", [], firestore_available=False),
            status_code=404,
        )
    # T P0-2: history is owner-scoped, UNCONDITIONALLY. Gating this on the
    # issuance flag made the default (dark) posture the *less* protected one:
    # any caller holding a UUID string could read that subject's history.
    # Possession of a public identifier is not authority in either posture.
    try:
        subject = _authenticated_subject(request)
    except StoreUnavailable:
        # Availability truth (T S158 Finding 4): the credential store is down,
        # not the caller's session. Nothing is read; retry later.
        return HTMLResponse(_OWNER_ROUTE_OUTAGE_HTML, status_code=503, headers=_OUTAGE_HEADERS)
    if subject != uuid:
        return HTMLResponse(
            get_dashboard_page("unauthorized", [], firestore_available=False),
            status_code=401,
        )
    firestore_available = _get_firestore() is not None
    records = read_trinity_history(uuid, limit=50)
    return HTMLResponse(get_dashboard_page(uuid, records, firestore_available=firestore_available))


async def ea_feedback_handler(request):
    """POST /early-adopters/feedback — submit feedback, issue, or recommendation.

    Available to registered EAs and anonymous users alike. Attribution is
    derived ONLY from a validated Bearer credential (T S158 Finding 2): a body
    ``uuid`` is a public identifier anyone can type and is stored only as an
    unverified claim. A Bearer that is present but invalid is refused (401);
    a credential-store outage is a retryable 503 with nothing written.
    """
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": ERR_INVALID_JSON}, status_code=400)

    try:
        data = FeedbackRequest(**body)
    except Exception:
        return JSONResponse(
            {"error": ERR_VALIDATION, "detail": "Check required fields: content, feedback_type."},
            status_code=422,
        )

    try:
        state, subject = _bearer_subject(request)
    except StoreUnavailable:
        return JSONResponse(
            {"error": "temporarily_unavailable",
             "detail": "The credential store is temporarily unavailable; your feedback was NOT stored. Retry later."},
            status_code=503, headers=_OUTAGE_HEADERS,
        )
    if state == BEARER_INVALID:
        return JSONResponse(
            {"error": "invalid_token",
             "detail": "The Bearer credential was rejected; nothing was stored. Omit it to submit anonymously."},
            status_code=401, headers={"WWW-Authenticate": 'Bearer error="invalid_token"'},
        )

    result = await submit_feedback(data, verified_subject=subject)
    return JSONResponse(result.model_dump(), status_code=201)


async def ea_optout_handler(request):
    """POST /early-adopters/optout/{uuid} — opt-out and request data deletion."""
    from verifimind_mcp.oauth import config as _oauth_config
    uuid = request.path_params.get("uuid", "")
    if not uuid:
        return JSONResponse({"error": "UUID required"}, status_code=400)

    # T P0-2: revocation authority is owner-scoped, UNCONDITIONALLY. A bare
    # UUID must never tombstone an account and revoke its credentials — the
    # flag-gated version left that open in the default dark posture. Rights
    # requests without a token go through the verified private channel named
    # in the Privacy Policy.
    from verifimind_mcp.utils.uuid_tracer import is_valid_uuid as _is_valid_uuid
    if not _is_valid_uuid(uuid):
        return JSONResponse({"error": "UUID required"}, status_code=400)
    try:
        subject = _authenticated_subject(request)
    except StoreUnavailable:
        # Availability truth (T S158 Finding 4): the credential store is down.
        # No deletion is attempted or confirmed; the same non-enumerating
        # retry contract the persistence path already uses.
        return JSONResponse(
            build_optout_unavailable_response().model_dump(),
            status_code=503, headers=_OUTAGE_HEADERS,
        )
    if subject != uuid:
        return JSONResponse(
            {
                "processed": False,
                "message": (
                    "Deletion requires an authenticated session for this "
                    "account. Sign in through your MCP client's Connect flow, "
                    "or email alton@ysenseai.org from your registered address "
                    "to use the verified private rights channel."
                ),
                "deletion_scheduled_within": None,
                "account_deidentification": None,
            },
            status_code=401,
        )

    try:
        result = await process_optout(uuid)
    except Exception as exc:
        # Defensive boundary: service-layer persistence failures are already
        # normalized, but an unexpected failure must still return the same
        # retryable, non-enumerating contract instead of a generic HTTP 500.
        logger.error(
            "Unexpected opt-out processing failure (error_type=%s)",
            type(exc).__name__,
        )
        result = build_optout_unavailable_response()
    return JSONResponse(
        result.model_dump(),
        status_code=200 if result.processed else 503,
    )


async def privacy_handler(request):
    """GET /privacy — current Privacy Policy (HTML by default, JSON if requested)."""
    accept = request.headers.get("accept", "")
    if CT_JSON in accept:
        return JSONResponse({
            "title": "VerifiMind-PEAS Privacy Policy",
            "version": PRIVACY_POLICY_VERSION,
            "effective_date": PRIVACY_POLICY_EFFECTIVE_DATE,
            "content": PRIVACY_POLICY,
            "url": "https://verifimind.ysenseai.org/privacy",
        })
    return HTMLResponse(get_privacy_page())


async def terms_handler(request):
    """GET /terms — current Terms & Conditions (HTML by default, JSON if requested)."""
    accept = request.headers.get("accept", "")
    if CT_JSON in accept:
        return JSONResponse({
            "title": "VerifiMind-PEAS Terms & Conditions",
            "version": TERMS_VERSION,
            "effective_date": TERMS_EFFECTIVE_DATE,
            "content": TERMS_AND_CONDITIONS,
            "url": "https://verifimind.ysenseai.org/terms",
        })
    return HTMLResponse(get_terms_page())


async def register_page_handler(request):
    """GET /register — Early Adopter registration UI (Z-Protocol v1.1 consent-first)."""
    return HTMLResponse(get_register_page())


async def register_handler(request):
    """POST /register — Lightweight registration (v0.5.13 Fortify).

    XV PIN #49 architecture: email optional, UUID = identity spine.
    Only consent: true is required. Returns UUIDv7 + Polar checkout URL.
    """
    _dark = _registration_dark_response()
    if _dark is not None:
        return _dark
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": ERR_INVALID_JSON}, status_code=400)

    try:
        data = UserRegistrationRequest(**body)
    except Exception:
        return JSONResponse({"error": ERR_VALIDATION, "detail": "consent is required and must be true."}, status_code=422)

    try:
        result = await register_user(data)
        if not result.persisted:
            # Transport and body must agree (T S161 A-3 / F-5): an unsaved
            # registration is a retryable failure, never a 200.
            return JSONResponse(result.model_dump(), status_code=503, headers=_OUTAGE_HEADERS)
        return JSONResponse(result.model_dump(), status_code=200)
    except EnvironmentMisconfigured:
        # Refused before any write; rendered by environment_misconfigured_handler.
        raise
    except RegistrationStoreUnavailable as exc:
        # Storage outage mid-request (T S159 F-04): one honest, retryable,
        # non-enumerating receipt for new and existing addresses alike.
        return JSONResponse(exc.receipt.model_dump(), status_code=503, headers=_OUTAGE_HEADERS)
    except Exception:
        logger.exception("Lightweight registration error")
        return JSONResponse({"error": "Registration failed. Please try again."}, status_code=500)


async def optout_page_handler(request):
    """GET /optout — Early Adopter data deletion UI (Z-Protocol v1.1 right to erasure)."""
    return HTMLResponse(get_optout_page())


CHANGELOG_RELEASES_URL = "https://github.com/creator35lwb-web/VerifiMind-PEAS/releases"


async def changelog_handler(request):
    """GET /changelog — redirects to GitHub Releases (single source of truth).

    v0.5.36: the hand-curated /changelog HTML page was retired to end
    dual-maintenance drift (CHANGELOG.md vs pages.py _CHANGELOG_BODY).
    GitHub Releases are already sanitized (no forensic IPs), so this also
    preserves the v0.5.33 disclosure policy — unlike redirecting to
    CHANGELOG.md, which retains internal forensics.
    """
    accept = request.headers.get("accept", "")
    if CT_JSON in accept:
        return JSONResponse({
            "title": "VerifiMind-PEAS Changelog",
            "current_version": SERVER_VERSION,
            "url": CHANGELOG_RELEASES_URL,
            "note": "Changelog is maintained as GitHub Releases (single source of truth).",
        })
    return RedirectResponse(url=CHANGELOG_RELEASES_URL, status_code=302)


async def research_handler(request):
    """GET /research — Published FLYWHEEL TEAM research on agent protocols."""
    return HTMLResponse(get_research_page())


async def paradox_handler(request):
    """GET /research/paradox — The Validation Paradox: self-interrogation by the FLYWHEEL TEAM."""
    return HTMLResponse(get_paradox_page())


async def cowork_handler(request):
    """GET /research/cowork — XV's Cowork on 3P strategic analysis v1.1 (L-approved)."""
    return HTMLResponse(get_cowork_page())


async def evaluation_roadmap_handler(request):
    """GET /research/evaluation-roadmap — Pre-registered Evaluation Roadmap v1.0 (May 2026 → April 2027)."""
    return HTMLResponse(get_evaluation_roadmap_page())


async def mcp_test_handler(request):
    """GET /mcp/test?key=<uuid> — Verify UUID + connection health (P0 UUID transfer UX fix)."""
    key = request.query_params.get("key", "")
    if not key:
        return JSONResponse({
            "status": "error",
            "message": "Provide your UUID as ?key=<uuid>. Example: /mcp/test?key=your-uuid-here"
        }, status_code=400)

    allowed, tier = await check_tier(key)

    return JSONResponse({
        "status": "connected",
        "tier": tier,
        "pioneer_access": allowed,
        "server_version": SERVER_VERSION,
        "message": (
            f"Connection verified! Your tier: {tier}. "
            "8 tools are active. Five tools are temporarily unavailable during "
            "owner-scoped access-control and custom-template security maintenance. "
            "No paid service is currently active."
        )
    })


# Machine-readable index — enables future MCP tool + AI crawlers (Perplexity, Google SGE)
_RESEARCH_INDEX = {
    "version": "1.5",
    "updated": "2026-12-23",
    "url": "https://verifimind.ysenseai.org/research",
    "license": "CC BY 4.0",
    "peer_reviewed": False,
    "corrections": [
        "The 35.9% hallucination figure was another team's result (arXiv:2604.02923v1). That paper did not "
        "test VerifiMind or MACP, and its current version no longer reports the figure.",
        "MACP is a coordination protocol, not a validation layer. MACP v2.5 does not claim that agents become "
        "more accurate by using it (10.5281/zenodo.21345820).",
        "MACP had no five-month prior-art lead over MPAC. MACP v2.0 was published on 2026-02-06 and the MPAC "
        "preprint on 2026-04-10.",
        "The five layers are our own map, not a standard. No outside party has validated MACP.",
    ],
    "papers": [
        {
            "id": "evaluation-roadmap",
            "title": "The Evaluation Roadmap (v1.0) — Pre-registered Milestones May 2026 → April 2027",
            "authors": ["Lee Wei Bin (Alton), VerifiMind", "FLYWHEEL TEAM"],
            "date": "2026-05-15",
            "version": "1.0",
            "git_tag": "roadmap-v1.0",
            "tags": ["Pre-Registered Roadmap", "Evaluation Methodology", "Cohen kappa", "Calibration", "Kill-Conditions", "External Witnesses", "Falsifiable Claims"],
            "url": "https://verifimind.ysenseai.org/research/evaluation-roadmap",
            "github": "https://github.com/creator35lwb-web/VerifiMind-PEAS/blob/main/docs/research/evaluation-roadmap/roadmap-v1.0.md",
            "companion": "https://verifimind.ysenseai.org/research/paradox",
            "status": "published-tagged",
            "abstract": (
                "VerifiMind's pre-registered evaluation roadmap: 10 dated milestones (M0–M9) over 12 months, "
                "with pre-registered thresholds (Cohen's κ ≥ 0.60, ECE ≤ 0.05, Brier, F1 lift, ESR), "
                "pre-registered kill-conditions (8 abandonment triggers stated up front), and named external "
                "witnesses identified before the work starts. The structural answer to The Validation Paradox: "
                "a public clock that converts AI-validation claims from aspirational to falsifiable. "
                "Companion to /research/paradox. Tagged roadmap-v1.0. CC BY 4.0."
            ),
        },
        {
            "id": "cowork-analysis",
            "title": "Anthropic Cowork on 3P: A Strategic Analysis with Self-Correction",
            "authors": ["XV (CIO, Perplexity)", "v1.2 citation corrections by RNA (CSO, Claude Code)"],
            "date": "2026-04-30",
            "updated": "2026-12-23",
            "version": "1.2",
            "tags": ["Strategic Intelligence", "Self-Correction", "Competitive Analysis", "China Market", "Living Document"],
            "url": "https://verifimind.ysenseai.org/research/cowork",
            "status": "published",
            "correction_of": "v1.0 (2026-04-22) — factual error corrected in v1.1; citations corrected in v1.2",
            "abstract": (
                "Anthropic's Cowork on 3P routes inference through any OpenAI-compatible LLM gateway "
                "(confirmed April 2026) — running GPT-5, Gemini, DeepSeek, Kimi, Grok, or local models "
                "inside Anthropic's agent harness. This narrows VerifiMind's defensible coordination territory "
                "but Cowork does not make agents review each other's conclusions, and it does not run on "
                "Chinese clouds. This paper corrects "
                "its own v1.0 error in Section 5 — a real-time case study of the Validation Paradox exit node "
                "working as designed. CC BY 4.0."
            ),
        },
        {
            "id": "validation-paradox",
            "title": "The Validation Paradox: Can an AI-Assisted Venture Validate Itself?",
            "authors": ["Alton Lee (YSenseAI)", "XV (CIO, Perplexity)", "RNA (CSO, Claude Code)"],
            "date": "2026-04-21",
            "tags": ["Epistemology", "AI Self-Validation", "Living Document", "FLYWHEEL TEAM"],
            "url": "https://verifimind.ysenseai.org/research/paradox",
            "github": "https://github.com/creator35lwb-web/VerifiMind-PEAS/tree/main/docs/research/paradox",
            "status": "living-document",
            "abstract": (
                "Every AI-assisted venture faces a structural epistemological problem: "
                "AI agents write research, validate strategy, and audit each other — "
                "the loop is self-referential. This paper names that problem (the Validation Paradox), "
                "traces its cycle (Unknown → Structure → Clarity → New Unknown → Loop → Spin → External Signal), "
                "identifies the one exit point (External Signal: revenue, independent citation, unsolicited inbound), "
                "and introduces two mechanisms for distinguishing productive spin from circular spin: "
                "Latent Insight Crystallization and Tacit-to-Explicit Compression. "
                "Includes independent reflections from 5 AI agents operating within the system being interrogated. "
                "23 open questions. No resolved answers. CC BY 4.0."
            ),
        },
        {
            "id": "five-layer-stack",
            "title": "The 5-Layer Agent Protocol Stack: Where MACP Fits (and Why ANP Is Not a Competitor)",
            "authors": ["T (CTO, Manus AI)", "L (GodelAI)", "XV (CIO, Perplexity)"],
            "date": "2026-04-15",
            "tags": ["Protocol Architecture", "Competitive Analysis", "Reviewed by our AI Council"],
            "url": "https://verifimind.ysenseai.org/research#five-layer-stack",
            "discussion": "https://github.com/creator35lwb-web/VerifiMind-PEAS/discussions/143",
            "abstract": (
                "Our own map of the agent protocol ecosystem in five layers, not a standard. "
                "MCP (Layer 2), ANP (Layer 3), A2A (Layer 4), and MACP (Layer 5) address "
                "different problems. ANP handles discovery and negotiation between agents. MACP handles "
                "one team's work across sessions, models and platforms. They can be used together."
            ),
        },
        {
            "id": "mpac-alignment",
            "title": "MPAC vs MACP: Complementary Coordination Layers in the Agent Protocol Ecosystem",
            "authors": ["XV (CIO, Perplexity)", "T (CTO, Manus AI)"],
            "date": "2026-04-17",
            "tags": ["Protocol Architecture", "Competitive Analysis", "Reviewed by our AI Council"],
            "url": "https://verifimind.ysenseai.org/research#mpac-alignment",
            "external_ref": "https://arxiv.org/abs/2604.09744",
            "abstract": (
                "MPAC (Multi-Principal Agent Coordination, preprint arXiv:2604.09744) and MACP are "
                "literal anagrams, and both are coordination protocols for different situations. MPAC is "
                "for agents with different owners who work on shared state at the same time. MACP is for "
                "one team's work across many sessions and platforms with a person in charge. They could be "
                "used together; we have not tested that. AI Council verdict: CONDITIONAL — medium "
                "self-serving bias acknowledged and disclosed."
            ),
        },
        {
            "id": "market-intelligence-week16",
            "title": "Market Intelligence: Agent Protocol Ecosystem — Week 16 (April 8–15, 2026)",
            "authors": ["T (CTO, Manus AI)"],
            "date": "2026-04-15",
            "tags": ["Market Intelligence", "Ecosystem Analysis", "Weekly Report"],
            "url": "https://verifimind.ysenseai.org/research#market-intelligence-week16",
            "discussion": "https://github.com/creator35lwb-web/VerifiMind-PEAS/discussions/144",
            "abstract": (
                "10+ protocols in active development in April 2026, and one author's review of a "
                "provenance gap in MCP, A2A, ACP, and ANP. MACP does not close that gap."
            ),
        },
        {
            "id": "white-paper",
            "title": "VerifiMind-PEAS Canonical White Paper",
            "authors": ["Alton Lee", "YSenseAI Research"],
            "date": "2025",
            "tags": ["White Paper", "Prior Art", "Zenodo"],
            "url": "https://verifimind.ysenseai.org/research#white-paper",
            "doi": "10.5281/zenodo.17777672",
            "related_dois": ["10.5281/zenodo.17972751", "10.5281/zenodo.17645665", "10.5281/zenodo.17616329"],
            "abstract": (
                "The methodology behind VerifiMind-PEAS, deposited on Zenodo with permanent DOIs so that "
                "it can be cited. Zenodo does not peer review deposits."
            ),
        },
    ],
}


async def research_index_handler(request):
    """GET /research/index.json — machine-readable research index for AI crawlers and MCP tools."""
    return JSONResponse(_RESEARCH_INDEX)


async def library_handler(request):
    """GET /library — Genesis Research Library v1.1: reading list, our publications and counter-evidence."""
    return HTMLResponse(get_library_page())


# Machine-readable library index — enables AI crawlers and future MCP tool read_verifimind_library
_LIBRARY_INDEX = {
    "version": "1.1",
    "updated": "2026-12-23",
    "url": "https://verifimind.ysenseai.org/library",
    "compiled_by": "XV (CIO, Perplexity AI)",
    "corrected_by": "RNA (CSO, Claude Code)",
    "license": "CC BY 4.0",
    "corrections": [
        "Version 1.0 presented other teams' papers as proof that VerifiMind works. None of them tested it.",
        "Council Mode: the 35.9% figure came from the paper's first version. The current version is a different "
        "study and no longer reports it.",
        "Woozle Effect: the paper's abstract does not support mixing different model families. It is a caution "
        "for our own design.",
        "Removed: confidence stars, a prior-art lead, and view, download and endpoint counts.",
    ],
    "sections": {
        "A": "Our Publications",
        "B": "Related Research on Multi-Model Review",
        "C": "Other Related Work",
        "D": "Protocol Landscape",
        "E": "Challenging Evidence",
    },
    "summary": {
        "outside_papers_that_tested_verifimind": 0,
    },
    "highlights": [
        {
            "id": "own-evaluation",
            "section": "E",
            "title": "Our own evaluation missed the bar we set",
            "citation": "VerifiMind-PEAS Evaluation Dataset v1.0, 2026-07-09",
            "url": "https://doi.org/10.5281/zenodo.21276884",
            "finding": (
                "On 100 test items, a fixed VerifiMind test setup gave the same verdict as our own answer key "
                "on 58, and the same verdict as one human annotator on 68 (Cohen's kappa 0.504, below the 0.60 "
                "bar we had set). The annotator also designed the system."
            ),
        },
        {
            "id": "woozle-effect",
            "section": "E",
            "title": "Beware of the Woozle Effect: Exploring and Mitigating Hallucination Propagation in Multi-Agent Debate",
            "citation": "Zhang, Z.-H. et al. IEEE Transactions on Audio, Speech and Language Processing, 2026",
            "url": "https://doi.org/10.1109/TASLPRO.2026.3675803",
            "finding": (
                "Hallucinations spread between debating agents when every agent reads every other agent. "
                "A caution for VerifiMind, where later reviewers read the earlier reviews."
            ),
        },
        {
            "id": "mixing-models",
            "section": "E",
            "title": "Rethinking Mixture-of-Agents: Is Mixing Different Large Language Models Beneficial?",
            "citation": "Li, W. et al. arXiv:2502.00674, February 2025 (preprint)",
            "url": "https://arxiv.org/abs/2502.00674",
            "finding": (
                "Combining several answers from one strong model beat combining answers from different models "
                "in many tests."
            ),
        },
        {
            "id": "reconcile",
            "section": "B",
            "title": "ReConcile: Round-Table Conference Improves Reasoning via Consensus among Diverse LLMs",
            "citation": "Chen, J.C.-Y. et al. arXiv:2309.13007, ACL 2024",
            "url": "https://arxiv.org/abs/2309.13007",
            "finding": (
                "Different models discuss in rounds and vote. The authors report that having different models "
                "is critical to the result. They did not test VerifiMind."
            ),
        },
    ],
}


async def library_index_handler(request):
    """GET /library/index.json — machine-readable library index for AI crawlers and MCP tools."""
    return JSONResponse(_LIBRARY_INDEX)


# ─────────────────────────────────────────────────────────────────────────────
# v0.5.12 Polar Webhook Route
# Endpoint: POST /api/webhooks/polar
# Registered in Polar dashboard (ID: e7519bc1-3966-49c1-9258-6ca418326daf)
# Events: subscription.created/updated/active/revoked/canceled, order.created
# ─────────────────────────────────────────────────────────────────────────────

# Module-level handler singleton — initialised on first request
_polar_webhook_handler = None


def _get_polar_webhook_handler():
    """Return cached PolarWebhookHandler, or None if not configured."""
    global _polar_webhook_handler
    if _polar_webhook_handler is not None:
        return _polar_webhook_handler

    secret = os.environ.get("POLAR_WEBHOOK_SECRET", "").strip()
    if not secret:
        return None

    from verifimind_mcp.webhooks import PolarWebhookHandler
    _polar_webhook_handler = PolarWebhookHandler(webhook_secret=secret)
    return _polar_webhook_handler


async def polar_webhook_handler(request):
    """POST /api/webhooks/polar — Polar subscription event webhook.

    Receives subscription lifecycle events from Polar and updates the
    PolarAdapter tier cache for real-time Pioneer access transitions.

    Polar events handled:
      subscription.active   → grant Pioneer access
      subscription.revoked  → revoke Pioneer access
      subscription.canceled → revoke Pioneer access
      subscription.created  → no access (pending payment)
      subscription.updated  → inspect status field
      order.created         → ignored

    Security: Standard Webhooks HMAC-SHA256 signature verification.
    Returns 200 on success, 400 on verification failure, 503 if not configured.
    """
    handler = _get_polar_webhook_handler()
    if handler is None:
        return JSONResponse(
            {"error": "Webhook not configured — POLAR_WEBHOOK_SECRET not set"},
            status_code=503,
        )

    try:
        payload = await request.body()
        headers = dict(request.headers)
        result = await handler.handle(payload, headers)
        return JSONResponse(result, status_code=200)
    except Exception as e:
        # Signature verification failure or parse error
        # Return 400 so Polar retries; don't expose internal details
        logging.getLogger(__name__).warning("Polar webhook error: %s", type(e).__name__)
        return JSONResponse({"status": "error", "detail": "verification_failed"}, status_code=400)


async def mcp_no_slash_redirect(request):
    """GET|POST|HEAD /mcp → 308 to /mcp/.

    The target is a path, never an absolute address. Cloud Run ends TLS in front of the app,
    so an address built from the request says http:// and sends HTTPS clients off HTTPS.
    """
    query = request.url.query
    target = f"{MCP_ENDPOINT_PATH}?{query}" if query else MCP_ENDPOINT_PATH
    return RedirectResponse(url=target, status_code=308)


async def mcp_head_handler(request):
    """HEAD /mcp/ — HTTP compliance: return 200 with headers, no body."""
    from starlette.responses import Response
    return Response(
        status_code=200,
        headers={
            "Content-Type": CT_JSON,
            "X-Server-Version": SERVER_VERSION,
        },
    )


async def mcp_sse_deprecated_handler(request):
    """GET /mcp/sse, /sse — SSE transport removed. Return actionable JSON."""
    return JSONResponse(
        status_code=410,
        content={
            "error": "transport_deprecated",
            "message": (
                "SSE transport (/mcp/sse) is no longer supported. "
                "VerifiMind uses Streamable HTTP transport."
            ),
            "mcp_endpoint": MCP_SERVER_URL,
            "quick_start": MCP_REMOTE_QUICKSTART,
            "help": "https://github.com/creator35lwb-web/VerifiMind-PEAS#setup",
        },
    )


# Create Starlette app with proper lifespan from MCP app
app = Starlette(
    routes=[
        Route(HEALTH_PATH, health_handler),
        Route("/", root_handler, methods=["GET", "HEAD"]),
        Route("/", root_post_redirect, methods=["POST"]),
        Route("/robots.txt", robots_handler),
        Route("/sitemap.xml", sitemap_handler),
        Route("/favicon.ico", favicon_handler),
        Route("/logo.png", logo_handler),
        Route(SETUP_PATH, setup_handler),
        Route(MCP_CONFIG_PATH, mcp_config_handler),
        Route("/.well-known/mcp/server-card.json", smithery_server_card_handler),
        # v0.5.6 Gateway: EA registration + feedback + policy
        Route("/whoami", legacy_identity_maintenance_handler, methods=["GET"]),
        Route("/early-adopters/register", legacy_identity_maintenance_handler, methods=["POST"]),
        Route("/early-adopters/status/{uuid}", legacy_identity_maintenance_handler, methods=["GET"]),
        Route("/early-adopters/dashboard/{uuid}", legacy_identity_maintenance_handler, methods=["GET"]),
        Route("/early-adopters/feedback", legacy_identity_maintenance_handler, methods=["POST"]),
        Route("/early-adopters/optout/{uuid}", legacy_identity_maintenance_handler, methods=["POST"]),
        Route("/privacy", privacy_handler, methods=["GET"]),
        Route("/terms", terms_handler, methods=["GET"]),
        Route("/changelog", changelog_handler, methods=["GET"]),
        Route("/research", research_handler, methods=["GET"]),
        Route("/research/paradox", paradox_handler, methods=["GET"]),
        Route("/research/cowork", cowork_handler, methods=["GET"]),
        Route("/research/evaluation-roadmap", evaluation_roadmap_handler, methods=["GET"]),
        Route("/research/index.json", research_index_handler, methods=["GET"]),
        Route("/library", library_handler, methods=["GET"]),
        Route("/library/index.json", library_index_handler, methods=["GET"]),
        Route("/mcp/test", legacy_identity_maintenance_handler, methods=["GET"]),
        # Design v2: OAuth 2.1 authorization spine (dark until the
        # registration gate is enabled; endpoints are harmless while dark).
        Route("/.well-known/oauth-protected-resource",
              protected_resource_metadata_handler, methods=["GET"]),
        Route("/.well-known/oauth-authorization-server",
              authorization_server_metadata_handler, methods=["GET"]),
        Route("/oauth/authorize", oauth_authorize_get_handler, methods=["GET"]),
        Route("/oauth/authorize", oauth_authorize_post_handler, methods=["POST"]),
        Route("/oauth/token", oauth_token_handler, methods=["POST"]),
        Route("/oauth/revoke", oauth_revoke_handler, methods=["POST"]),
        Route("/oauth/register", oauth_register_handler, methods=["POST"]),
        Route("/oauth/pat", oauth_pat_handler, methods=["POST"]),
        # v0.5.6 UI: human-readable registration and opt-out pages
        Route("/register", register_page_handler, methods=["GET"]),
        Route("/register", legacy_identity_maintenance_handler, methods=["POST"]),
        Route("/optout", optout_page_handler, methods=["GET"]),
        # v0.5.12 Polar: subscription lifecycle webhook
        Route("/api/webhooks/polar", polar_webhook_handler, methods=["POST"]),
        # v0.5.19: 404 churn fixes (AY PIN — /mcp no-slash + SSE deprecated paths)
        Route("/mcp", mcp_no_slash_redirect, methods=["GET", "POST", "HEAD"]),
        Route("/mcp/", mcp_head_handler, methods=["HEAD"]),
        Route("/mcp/sse", mcp_sse_deprecated_handler),
        Route("/sse", mcp_sse_deprecated_handler),
        Mount("/mcp", app=mcp_app),
    ],
    lifespan=mcp_app.lifespan,  # CRITICAL: Pass lifespan for session initialization
    exception_handlers={
        404: http_exception_handler, 400: http_exception_handler,
        405: http_exception_handler, 406: http_exception_handler,
        # T S157 Finding 3: an unresolvable environment identity is refused
        # BEFORE any user-data read or write, as an explicit 503.
        EnvironmentMisconfigured: environment_misconfigured_handler,
    },
)


# Disable trailing-slash redirects so POST /mcp works like POST /mcp/
# (Starlette default redirect_slashes=True causes 307 HTTPS→HTTP downgrade for MCP clients)
app.router.redirect_slashes = False

# IMPORTANT: Starlette add_middleware uses insert(0) — last added runs FIRST (outermost).
# Execution order: IPBlocklist → CORS → RateLimiting → McpAuthBoundary → routes
# 1. IP Blocklist (outermost — rejects known rogue IPs before any processing)
# 2. CORS (handles browser preflight OPTIONS before rate-limiting fires)
# 3. Rate Limiting (EDoS protection for legitimate traffic)
# 4. McpAuthBoundary (innermost — OAuth 401 challenge on /mcp; passthrough
#    while the registration gate is dark)

# OAuth boundary — added first so it runs innermost (Design v2, dark by default)
app.add_middleware(McpAuthBoundary)

# Rate limiting middleware - EDoS protection
app.add_middleware(RateLimitMiddleware)

# CORS middleware for browser-based MCP clients
# allow_credentials must NOT be True with allow_origins=["*"] — CORS spec prohibits it (CWE-942).
# MCP auth is via API keys in request body/headers, not browser credentials (cookies/HTTP auth).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["mcp-session-id", "mcp-protocol-version", "X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"],
    max_age=86400,
)

# IP Blocklist middleware — outermost layer, runs first
# Blocks 3 rogue IPs identified by AY forensic scan (T Security Directive 2026-04-27)
app.add_middleware(IPBlocklistMiddleware)

# Print server info when module is loaded
print("=" * 70)
print(f"VerifiMind-PEAS MCP Server - HTTP Mode (v{SERVER_VERSION})")
print("=" * 70)
print(f"Server: verifimind-genesis")
print(f"Version: {SERVER_VERSION}")
print(f"Transport: streamable-http (FastMCP)")
print(f"Port: {os.getenv('PORT', '8080')}")
print("-" * 70)
print("SECURITY FEATURES (v0.3.5):")
print(f"  Input Sanitization: Prompt injection protection (v0.3.5)")
print(f"  Rate Limiting: {os.getenv('RATE_LIMIT_PER_IP', '10')} req/min per IP")
print(f"  Global Limit:  {os.getenv('RATE_LIMIT_GLOBAL', '100')} req/min per instance")
from verifimind_mcp.utils.client_ip import ingress_disclosure as _ingress_disclosure  # noqa: E402
print(f"  Ingress proxy hops: X-Forwarded-For element -{_ingress_disclosure()['proxy_hops']} "
      "(INGRESS_PROXY_HOPS; bind to THIS deployment's ingress)")
print(f"  CORS: Enabled (all origins)")
print("-" * 70)
print("FREE-TIER ROUTING (generated from the truth contract, v0.5.52):")
_banner_routing = get_public_contract()["free_tier_routing"]
for _aid in ("X", "Z", "CS"):
    _r = _banner_routing[_aid]
    print(f"  {_aid} Agent: {_r['provider']}/{_r['model']} (construction fallback: {_r['construction_fallback']}; BYOK any provider)")
print("-" * 70)
print("Endpoints:")
print(f"  MCP:    /mcp/")
print(f"  Health: /health")
print(f"  Config: /.well-known/mcp-config")
print(f"  Setup:  /setup")
print("-" * 70)
print(
    "Resources: 4 | Tools: 13 defined / 8 active / 5 temporarily unavailable "
    "(security maintenance)"
)
print("Agents: X (Innovation) | Z (Ethics) | CS (Security)")
print("-" * 70)
print("Quick Start (Claude Code):")
print("  claude mcp add -s user verifimind -- npx -y mcp-remote \\")
print("    https://verifimind.ysenseai.org/mcp/")
print("=" * 70)
print("Server ready for connections...")
print("=" * 70)

# For direct execution (testing)
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))

    print(f"\nStarting HTTP server on 0.0.0.0:{port}")
    print(f"Try:")
    print(f"  curl http://localhost:{port}/")
    print(f"  curl http://localhost:{port}/health")
    print(f"  curl -X POST http://localhost:{port}/mcp/ -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' -d '{{...}}'\n")

    # Binding to 0.0.0.0 is REQUIRED by Cloud Run: the container must accept
    # connections from the Cloud Run proxy on any interface inside the isolated
    # container network. External access is controlled by Cloud Run ingress, not by this bind.
    uvicorn.run(
        app,
        # Cloud Run requires an all-interface container bind; ingress controls exposure.
        host=os.getenv("HOST", "0.0.0.0"),  # nosec B104  # NOSONAR
        port=port,
        log_level="info"
    )

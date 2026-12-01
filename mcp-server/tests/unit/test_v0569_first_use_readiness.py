"""v0.5.69 "First-Use Readiness" regression coverage.

From the external first-time-user test of 1 December 2026 and RNA's production
baseline the same day: CS truncated on ordinary first-use input because its
hidden reasoning (747-1,789 tokens) competed with visible output inside a
~3.3k-3.7k Groq completion reservation. The shortest input truncated, so the
driver is reasoning demand, not input length.

Covers:
  A-1  hosted CS runs gpt-oss with LOW reasoning effort; nothing else changes.
  A-2  a truncated stage gives the founder a step they can take.
  A-3  responses and /health carry the Cloud Run revision.
  F-5  the contained template tools say so in their MCP descriptions.
  F-3  Z's prompt example no longer teaches contradictory jurisdictions or
       offers past deadlines.
"""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastmcp import Client

import verifimind_mcp.server as server_module
from verifimind_mcp.llm.provider import GroqProvider
from verifimind_mcp.utils.synthesis import (
    TRUNCATION_NEXT_STEP,
    apply_truncation_guidance,
)


def _groq_response(text='{"ok": true}'):
    response = MagicMock()
    response.choices = [MagicMock()]
    response.choices[0].message.content = text
    response.choices[0].finish_reason = "stop"
    response.usage.prompt_tokens = 10
    response.usage.completion_tokens = 5
    response.usage.total_tokens = 15
    return response


async def _captured_create_kwargs(provider):
    captured = {}

    async def fake_create(**kwargs):
        captured.update(kwargs)
        return _groq_response()

    provider.client = MagicMock()
    provider.client.chat.completions.create = AsyncMock(side_effect=fake_create)
    await provider.generate("short prompt", max_tokens=4096)
    return captured


# --- A-1: reasoning effort ------------------------------------------------------

@pytest.mark.asyncio
async def test_reasoning_effort_is_sent_for_gpt_oss_when_configured(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    kwargs = await _captured_create_kwargs(
        GroqProvider(model="openai/gpt-oss-120b", reasoning_effort="low"))
    assert kwargs["extra_body"] == {"reasoning_effort": "low"}


@pytest.mark.asyncio
async def test_reasoning_effort_is_not_sent_by_default(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    kwargs = await _captured_create_kwargs(GroqProvider(model="openai/gpt-oss-120b"))
    assert "extra_body" not in kwargs


@pytest.mark.asyncio
async def test_reasoning_effort_is_not_sent_to_models_that_do_not_take_it(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    kwargs = await _captured_create_kwargs(
        GroqProvider(model="qwen/qwen3.8-27b", reasoning_effort="low"))
    assert "extra_body" not in kwargs


def test_unknown_reasoning_effort_value_is_dropped(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    assert GroqProvider(reasoning_effort="max").reasoning_effort is None


def test_hosted_cs_gets_low_effort_and_z_keeps_the_default(monkeypatch):
    from verifimind_mcp import config_helper

    monkeypatch.setenv("GROQ_API_KEY", "gsk_test")
    for name in ("CS_AGENT_PROVIDER", "Z_AGENT_PROVIDER", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    cs = config_helper.get_agent_provider("CS")
    z = config_helper.get_agent_provider("Z")
    assert isinstance(cs, GroqProvider) and cs.reasoning_effort == "low"
    assert isinstance(z, GroqProvider) and z.reasoning_effort is None


# --- A-2: truncation guidance ---------------------------------------------------

def _degraded_summary():
    return {"next_steps": ["Repeat the incomplete Trinity checks before proceeding.",
                           "Talk to five cafe owners.", "Price the pilot."]}


def test_truncated_stage_gets_plain_retry_first_guidance():
    summary = _degraded_summary()
    changed = apply_truncation_guidance(
        summary, {"CS": {"error_code": "PROVIDER_OUTPUT_TRUNCATED"}})
    assert changed is True
    assert summary["next_steps"][0] == TRUNCATION_NEXT_STEP
    assert "again" in TRUNCATION_NEXT_STEP and "shorten" in TRUNCATION_NEXT_STEP
    assert TRUNCATION_NEXT_STEP.index("again") < TRUNCATION_NEXT_STEP.index("shorten")
    assert "often" not in TRUNCATION_NEXT_STEP  # retry success was never measured (T S215)
    assert "Repeat the incomplete Trinity checks before proceeding." not in summary["next_steps"]
    assert len(summary["next_steps"]) <= 3


def test_other_stage_failures_keep_the_existing_guidance():
    summary = _degraded_summary()
    changed = apply_truncation_guidance(summary, {"CS": {"error_code": "PROVIDER_RATE_LIMITED"}})
    assert changed is False
    assert summary == _degraded_summary()


def test_truncation_guidance_tolerates_missing_inputs():
    assert apply_truncation_guidance(None, {"CS": {"error_code": "PROVIDER_OUTPUT_TRUNCATED"}}) is False
    assert apply_truncation_guidance({"next_steps": []}, None) is False


# --- A-3: revision identity -----------------------------------------------------

def test_responses_carry_the_cloud_run_revision_when_present(monkeypatch):
    monkeypatch.setenv("K_REVISION", "verifimind-mcp-server-00999-abc")
    assert server_module.wrap_response({})["_server_revision"] == "verifimind-mcp-server-00999-abc"
    monkeypatch.delenv("K_REVISION")
    assert "_server_revision" not in server_module.wrap_response({})


def test_health_reports_the_revision(monkeypatch):
    import http_server
    from starlette.testclient import TestClient

    monkeypatch.setenv("K_REVISION", "verifimind-mcp-server-00999-abc")
    body = TestClient(http_server.app).get("/health").json()
    assert body["revision"] == "verifimind-mcp-server-00999-abc"
    monkeypatch.delenv("K_REVISION")
    assert TestClient(http_server.app).get("/health").json()["revision"] is None


# --- F-5: contained template tools say so -----------------------------------------

@pytest.mark.asyncio
async def test_contained_template_tools_are_marked_unavailable_to_mcp_clients():
    async with Client(server_module.create_http_server()) as client:
        tools = {t.name: t for t in await client.list_tools()}
    for name in ("register_custom_template", "import_template_from_url"):
        description = tools[name].description or ""
        assert description.startswith("TEMPORARILY UNAVAILABLE (security maintenance)"), name
        assert "generated ID" not in description


@pytest.mark.asyncio
async def test_run_full_trinity_no_longer_asks_for_a_detailed_description():
    async with Client(server_module.create_http_server()) as client:
        tools = {t.name: t for t in await client.list_tools()}
    schema = json.dumps(tools["run_full_trinity"].inputSchema)
    description = (tools["run_full_trinity"].description or "") + schema
    assert "Detailed description of the concept" not in description
    assert "few sentences" in description


# --- F-3: Z prompt example ---------------------------------------------------------

def test_z_prompt_example_has_no_contradictory_jurisdictions_or_past_deadlines():
    from pathlib import Path

    source = (Path(server_module.__file__).parent / "models" / "concepts.py").read_text(encoding="utf-8")
    assert '"jurisdiction_detected": ["EU", "US", "ASEAN", "Global"]' not in source
    assert '"tier_4_asean": []' not in source
    # Effective dates stay as facts, but no passed date may be offered as "upcoming".
    assert "Flag upcoming compliance deadlines" not in source
    assert "EU Article 50: Aug 2, 2026" not in source
    assert "in force or still upcoming as of today's date" in source
    # T S215: SB 26-189 (signed 2026-05-14) repeals and re-enacts SB 24-205; no June 2026 Colorado date.
    assert "June 30, 2026" not in source
    assert "SB 26-189" in source and "January 1, 2027" in source
    assert "Jurisdictions ADD UP" in source
    assert "every detected jurisdiction has a non-empty tier" in source


# --- A-2 end to end: a truncated CS stage inside run_full_trinity -----------------

@pytest.mark.asyncio
async def test_truncated_cs_in_a_full_trinity_run_shows_the_plain_guidance(monkeypatch):
    from verifimind_mcp import config_helper
    from verifimind_mcp.agents import CSAgent, XAgent, ZAgent

    from .mcp_tool_harness import call
    from .test_v0558_trinity_traceability import _NamedProvider, _real_results

    x_result, z_result, _ = _real_results()
    providers = {
        "X": _NamedProvider("gemini/gemini-3.5-flash-lite"),
        "Z": _NamedProvider("groq/openai/gpt-oss-120b"),
        "CS": _NamedProvider("groq/openai/gpt-oss-120b"),
    }
    monkeypatch.setattr(config_helper, "get_agent_provider",
                        lambda agent_id, _ctx=None: providers[agent_id])

    async def x_analyze(_self, _concept, _prior=None, _metrics=None):
        return x_result

    async def z_analyze(_self, _concept, _prior=None, _metrics=None):
        return z_result

    async def cs_analyze(_self, _concept, _prior=None, _metrics=None):
        exc = ValueError("Groq response truncated before completion "
                         "(model=openai/gpt-oss-120b, finish_reason=length).")
        exc._completion_token_reservation = 3717
        exc._provider_reported_output_tokens = 3717
        raise exc

    monkeypatch.setattr(XAgent, "analyze", x_analyze)
    monkeypatch.setattr(ZAgent, "analyze", z_analyze)
    monkeypatch.setattr(CSAgent, "analyze", cs_analyze)
    monkeypatch.setattr(server_module, "persist_trinity_result", lambda *a, **k: None)

    payload = await call(server_module.create_http_server(), "run_full_trinity", {
        "concept_name": "Medicine reminder for seniors",
        "concept_description": "A reminder app for older adults.",
        "save_to_history": False,
    })

    assert payload["_stage_errors"]["CS"]["error_code"] == "PROVIDER_OUTPUT_TRUNCATED"
    founder = payload["synthesis"]["founder_summary"]
    assert founder["next_steps"][0] == TRUNCATION_NEXT_STEP
    assert founder["score_plain"] == "Score unavailable"
    assert founder["verdict"].startswith("NEEDS HUMAN REVIEW")

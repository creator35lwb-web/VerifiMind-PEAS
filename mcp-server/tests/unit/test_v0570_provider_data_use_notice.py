"""v0.5.70 "Provider Data-Use Notice" regression coverage.

Privacy Policy v2.8 discloses how the hosted inference providers' own terms treat
submitted content: the hosted Gemini key is on Google's unpaid tier, whose terms
let Google use content to improve its products and let human reviewers read it;
Groq's terms bar training without permission and allow up to 30 days of
reliability/abuse logging by default, which the hosted Groq account has turned
off with Zero Data Retention since 2026-12-03. It gives users in the EEA,
Switzerland and the UK notice that the hosted service uses that unpaid tier and
does not restrict access by region. It also tells users that BYOK applies stage
by stage: a key for one Trinity stage leaves the other two on the hosted
defaults.

These tests bind four things:
  * the disclosure sits in the operative Section 7 (and its Malay mirror), not only
    in a Changes note;
  * the notice's routing claims ("Gemini runs X; Groq runs Z and CS with a Gemini
    fallback") match the hosted routing configuration, so a release that moves a
    stage to another provider cannot ship without rewriting the notice;
  * the notice's BYOK claims match per-stage provider resolution in
    run_full_trinity, so the advice cannot again promise more than a key for one
    stage delivers (CTO review of head 968c6abd, 2026-12-03);
  * Terms cite the Privacy Policy version that is actually served.
"""

import re
from html import escape

import pytest

from verifimind_mcp.config_helper import (
    AGENT_PROVIDER_DEFAULTS,
    VALID_BYOK_PROVIDERS,
    create_ephemeral_provider,
)
from verifimind_mcp.pages import get_privacy_page
from verifimind_mcp.policies import (
    PRIVACY_POLICY,
    PRIVACY_POLICY_VERSION,
    TERMS_AND_CONDITIONS,
    TERMS_VERSION,
)

from .mcp_tool_harness import call


def _flat(text):
    """Normalize prose wrapping without weakening exact-wording assertions."""
    return " ".join(text.split())


def _privacy_parts():
    privacy = _flat(PRIVACY_POLICY)
    english, malay = privacy.split("12. NOTIS PERLINDUNGAN DATA PERIBADI", 1)
    section7 = english.split("7. PROCESSORS AND DISCLOSURE", 1)[1].split(
        "8. YOUR RIGHTS AND PRIVATE REQUEST CHANNEL", 1
    )[0]
    changes_en = english.split("11. CHANGES", 1)[1]
    malay_body, malay_changes = malay.split("KESELAMATAN, KUKI DAN PERUBAHAN", 1)
    malay_processors = malay_body.split("PEMPROSES DAN PENZAHIRAN", 1)[1].split(
        "HAK DAN SALURAN PERMINTAAN PERIBADI", 1
    )[0]
    return section7, changes_en, malay_processors, malay_changes


def _choice_and_region_paragraphs():
    """The user-choice paragraph and the regional paragraph, English then Malay."""
    section7, _, malay_processors, _ = _privacy_parts()
    choices_en, region_en = section7.split(
        "These are the providers' own published terms", 1
    )[1].split("USERS IN THE EUROPEAN ECONOMIC AREA, SWITZERLAND, OR THE UNITED KINGDOM", 1)
    region_en = region_en.split("If you choose BYOK", 1)[0]
    choices_ms, region_ms = malay_processors.split(
        "Ini ialah terma yang diterbitkan oleh penyedia sendiri", 1
    )[1].split("PENGGUNA DI KAWASAN EKONOMI EROPAH (EEA), SWITZERLAND ATAU UNITED KINGDOM", 1)
    region_ms = region_ms.split("Jika anda memilih BYOK", 1)[0]
    return choices_en, region_en, choices_ms, region_ms


def test_versions_are_the_v0570_pair():
    assert PRIVACY_POLICY_VERSION == "2.8"
    assert TERMS_VERSION == "2.7"


def test_section7_discloses_google_unpaid_tier_use_and_human_review():
    section7, _, _, _ = _privacy_parts()
    for phrase in (
        "Gemini runs the X stage (consult_agent_x and the X step of run_full_trinity)",
        "Google's unpaid (free) Gemini API tier",
        "to provide, improve, and develop Google products and services and "
        "machine-learning technologies",
        "human reviewers may read, annotate, and process the inputs and outputs",
        "that does not remove anything you write in the prompt itself",
        "sensitive, confidential, or personal information not be submitted",
    ):
        assert phrase in section7, phrase


def test_section7_states_groq_training_bar_and_logging_window():
    section7, _, _, _ = _privacy_parts()
    assert "Groq runs Z and CS, with the Gemini fallback described above" in section7
    assert (
        "does not permit Groq to use inputs or outputs to train or fine-tune models "
        "without the customer's explicit permission or instruction"
    ) in section7
    # Groq's own wording carries a legal-retention exception; the notice must not
    # state the 30-day window more favourably than Groq does.
    assert "for up to 30 days unless the law requires longer" in section7
    # Zero Data Retention is a console setting outside this code (turned on by the
    # maintainer on 2026-12-03; Global and Inference ZDR both shown "Enabled").
    # Nothing here can detect it being switched off: if it ever is, change this
    # notice first.
    assert (
        "Since December 3, 2026, Groq's Zero Data Retention setting has been on for "
        "the Groq account the hosted service uses"
    ) in section7
    assert (
        "Groq states that it does not retain inputs or outputs for system "
        "reliability or abuse monitoring"
    ) in section7
    assert (
        "Groq's agreement still allows processing needed to provide the service or "
        "to comply with the law"
    ) in section7
    for overclaim in ("Groq does not retain any", "never stores", "no data is retained"):
        assert overclaim not in section7


def test_section7_names_the_terms_it_relies_on():
    section7, _, _, _ = _privacy_parts()
    assert "Gemini API Additional Terms of Service, effective March 23, 2026" in section7
    assert "Groq Services Agreement, last modified June 22, 2026" in section7
    assert "we do not control them" in section7


# CTO review of head 968c6abd (2026-12-03): "use BYOK, or self-host" promised more
# than a key for one Trinity stage delivers. The other stages stay on the hosted
# defaults, and a self-hosted unpaid Gemini key is under Google's unpaid terms too.
_SUPERSEDED_ADVICE = (
    "use BYOK with a provider account and settings you choose, or self-host",
    "use BYOK with your own provider account, or self-host",
    "gunakan BYOK dengan akaun dan tetapan penyedia pilihan anda, atau mengehos sendiri",
    "gunakan BYOK dengan akaun penyedia anda sendiri, atau mengehos sendiri",
)


def test_user_choices_say_byok_applies_stage_by_stage():
    choices_en, _, choices_ms, _ = _choice_and_region_paragraphs()
    for phrase in (
        "leave it out of the prompt, or choose a provider and plan with suitable "
        "data terms for every stage you use, including any fallback",
        "BYOK applies stage by stage: a stage runs on your provider account only "
        "when it receives your own API key",
        "In run_full_trinity, a key passed as the general api_key covers all three "
        "stages",
        "a key supplied for just one stage (x_api_key, z_api_key or cs_api_key) "
        "leaves the other two on the hosted defaults above",
        "hosted X uses Google's unpaid tier, and hosted Z or CS can use it through "
        "the fallback",
        "Naming a cloud provider without its API key leaves that stage on the "
        "hosted default",
        "If you self-host, the same choice applies to the provider keys and plans "
        "you configure, including for the Gemini fallback",
    ):
        assert phrase in choices_en, phrase
    for phrase in (
        "jangan masukkannya dalam arahan, atau pilih penyedia dan pelan dengan terma "
        "data yang sesuai bagi setiap ejen yang anda gunakan, termasuk sebarang "
        "sandaran",
        "BYOK terpakai mengikut ejen: sesuatu ejen hanya berjalan pada akaun "
        "penyedia anda apabila ia menerima kunci API anda sendiri",
        "Dalam run_full_trinity, kunci yang dihantar sebagai api_key umum meliputi "
        "ketiga-tiga ejen",
        "kunci untuk satu ejen sahaja (x_api_key, z_api_key atau cs_api_key) "
        "membiarkan dua ejen lain pada tetapan lalai hos di atas",
        "ejen X hos menggunakan tahap tanpa bayaran Google, dan ejen Z atau CS hos "
        "boleh menggunakannya melalui sandaran",
        "Menamakan penyedia awan tanpa kunci API-nya membiarkan ejen itu pada "
        "tetapan lalai hos",
        "Jika anda mengehos sendiri, pilihan yang sama terpakai pada kunci dan pelan "
        "penyedia yang anda konfigurasikan, termasuk bagi sandaran Gemini",
    ):
        assert phrase in choices_ms, phrase
    privacy = _flat(PRIVACY_POLICY)
    for superseded in _SUPERSEDED_ADVICE:
        assert superseded not in privacy, superseded


def test_region_notice_is_explicit_and_does_not_claim_a_restriction():
    section7, _, _, _ = _privacy_parts()
    _, region_en, _, _ = _choice_and_region_paragraphs()
    assert "USERS IN THE EUROPEAN ECONOMIC AREA, SWITZERLAND, OR THE UNITED KINGDOM" in section7
    assert "Google's terms require developers to use its paid services" in region_en
    assert "does not restrict access by region" in region_en
    # Name every hosted stage that can reach the unpaid tier, not only X.
    assert (
        "applies to the X stage of your hosted runs, and to Z or CS if they fall "
        "back to Gemini"
    ) in region_en
    assert (
        "choose a provider and plan with suitable data terms for every stage you "
        "use, including any fallback, as described above"
    ) in region_en
    assert "The same applies if you self-host" in region_en
    # Notice only (maintainer decision, 2026-12-02): the policy must not claim a block
    # it does not apply.
    for overclaim in ("not available in the European", "blocked in", "we restrict access"):
        assert overclaim not in section7


def test_malay_mirror_carries_the_same_disclosures():
    _, _, malay_processors, _ = _privacy_parts()
    _, _, _, region_ms = _choice_and_region_paragraphs()
    for phrase in (
        "CARA TERMA PENYEDIA HOS MENGENDALIKAN KANDUNGAN ANDA",
        "Gemini menjalankan ejen X",
        "tahap tanpa bayaran (percuma) API Gemini Google",
        "teknologi pembelajaran mesin Google",
        "pengulas manusia boleh membaca, menganotasi dan memproses",
        "maklumat sensitif, sulit atau peribadi tidak dihantar",
        "melatih atau menala halus model",
        "sehingga 30 hari melainkan undang-undang memerlukan tempoh lebih lama",
        "Sejak 3 Disember 2026, tetapan Pengekalan Data Sifar (Zero Data Retention) Groq",
        "masih membenarkan pemprosesan yang perlu untuk menyediakan perkhidmatan",
        "KAWASAN EKONOMI EROPAH (EEA), SWITZERLAND ATAU UNITED KINGDOM",
        "di bawah perkhidmatan berbayar, Google tidak menggunakan arahan atau respons",
        "tidak menyekat akses mengikut rantau",
    ):
        assert phrase in malay_processors, phrase
    for phrase in (
        "terpakai pada ejen X dalam larian hos anda, dan pada Z atau CS jika ia "
        "menggunakan sandaran Gemini",
        "bagi setiap ejen yang anda gunakan, termasuk sebarang sandaran, seperti "
        "yang diterangkan di atas",
        "Perkara yang sama terpakai jika anda mengehos sendiri",
    ):
        assert phrase in region_ms, phrase


def test_changes_sections_name_the_correction_and_keep_v27_history():
    _, changes_en, _, malay_changes = _privacy_parts()
    assert "v2.8 corrects that omission" in changes_en
    assert "It also records that Groq's Zero Data Retention setting has been on" in changes_en
    assert "It does not change what is processed, by whom, or where" in changes_en
    assert "Previous revision (v2.7, October 15, 2026):" in changes_en
    assert "v2.8 membetulkan ketinggalan itu" in malay_changes
    assert "Semakan terdahulu (v2.7, 15 Oktober 2026):" in malay_changes


def test_notice_routing_claims_match_the_hosted_routing_config():
    # If this fails, a release changed which hosted provider runs a stage. Rewrite
    # Privacy Section 7 (English and Malay) to match before changing this test.
    assert AGENT_PROVIDER_DEFAULTS["X"]["recommended"] == "gemini"
    for agent in ("Z", "CS"):
        assert AGENT_PROVIDER_DEFAULTS[agent]["recommended"] == "groq"
        assert AGENT_PROVIDER_DEFAULTS[agent]["fallback"] == "gemini"


# The cloud providers BYOK accepts. Ollama and the test provider "mock" need no key.
_CLOUD_BYOK_PROVIDERS = ("gemini", "groq", "openai", "anthropic", "cerebras", "mistral")


def test_naming_a_cloud_provider_without_its_key_keeps_the_hosted_default():
    # Notice: "Naming a cloud provider without its API key leaves that stage on the
    # hosted default." None tells the caller to use the server default.
    assert set(_CLOUD_BYOK_PROVIDERS) == VALID_BYOK_PROVIDERS - {"ollama", "mock"}
    for provider in _CLOUD_BYOK_PROVIDERS:
        assert create_ephemeral_provider(provider, None, "X") is None, provider


class _StubProvider:
    """Stands in for a provider: no network and no generation."""

    def __init__(self, api_key=None, model=None, name="caller-stub"):
        self.name = name

    def get_model_name(self):
        return self.name


@pytest.fixture(scope="module")
def app():
    from verifimind_mcp import server as server_mod
    return server_mod.create_http_server()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("byok_args", "hosted_stages"),
    [
        # "a key supplied for just one stage ... leaves the other two on the
        # hosted defaults above"
        ({"z_api_key": "gsk_caller_stage_key"}, ["X", "CS"]),
        # "a key passed as the general api_key covers all three stages"
        ({"api_key": "gsk_caller_general_key"}, []),
        # "Naming a cloud provider without its API key leaves that stage on the
        # hosted default"
        ({"x_provider": "openai"}, ["X", "Z", "CS"]),
    ],
    ids=["one-stage-key", "general-key", "provider-without-key"],
)
async def test_notice_byok_claims_match_trinity_per_stage_resolution(
    app, monkeypatch, byok_args, hosted_stages
):
    from verifimind_mcp import config_helper
    from verifimind_mcp import llm as llm_module

    hosted = []

    def _record_hosted(agent_id, _ctx=None):
        hosted.append(agent_id)
        return _StubProvider(name="hosted-default")

    # A gsk_ key resolves to Groq; the stub keeps the call offline.
    monkeypatch.setattr(llm_module, "GroqProvider", _StubProvider)
    monkeypatch.setattr(config_helper, "get_agent_provider", _record_hosted)
    await call(app, "run_full_trinity", {
        "concept_name": "byok-per-stage-notice-probe",
        "concept_description": "Checks which stages fall back to the hosted defaults.",
        **byok_args,
    })
    assert hosted == hosted_stages


def test_terms_cite_the_served_privacy_version_only():
    terms = _flat(TERMS_AND_CONDITIONS)
    body, changes = terms.split("14. CONTACT AND CHANGES", 1)
    cited = re.findall(r"Privacy Policy v(\d+\.\d+)", body)
    assert cited
    assert set(cited) == {PRIVACY_POLICY_VERSION}
    assert f"you accept these Terms v{TERMS_VERSION} and the Privacy Policy v{PRIVACY_POLICY_VERSION}" in body
    assert "how each hosted provider's own terms treat submitted content" in body
    assert "Previous revision (v2.6, October 15, 2026):" in changes


def test_browser_privacy_page_renders_the_disclosure():
    page = _flat(get_privacy_page())
    for phrase in (
        "human reviewers may read, annotate, and process the inputs and outputs",
        "pengulas manusia boleh membaca, menganotasi dan memproses",
        "BYOK applies stage by stage: a stage runs on your provider account only "
        "when it receives your own API key",
        "BYOK terpakai mengikut ejen: sesuatu ejen hanya berjalan pada akaun "
        "penyedia anda apabila ia menerima kunci API anda sendiri",
        "and to Z or CS if they fall back to Gemini",
        "dan pada Z atau CS jika ia menggunakan sandaran Gemini",
    ):
        assert escape(phrase) in page, phrase

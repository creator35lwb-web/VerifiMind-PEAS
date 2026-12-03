"""v0.5.70 "Provider Data-Use Notice" regression coverage.

Privacy Policy v2.8 discloses how the hosted inference providers' own terms treat
submitted content: the hosted Gemini key is on Google's unpaid tier, whose terms let
Google use content to improve its products and let human reviewers read it; Groq's
terms bar training without permission and allow up to 30 days of reliability/abuse
logging by default, which the hosted Groq account has turned off with Zero Data
Retention since 2026-12-03. It also gives users in the EEA, Switzerland and the UK notice that the
hosted service uses that unpaid tier and does not restrict access by region.

These tests bind three things:
  * the disclosure sits in the operative Section 7 (and its Malay mirror), not only
    in a Changes note;
  * the notice's routing claims ("Gemini runs X; Groq runs Z and CS with a Gemini
    fallback") match the hosted routing configuration, so a release that moves a
    stage to another provider cannot ship without rewriting the notice;
  * Terms cite the Privacy Policy version that is actually served.
"""

import re
from html import escape

from verifimind_mcp.config_helper import AGENT_PROVIDER_DEFAULTS
from verifimind_mcp.pages import get_privacy_page
from verifimind_mcp.policies import (
    PRIVACY_POLICY,
    PRIVACY_POLICY_VERSION,
    TERMS_AND_CONDITIONS,
    TERMS_VERSION,
)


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


def test_section7_names_the_terms_it_relies_on_and_the_user_choices():
    section7, _, _, _ = _privacy_parts()
    assert "Gemini API Additional Terms of Service, effective March 23, 2026" in section7
    assert "Groq Services Agreement, last modified June 22, 2026" in section7
    assert "we do not control them" in section7
    assert "use BYOK with a provider account and settings you choose" in section7


def test_region_notice_is_explicit_and_does_not_claim_a_restriction():
    section7, _, _, _ = _privacy_parts()
    assert "USERS IN THE EUROPEAN ECONOMIC AREA, SWITZERLAND, OR THE UNITED KINGDOM" in section7
    assert (
        "Google's terms require developers to use its paid services" in section7
    )
    assert "does not restrict access by region" in section7
    assert "use BYOK with your own provider account, or self-host" in section7
    # Notice only (maintainer decision, 2026-12-02): the policy must not claim a block
    # it does not apply.
    for overclaim in ("not available in the European", "blocked in", "we restrict access"):
        assert overclaim not in section7


def test_malay_mirror_carries_the_same_disclosures():
    _, _, malay_processors, _ = _privacy_parts()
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
    page = get_privacy_page()
    assert escape("human reviewers may read, annotate, and process the inputs and outputs") in _flat(page)
    assert escape("pengulas manusia boleh membaca, menganotasi dan memproses") in _flat(page)

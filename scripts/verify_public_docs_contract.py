#!/usr/bin/env python3
"""Fail closed when current public documentation contradicts its authority map."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "wiki"
README_PATH = "README.md"
CHANGELOG_PATH = "CHANGELOG.md"
SERVER_STATUS_PATH = "SERVER_STATUS.md"
DEPLOY_COMMAND_PATH = ".claude/commands/verifimind-deploy.md"
FEATURES_PATH = "MCP_SERVER_FEATURES.md"
ROADMAP_PATH = "ROADMAP.md"
PUBLIC_STATEMENTS_PAGE = "Public-Statements.md"
TRINITY_STATEMENT_PAGE = "Statement-001-Trinity-Integrity.md"
HOME_PAGE = "Home.md"
LINK_SKIP = "skip"
LINK_LOCAL = "local"
LINK_EXTERNAL_URI = "external-uri"
LINK_INSECURE_URI = "insecure-uri"
LINK_MALFORMED_URI = "malformed-uri"
INSECURE_URI_SCHEMES = frozenset(("http", "ftp"))
# v0.5.66 (runtime currency) made ONE post-deploy Trinity run, recorded as
# observed (X real, Z real, CS unavailable; partial). The contract binds the
# one-run qualifier on every truth surface and rejects any generalisation to
# reliability. v0.5.65 made no run; its CHANGELOG section must keep saying so.
V0566_ONE_RUN = "run is not a reliability figure"
V0566_RUN_AS_OBSERVED = "X real, Z real, CS unavailable"
V0565_NO_TRINITY_RUN = "no post-deploy Trinity run was made for v0.5.65"
V0565_ATTRIBUTED_RUN = r"X/Z/CS = real/real/real"
# v0.5.68 (security currency) made ONE post-deploy Trinity run, recorded as
# observed (X real, Z real, CS real; full). A full run is not a reliability
# figure either, so the same one-run qualifier stays bound.
V0568_RUN_AS_OBSERVED = "X real, Z real, CS real"
# v0.5.69 (first-use readiness) made FOUR post-deploy Trinity runs, recorded
# as observed: three full and one partial (Z rate-limited). Four observations
# are not a reliability figure either.
REL_V0569 = "https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.69"
V0569_RUNS_QUALIFIER = "four observations, not a reliability figure"
V0569_PARTIAL_AS_OBSERVED = "Z unavailable after a Groq rate limit"
# The CTO review (2 Dec 2026) found the v0.5.68 spare-token range misprinted
# as 80–620; the measured range is 0–879, and the wrong figure must not return
# as a measurement.
V0569_WRONG_BASELINE_RANGE = r"rose from 80–620"
# v0.5.70 (provider data-use notice) changed policy text only, so no
# post-deploy Trinity run was made; its record says so instead of borrowing
# the v0.5.69 runs, which stay recorded as four observations. Release v0.5.70
# published Registry 3.47.0 before this conversion was written.
REL_V0570 = "https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.70"
V0570_NO_TRINITY_RUN = "no post-deploy Trinity run was made for v0.5.70"
# Privacy v2.8 says BYOK applies stage by stage. The status surfaces must say
# the same, and the advice the CTO review withdrew (a key for one stage does
# not move the other stages off the hosted defaults) must not return.
V0570_PER_STAGE_BYOK = "BYOK applies stage by stage"
V0570_SUPERSEDED_ADVICE = r"use BYOK with (?:a|your own) provider account(?: and settings you choose)?, or self-host"
V0570_POLICY_LINKS = "[Terms](https://verifimind.ysenseai.org/terms) (v2.7) and [Privacy Policy](https://verifimind.ysenseai.org/privacy) (v2.8)"
V0570_SUPERSEDED_POLICY_LINKS = r"\[Terms\]\([^)]*\) \(v2\.6\) and \[Privacy Policy\]\([^)]*\) \(v2\.7\)"
# v0.5.71 (dependency currency) changed pinned dependencies only, so no
# post-deploy Trinity run was made; the four v0.5.69 runs stay the most recent
# post-deploy observations. Release v0.5.71 published Registry 3.48.0 before
# this conversion was written. Advisory GHSA-2c3j-qwxw-7hg9 names the served
# Authlib 1.9.11 in both its affected range and its patched field; the record
# keeps naming it until the review before any OAuth activation settles it.
REL_V0571 = "https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.71"
V0571_NO_TRINITY_RUN = "no post-deploy Trinity run was made for v0.5.71"
V0571_OPEN_ADVISORY = "GHSA-2c3j-qwxw-7hg9"
# v0.5.72 (BYOK catalogue refresh) changed the advisory BYOK model list only,
# so no post-deploy Trinity run was made; the four v0.5.69 runs stay the most
# recent post-deploy observations. Release v0.5.72 published Registry 3.49.0
# before this conversion was written. The Cerebras limitation it resolved and
# the 90-day lapse dates it renewed must not return as current.
REL_V0572 = "https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.72"
V0572_NO_TRINITY_RUN = "no post-deploy Trinity run was made for v0.5.72"
V0572_RESOLVED_STATUS = r"still names\s+`llama-3\.3-70b`|lapse December 20 \(OpenAI\)"
# v0.5.73 (HTTPS redirect fix) changed the /mcp redirect and the advertised
# address only, so no post-deploy Trinity run was made; the four v0.5.69 runs
# stay the most recent post-deploy observations. Release v0.5.73 published
# Registry 3.50.0 before this conversion was written, and the candidate wording
# in the troubleshooting guide must not return.
REL_V0573 = "https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.73"
V0573_NO_TRINITY_RUN = "no post-deploy Trinity run was made for v0.5.73"
V0573_CANDIDATE_GUIDE = r"v0\.5\.73 candidate|On v0\.5\.72, our server responds"
# Privacy v2.7 / Terms v2.6 replaced the fixed October 20, 2026 date with a
# standing notice promise; the old date must not be presented as current.
REPLACED_DATE_AS_CURRENT = r"from \*\*October 20, 2026\*\*|from 20 Oct 2026"
STANDING_NOTICE_PROMISE = "at least 14 days in advance, and not before"
# The conversion that preceded the Release described it as pending; that
# wording must not survive the re-pin on any surface.
PENDING_RELEASE_CLAIM = (
    r"3\.42\.0 (?:is )?pending|Release v0\.5\.65: \*\*pending\*\*|pending at this\s+conversion"
    r"|3\.43\.0 (?:is )?pending|pending the v0\.5\.66 (?:GitHub )?Release|were\s+\*\*pending\*\* at this snapshot"
    # v0.5.68: the conversion before the Release said it "publishes" 3.45.0.
    r"|publishes\s+[*`]*3\.45\.0|3\.45\.0 publishes|goes from\s+3\.43\.0\s+to\s+3\.45\.0|still the live package"
    # v0.5.69: the conversion before the Release said 3.46.0 "follows" or "is published by" a Release still to come.
    r"|3\.46\.0 follow|3\.46\.0 is published by the v0\.5\.69|until then 3\.45\.0|maintainer publishes after this"
    # v0.5.70: the Release was published before this conversion, so no "follows" wording may appear.
    r"|3\.47\.0 follow|3\.47\.0 is published by the v0\.5\.70|until then 3\.46\.0"
    # v0.5.71: the Release was published before this conversion as well.
    r"|3\.48\.0 follow|3\.48\.0 is published by the v0\.5\.71|until then 3\.47\.0"
    # v0.5.72: the Release was published before this conversion as well.
    r"|3\.49\.0 follow|3\.49\.0 is published by the v0\.5\.72|until then 3\.48\.0"
    # v0.5.73: the Release was published before this conversion as well.
    r"|3\.50\.0 follow|3\.50\.0 is published by the v0\.5\.73|until then 3\.49\.0"
)
RELIABILITY_CLAIM = r"clean smoke|smoke(?: is| was)? clean|Trinity (?:is|remains|now) reliable|reliability (?:is )?(?:proven|established)"
failures: list[str] = []
checks = 0


def text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def require(relative: str, needle: str, label: str) -> None:
    global checks
    checks += 1
    if needle not in text(relative):
        failures.append(f"{relative}: missing {label}")


def forbid(relative: str, pattern: str, label: str) -> None:
    global checks
    checks += 1
    if re.search(pattern, text(relative), flags=re.IGNORECASE | re.MULTILINE):
        failures.append(f"{relative}: contains stale/unsafe {label}")


def classify_wiki_link(raw_target: str) -> tuple[str, str]:
    """Classify a Markdown target and return its local path when applicable."""
    stripped_target = raw_target.strip()
    target = unquote(stripped_target.split()[0].strip("<>")) if stripped_target else ""
    if not target or target.startswith("#"):
        return LINK_SKIP, ""

    try:
        parsed = urlsplit(target)
    except ValueError:
        return LINK_MALFORMED_URI, ""

    scheme = parsed.scheme.casefold()
    if scheme in INSECURE_URI_SCHEMES:
        return LINK_INSECURE_URI, ""
    if scheme or parsed.netloc:
        return LINK_EXTERNAL_URI, ""
    return LINK_LOCAL, parsed.path


def wiki_link_failure(page: str, raw_target: str) -> str | None:
    """Return one deterministic contract failure for a Wiki link, if any."""
    classification, local_target = classify_wiki_link(raw_target)
    if classification in {LINK_SKIP, LINK_EXTERNAL_URI}:
        return None
    if classification == LINK_INSECURE_URI:
        return f"wiki/{page}: insecure URI-scheme link {raw_target}"
    if classification == LINK_MALFORMED_URI:
        return f"wiki/{page}: malformed URI reference {raw_target}"

    if not local_target:
        return None
    if local_target.endswith(".md") or "/" in local_target:
        candidate = (WIKI / page).parent / local_target
    else:
        candidate = WIKI / f"{local_target}.md"
    if not candidate.exists():
        return f"wiki/{page}: broken local link {raw_target}"
    return None


# Clients that disable redirects need the canonical address in every setup example.
MCP_URL = "https://verifimind.ysenseai.org/mcp/"
for source in (
    "server.json",
    ".github/workflows/generate-mcp-config.yml",
    ".github/workflows/publish-mcp-registry.yml",
    "scripts/setup-mcp.sh",
):
    require(source, MCP_URL, "direct MCP endpoint")
    forbid(source, r"https?://verifimind\.ysenseai\.org/mcp(?=[\s\"']|$)", "MCP URL missing final slash")

# Concise public front door and release-bound truth.
require(README_PATH, "version-v0.5.73", "v0.5.73 badge")
require(README_PATH, "eb2a583f900591a104929a17937c85ff37c492b9", "exact v0.5.73 merge")
require(README_PATH, "92e71a95-36d1-42be-b2bb-1a0222cd82e1", "exact v0.5.73 build")
require(README_PATH, "verifimind-mcp-server-00530-hl8", "exact v0.5.73 release revision")
require(README_PATH, V0573_NO_TRINITY_RUN, "v0.5.73 no-run statement")
forbid("docs/MCP_Server_Troubleshooting_Guide.md", V0573_CANDIDATE_GUIDE, "v0.5.73 still described as a candidate")
require(README_PATH, V0569_RUNS_QUALIFIER, "four-run qualifier on the most recent runs")
require(README_PATH, V0570_PER_STAGE_BYOK, "per-stage BYOK wording")
require(README_PATH, V0570_POLICY_LINKS, "current policy versions")
forbid(README_PATH, V0570_SUPERSEDED_POLICY_LINKS, "superseded policy versions as current")
forbid(README_PATH, V0570_SUPERSEDED_ADVICE, "BYOK advice withdrawn in the v0.5.70 review")
forbid(README_PATH, RELIABILITY_CLAIM, "reliability generalised from a smoke run")
forbid(README_PATH, REPLACED_DATE_AS_CURRENT, "replaced registration date presented as current")
require(README_PATH, STANDING_NOTICE_PROMISE, "standing registration-notice promise")
# 3.50.0 was published by the v0.5.73 GitHub Release on 2026-12-18 (02:18 UTC),
# from the deployed merge itself; 3.44.0 was never published. Prior packages
# (3.44.0 included) and every interim "pending" or "publishes" wording are
# forbidden below.
require(README_PATH, "MCP Registry package:** `3.50.0` — published by the [v0.5.73 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.73)", "live Registry identity bound to its Release link")
forbid(README_PATH, PENDING_RELEASE_CLAIM, "Release/Registry still described as pending")
forbid(SERVER_STATUS_PATH, PENDING_RELEASE_CLAIM, "Release/Registry still described as pending")
require(README_PATH, "13 defined / 8 active / 5 temporarily unavailable", "availability taxonomy")
require(README_PATH, "21345820", "MACP v2.5 version DOI")
require(README_PATH, "Multi-Agent Communication Protocol (MACP) v2.5 — Loop Engineering", "MACP v2.5 title")
require(README_PATH, "version   = {2.5.0}", "MACP v2.5 record version")
require(README_PATH, "/wiki", "Wiki textbook/playbook link")
forbid(README_PATH, r"v0\.6\.0--Beta|v0\.6\.0-Beta", "Beta-as-current marker")
forbid(README_PATH, r"creator35lwb-web/verifimind-genesis-mcp", "private Hub link")
forbid(README_PATH, r"\*\*Providers:\*\*\s*7\b", "conflated remote/local provider count")
forbid(
    README_PATH,
    r"ba02fd02|82444203-10d0|b434979e|e3ca9551-0292|00496-g7s|07b422f1|6b1216e9-94dc|00508-dj8|2685d4c7|50896a37-f06e|00513-klm|00514-dnc|ba9b20a6|da4c87ec-d836|00515-q9f|00516-48g|2903bb8d|019112d5-b6b8|00517-l2d|00518-pkp|5401b7a8-cb46|00523-pwq|00524-wvn|00525-6sr|1b4b72a9|b16fdf67-a01b|05790e2d-8923|00526-krk|def3db58|e5ba5302-2f9d|00527-6md|f6e60d83|1724e66f-3a66|00528-8t6|84e9d6d3|21a0772d-8623|00529-csx|MCP Registry package:\*\* `3\.(3[89]|4[0-9])\.0`",
    "prior release receipts",
)
forbid(
    README_PATH,
    r"After \[registering\]",
    "registration instruction while account features are in maintenance",
)
forbid(
    CHANGELOG_PATH,
    r"Deployed truth surfaces:[^\n]*\n\s*remain at v0\.5\.61",
    "v0.5.62 truth surfaces described as pre-deployment",
)

changelog_sections = re.split(
    r"(?=^## v0\.)",
    text(CHANGELOG_PATH),
    flags=re.IGNORECASE | re.MULTILINE,
)
changelog_current = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.73\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0572 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.72\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0571 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.71\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0570 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.70\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0569 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.69\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0568 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.68\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0567 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.67\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_v0566 = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.66\b", section, flags=re.IGNORECASE)
    ),
    "",
)
changelog_previous = next(
    (
        section
        for section in changelog_sections
        if re.match(r"^## v0\.5\.65\b", section, flags=re.IGNORECASE)
    ),
    "",
)
checks += 19
checks += 10
checks += 12
checks += 13
checks += 12
checks += 12
if not changelog_current:
    failures.append("CHANGELOG.md: current section is not v0.5.73")
if re.search(r"release candidate|not merged|not deployed|\(candidate\)", changelog_current, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.73 still described as a candidate")
for needle, label in (
    ("eb2a583f900591a104929a17937c85ff37c492b9", "exact v0.5.73 merge"),
    ("92e71a95-36d1-42be-b2bb-1a0222cd82e1", "exact v0.5.73 build"),
    ("sha256:9e962394de7b9843f6a2d0d92edbce622e7d4c0b68fd7d470638efb4c8a4a489", "exact v0.5.73 image digest"),
    ("verifimind-mcp-server-00530-hl8", "exact v0.5.73 release revision"),
    ("0a5c2a79", "CTO-reviewed head"),
    (V0573_NO_TRINITY_RUN, "no-run statement"),
    (REL_V0573, "link to the Release that published Registry 3.50.0"),
    ("b22c89c2bf94c87c86e043fb870a4fc2d3ab897f", "exact PR #433 merge"),
    ("ab6eec03-7883-454e-9d8d-82633036c7d3", "exact PR #433 build"),
    ("sha256:a2d890a68519e5d88fda38dfdc5b667c8b3c96dfaf00a3d3c7685b7aacd48a3b", "exact PR #433 image digest"),
    ("verifimind-mcp-server-00531-rgm", "exact PR #433 revision"),
    ("382b8572ed5ab239225eef0ac996eda9d521d914", "exact PR #436 merge"),
    ("fa97d231-af86-4227-a845-8efdac061c49", "exact PR #436 build"),
    ("sha256:a8420653f87cced22ea83f6ce48c2795924d3f023fd8646002800d167be97e35", "exact PR #436 image digest"),
    ("verifimind-mcp-server-00532-28h", "PR #436 revision that now serves"),
):
    if needle not in changelog_current:
        failures.append(f"CHANGELOG.md: v0.5.73 omits the {label}")
if re.search(RELIABILITY_CLAIM, changelog_current, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.73 generalises into reliability")
if re.search(r"^## v0\.5\.72\b", changelog_current, flags=re.IGNORECASE | re.MULTILINE):
    failures.append("CHANGELOG.md: current section includes the prior release")
if re.search(PENDING_RELEASE_CLAIM, changelog_current):
    failures.append("CHANGELOG.md: v0.5.73 Release/Registry still described as pending")
if not changelog_v0572:
    failures.append("CHANGELOG.md: the v0.5.72 section is missing")
if re.search(r"release candidate|not merged|not deployed|\(candidate\)", changelog_v0572, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.72 still described as a candidate")
for needle, label in (
    ("84e9d6d39488bc37441bc336be8fc956499b0cf7", "exact v0.5.72 merge"),
    ("21a0772d-8623-4fad-adea-25437d092573", "exact v0.5.72 build"),
    ("sha256:980c0b7bf41d3a174c437217098dd28932eb8e04c785403019d793af65cb9d3d", "exact v0.5.72 image digest"),
    ("verifimind-mcp-server-00529-csx", "exact v0.5.72 release revision"),
    ("4d8b2ea2", "CTO-reviewed head"),
    (V0572_NO_TRINITY_RUN, "no-run statement"),
    (REL_V0572, "link to the Release that published Registry 3.49.0"),
):
    if needle not in changelog_v0572:
        failures.append(f"CHANGELOG.md: v0.5.72 omits the {label}")
if re.search(RELIABILITY_CLAIM, changelog_v0572, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.72 generalises into reliability")
if re.search(r"^## v0\.5\.71\b", changelog_v0572, flags=re.IGNORECASE | re.MULTILINE):
    failures.append("CHANGELOG.md: the v0.5.72 section includes the prior release")
if re.search(PENDING_RELEASE_CLAIM, changelog_v0572):
    failures.append("CHANGELOG.md: v0.5.72 Release/Registry still described as pending")
if not changelog_v0571:
    failures.append("CHANGELOG.md: the v0.5.71 section is missing")
if re.search(r"release candidate|not merged|not deployed|\(candidate\)", changelog_v0571, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.71 still described as a candidate")
for needle, label in (
    ("f6e60d8329cb1bab5f9d5e7331f3deee9463aea2", "exact v0.5.71 merge"),
    ("1724e66f-3a66-4df9-8d64-061c1d6d26b8", "exact v0.5.71 build"),
    ("sha256:9a55a1bf6dea3c1d19030e84c2c7df0d4eaa8ca0cab4c11bb9f34d16ab5a0224", "exact v0.5.71 image digest"),
    ("verifimind-mcp-server-00528-8t6", "exact v0.5.71 release revision"),
    ("cf0f6a07", "CTO-reviewed head"),
    (V0571_NO_TRINITY_RUN, "no-run statement"),
    (V0571_OPEN_ADVISORY, "open Authlib advisory"),
    (REL_V0571, "link to the Release that published Registry 3.48.0"),
):
    if needle not in changelog_v0571:
        failures.append(f"CHANGELOG.md: v0.5.71 omits the {label}")
if re.search(RELIABILITY_CLAIM, changelog_v0571, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.71 generalises into reliability")
if re.search(r"^## v0\.5\.70\b", changelog_v0571, flags=re.IGNORECASE | re.MULTILINE):
    failures.append("CHANGELOG.md: the v0.5.71 section includes the prior release")
if re.search(PENDING_RELEASE_CLAIM, changelog_v0571):
    failures.append("CHANGELOG.md: v0.5.71 Release/Registry still described as pending")
if not changelog_v0570:
    failures.append("CHANGELOG.md: the v0.5.70 section is missing")
if re.search(r"release candidate|not merged|not deployed|\(candidate\)", changelog_v0570, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.70 still described as a candidate")
for needle, label in (
    ("def3db58c8a2e4a287be289577d35b19219811e3", "exact v0.5.70 merge"),
    ("e5ba5302-2f9d-4dc8-97c5-b964daf19935", "exact v0.5.70 build"),
    ("verifimind-mcp-server-00527-6md", "exact v0.5.70 release revision"),
    ("3f1137f7", "CTO-reviewed head"),
    (V0570_NO_TRINITY_RUN, "no-run statement"),
    (V0570_PER_STAGE_BYOK, "per-stage BYOK wording"),
    (REL_V0570, "link to the Release that published Registry 3.47.0"),
):
    if needle not in changelog_v0570:
        failures.append(f"CHANGELOG.md: v0.5.70 omits the {label}")
if re.search(RELIABILITY_CLAIM, changelog_v0570, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.70 generalises into reliability")
if re.search(r"^## v0\.5\.69\b", changelog_v0570, flags=re.IGNORECASE | re.MULTILINE):
    failures.append("CHANGELOG.md: the v0.5.70 section includes the prior release")
if re.search(PENDING_RELEASE_CLAIM, changelog_v0570):
    failures.append("CHANGELOG.md: v0.5.70 Release/Registry still described as pending")
if not changelog_v0569:
    failures.append("CHANGELOG.md: the v0.5.69 section is missing")
if re.search(r"release candidate|not merged|not deployed|\(candidate\)", changelog_v0569, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.69 still described as a candidate")
for needle, label in (
    ("bc700a58cdeafd7188f490cf507f27a80bae57e4", "exact v0.5.69 merge"),
    ("05790e2d-8923-43ca-b3d0-c4efe44952ab", "exact v0.5.69 build"),
    ("verifimind-mcp-server-00526-krk", "exact v0.5.69 release revision"),
    ("12799594", "CTO-reviewed head"),
    (V0569_RUNS_QUALIFIER, "four-run qualifier"),
    (V0569_PARTIAL_AS_OBSERVED, "partial run recorded as observed"),
    ("0–879", "corrected v0.5.68 spare-token range"),
):
    if needle not in changelog_v0569:
        failures.append(f"CHANGELOG.md: v0.5.69 omits the {label}")
if re.search(V0569_WRONG_BASELINE_RANGE, changelog_v0569) or re.search(RELIABILITY_CLAIM, changelog_v0569, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.69 repeats the corrected spare-token range or generalises its runs into reliability")
if re.search(r"^## v0\.5\.68\b", changelog_v0569, flags=re.IGNORECASE | re.MULTILINE):
    failures.append("CHANGELOG.md: the v0.5.69 section includes the prior release")
if f"{REL_V0569}" not in changelog_v0569:
    failures.append("CHANGELOG.md: v0.5.69 does not link the Release that published Registry 3.46.0")
if re.search(PENDING_RELEASE_CLAIM, changelog_v0569):
    failures.append("CHANGELOG.md: v0.5.69 Release/Registry still described as pending")
if "v0.5.68" not in changelog_v0568:
    failures.append("CHANGELOG.md: the v0.5.68 section is missing")
if re.search(r"release candidate|not merged|not deployed|\(candidate\)", changelog_v0568, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.68 still described as a candidate")
if "35ea615d491da1aa590ef89b839c1683dbc149be" not in changelog_v0568:
    failures.append("CHANGELOG.md: exact v0.5.68 merge is absent")
if "5401b7a8-cb46-4b22-8074-38933b0e9ce8" not in changelog_v0568:
    failures.append("CHANGELOG.md: exact v0.5.68 build is absent")
if "verifimind-mcp-server-00523-pwq" not in changelog_v0568:
    failures.append("CHANGELOG.md: exact v0.5.68 release revision is absent")
if "verifimind-mcp-server-00524-wvn" not in changelog_v0568:
    failures.append("CHANGELOG.md: v0.5.68 does not record the notice revision 00524-wvn")
if "verifimind-mcp-server-00525-6sr" not in changelog_v0568:
    failures.append("CHANGELOG.md: v0.5.68 does not record the PR #406 revision that now serves")
if "1b4b72a9bcfcec91d3193a4f16300b5f8dd75fb0" not in changelog_v0568:
    failures.append("CHANGELOG.md: exact PR #406 merge is absent")
if "b16fdf67-a01b-4895-a6fd-ad866f302f3f" not in changelog_v0568:
    failures.append("CHANGELOG.md: exact PR #406 build is absent")
if re.search(r"^## v0\.5\.67\b", changelog_v0568, flags=re.IGNORECASE | re.MULTILINE):
    failures.append("CHANGELOG.md: the v0.5.68 section includes the prior release")
if V0566_ONE_RUN not in changelog_v0568 or V0568_RUN_AS_OBSERVED not in changelog_v0568:
    failures.append("CHANGELOG.md: v0.5.68 does not record its one Trinity run as observed with the one-run qualifier")
if re.search(RELIABILITY_CLAIM, changelog_v0568, re.IGNORECASE):
    failures.append("CHANGELOG.md: v0.5.68 generalises a smoke run into reliability")
# The v0.5.68 Release published Registry 3.45.0 on 2026-11-06; its record
# links the Release and no longer describes the publication as ahead.
if "releases/tag/v0.5.68" not in changelog_v0568:
    failures.append("CHANGELOG.md: v0.5.68 does not link the Release that published Registry 3.45.0")
if re.search(PENDING_RELEASE_CLAIM, changelog_v0568):
    failures.append("CHANGELOG.md: v0.5.68 Release/Registry still described as pending")
# The v0.5.68 advisory record is a dated reading of three sources (CTO
# exact-head review, November 5, 2026): the omitted record must stay listed,
# and the withdrawn exhaustive count and pydantic sentence must not return.
if "not a complete inventory" not in changelog_v0568 or not re.search(
    r"^\| pydantic \| 2\.13\.5 \| 2\.14\.2 \|[^\n]*GHSA-3r8g-cqwr-jr29", changelog_v0568, re.MULTILINE
):
    failures.append("CHANGELOG.md: v0.5.68 advisory record is not dated and source-qualified, or its pydantic row omits GHSA-3r8g-cqwr-jr29")
if re.search(r"None of the sixteen is known|No type the three pydantic advisories concern|Published advisories that cover the old pin, all fixed", changelog_v0568):
    failures.append("CHANGELOG.md: v0.5.68 repeats a withdrawn advisory or exposure claim")
# A later record (read 2026-11-09) names the shipped Authlib 1.9.4: GHSA-f7j6-p4qx-gq99,
# Authlib 1.3.1 through 1.9.4, fixed in 1.9.5. The dated note must stay on both surfaces.
if "GHSA-f7j6-p4qx-gq99" not in changelog_v0568:
    failures.append("CHANGELOG.md: v0.5.68 omits the later Authlib record GHSA-f7j6-p4qx-gq99")
# Earlier records keep their own observed runs, and 3.44.0 stays unpublished.
if "2903bb8d3ec4a24e143b359d52b77920ffa8fe25" not in changelog_v0566 or V0566_ONE_RUN not in changelog_v0566 or V0566_RUN_AS_OBSERVED not in changelog_v0566:
    failures.append("CHANGELOG.md: the v0.5.66 record lost its merge or its one observed run")
if not re.search(r"3\.44\.0 was\s+never\s+published", changelog_v0567):
    failures.append("CHANGELOG.md: the v0.5.67 record still implies that 3.44.0 will be published")
if re.search(r"publishes\s+3\.45\.0", changelog_v0567):
    failures.append("CHANGELOG.md: the v0.5.67 record still describes 3.45.0 as unpublished")
if V0565_NO_TRINITY_RUN not in changelog_previous or re.search(V0565_ATTRIBUTED_RUN, changelog_previous):
    failures.append("CHANGELOG.md: the v0.5.65 section no longer states truthfully that it made no post-deploy Trinity run")
if re.search(PENDING_RELEASE_CLAIM, changelog_previous):
    failures.append("CHANGELOG.md: v0.5.65 Release/Registry still described as pending")
# v0.5.63 shipped a Groq BYOK catalogue change while its entry denied one; the
# sentence shape that made that claim must not return in any current section.
if re.search(
    r"provider catalogue,?\s+or\s+tool-availability|no provider[- ]catalogue change is included",
    changelog_current,
    re.IGNORECASE,
):
    failures.append("CHANGELOG.md: current section denies a provider-catalogue change with the v0.5.63 sentence shape")

require(SERVER_STATUS_PATH, "| Application | **v0.5.73**", "current production version")
require(SERVER_STATUS_PATH, "| MCP Registry package | **3.50.0** — published by the [v0.5.73 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.73)", "live Registry identity bound to its Release link")
forbid(SERVER_STATUS_PATH, r"\| MCP Registry package \| \*\*3\.(3\d|4[0-9])\.0\*\*", "prior Registry package as current")
forbid(SERVER_STATUS_PATH, V0572_RESOLVED_STATUS, "limitation or lapse date that v0.5.72 resolved")
require(SERVER_STATUS_PATH, V0566_ONE_RUN, "one-run qualifier")
require(SERVER_STATUS_PATH, V0568_RUN_AS_OBSERVED, "v0.5.68 run recorded as observed")
forbid(SERVER_STATUS_PATH, RELIABILITY_CLAIM, "reliability generalised from a smoke run")
require(SERVER_STATUS_PATH, "Serving revision", "serving-revision provenance field")
require(SERVER_STATUS_PATH, "**`verifimind-mcp-server-00532-28h`**", "current serving revision")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00531-rgm`", "PR #436 rollback revision")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00530-hl8`", "PR #433 rollback revision")
forbid(SERVER_STATUS_PATH, r"\*\*`verifimind-mcp-server-00531-rgm`\*\*|\*\*`verifimind-mcp-server-00530-hl8`\*\*|\*\*`verifimind-mcp-server-00529-csx`\*\*|\*\*`verifimind-mcp-server-00528-8t6`\*\*|\*\*`verifimind-mcp-server-00527-6md`\*\*|\*\*`verifimind-mcp-server-00526-krk`\*\*|\*\*`verifimind-mcp-server-00525-6sr`\*\*|\*\*`verifimind-mcp-server-00524-wvn`\*\*", "superseded revision still marked as serving")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00529-csx`", "v0.5.73 rollback revision")
require(SERVER_STATUS_PATH, "92e71a95-36d1-42be-b2bb-1a0222cd82e1", "exact v0.5.73 build")
require(SERVER_STATUS_PATH, "sha256:9e962394de7b9843f6a2d0d92edbce622e7d4c0b68fd7d470638efb4c8a4a489", "exact v0.5.73 image digest")
require(SERVER_STATUS_PATH, V0573_NO_TRINITY_RUN, "v0.5.73 no-run statement")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00528-8t6`", "v0.5.72 rollback revision")
require(SERVER_STATUS_PATH, "21a0772d-8623-4fad-adea-25437d092573", "exact v0.5.72 build")
require(SERVER_STATUS_PATH, "sha256:980c0b7bf41d3a174c437217098dd28932eb8e04c785403019d793af65cb9d3d", "exact v0.5.72 image digest")
require(SERVER_STATUS_PATH, V0572_NO_TRINITY_RUN, "v0.5.72 no-run statement")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00527-6md`", "v0.5.71 rollback revision")
require(SERVER_STATUS_PATH, "1724e66f-3a66-4df9-8d64-061c1d6d26b8", "exact v0.5.71 build")
require(SERVER_STATUS_PATH, "sha256:9a55a1bf6dea3c1d19030e84c2c7df0d4eaa8ca0cab4c11bb9f34d16ab5a0224", "exact v0.5.71 image digest")
require(SERVER_STATUS_PATH, V0571_NO_TRINITY_RUN, "v0.5.71 no-run statement")
require(SERVER_STATUS_PATH, V0571_OPEN_ADVISORY, "open Authlib advisory")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00526-krk`", "v0.5.70 rollback revision")
require(SERVER_STATUS_PATH, "e5ba5302-2f9d-4dc8-97c5-b964daf19935", "exact v0.5.70 build")
require(SERVER_STATUS_PATH, "sha256:f206b1f55bb2f0a0d6e6b19b21d72391e9afa8e408dfe06ba399f71f09c3bbf6", "exact v0.5.70 image digest")
require(SERVER_STATUS_PATH, V0570_NO_TRINITY_RUN, "v0.5.70 no-run statement")
require(SERVER_STATUS_PATH, V0570_PER_STAGE_BYOK, "per-stage BYOK wording")
forbid(SERVER_STATUS_PATH, V0570_SUPERSEDED_ADVICE, "BYOK advice withdrawn in the v0.5.70 review")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00525-6sr`", "v0.5.69 rollback revision")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00524-wvn`", "PR #406 rollback revision")
require(SERVER_STATUS_PATH, "05790e2d-8923-43ca-b3d0-c4efe44952ab", "exact v0.5.69 build")
require(SERVER_STATUS_PATH, "sha256:a1f6f1dd0155fe37c6d448dc09aad4a8e540e45b87c87e25259b87999e307851", "exact v0.5.69 image digest")
require(SERVER_STATUS_PATH, V0569_PARTIAL_AS_OBSERVED, "v0.5.69 partial run recorded as observed")
require(SERVER_STATUS_PATH, "`verifimind-mcp-server-00523-pwq`", "v0.5.68 release revision")
require(SERVER_STATUS_PATH, "verifimind-mcp-server-00522-hnp", "rollback revision")
forbid(SERVER_STATUS_PATH, r"still\s+(?:carries|announces) (?:the )?v0\.5\.6[45] (?:text|notice)\b(?! on a 0\.5\.66)", "ambient notice described as stale after its refresh")
# The notice refreshed on 2026-11-09 names no version; the stale-notice row and
# the version-bearing text it replaced must not return as current.
forbid(SERVER_STATUS_PATH, r"still carries, as `_system_notice`, the text set for|A configuration-only refresh is a separate maintainer decision", "ambient notice described as stale after its refresh")
require(SERVER_STATUS_PATH, "*\"VerifiMind is live (MCP 2026-07-28): 8 active tools, 5 temporarily unavailable, all free.", "documented ambient notice")
require(SERVER_STATUS_PATH, "GHSA-f7j6-p4qx-gq99", "later Authlib record that names the served 1.9.4")
require(SERVER_STATUS_PATH, "5401b7a8-cb46-4b22-8074-38933b0e9ce8", "exact v0.5.68 build")
require(SERVER_STATUS_PATH, "sha256:44174c353bcfed93064d745a747058d40b4cdc051399d192c805b5ce32d44340", "exact v0.5.68 image digest")
require(SERVER_STATUS_PATH, "Terms v2.7 / Privacy v2.8", "current policy versions")
forbid(SERVER_STATUS_PATH, r"\| Policies \| Terms v2\.6 / Privacy v2\.7", "superseded policy versions as current")
forbid(SERVER_STATUS_PATH, REPLACED_DATE_AS_CURRENT, "replaced registration date presented as current")
require(SERVER_STATUS_PATH, STANDING_NOTICE_PROMISE, "standing registration-notice promise")
require(FEATURES_PATH, "MCP 2026-07-28", "current MCP protocol")
forbid(FEATURES_PATH, r"advertises MCP 2025-11-25", "stale protocol-era claim")
forbid(FEATURES_PATH, r"Gemini 2\.5 Flash|2025-03-26|\bxAI\b", "stale runtime/catalogue claim")

# The public command delegates; it must never grow a second cloud recipe.
require(DEPLOY_COMMAND_PATH, "mcp-server/deploy-cloudrun.sh", "canonical recovery carrier")
forbid(DEPLOY_COMMAND_PATH, r"^\s*gcloud\s+(?:builds\s+submit|run\s+deploy)\b", "standalone deployment recipe")
forbid(DEPLOY_COMMAND_PATH, r"git add -A", "indiscriminate staging")
require(".github/workflows/docs-ci-bypass.yml", "python scripts/verify_public_docs_contract.py", "docs CI contract execution")
require(".github/workflows/docs-ci-bypass.yml", "- 'wiki/**'", "Wiki-source CI path")

require(ROADMAP_PATH, "Evaluation Roadmap v1.0", "tagged roadmap authority")
forbid(ROADMAP_PATH, r"Current-v0\.4\.5|v0\.4\.5 BYOK Live \(Current Release\)", "March 2026 current-state claim")

# The features guide and the roadmap carry no volatile release identity (it
# lives in SERVER_STATUS.md, /health and GitHub Releases), and rows that
# describe retired or contained behaviour must not return.
forbid(FEATURES_PATH, r"\*\*Production Version:\*\*|\*\*MCP Registry Package:\*\*|\*\*Last Updated:\*\*", "volatile release identity in the features guide")
require(FEATURES_PATH, SERVER_STATUS_PATH, "link to the dated status authority")
require(FEATURES_PATH, "13 defined / 8 active / 5 temporarily unavailable", "availability taxonomy (shared with README)")
forbid(FEATURES_PATH, r"requires `mcp-session-id` header|Session termination|Verify UUID \+ connection health|Full version history \(sanitized\)|Claude 4\.[0-9], 4\.[0-9]", "retired endpoint or fixed-catalogue claim")
require(FEATURES_PATH, "at least 14 days in advance, and not before", "standing registration-notice promise")
forbid(ROADMAP_PATH, r"\*\*Current production baseline:\*\* v0\.|is live from public merge|MCP Registry package is 3\.", "volatile release identity in the roadmap")
require(ROADMAP_PATH, SERVER_STATUS_PATH, "link to the dated status authority")
require(ROADMAP_PATH, "Authentication and registration", "authentication lane")
require(ROADMAP_PATH, "Dependency currency", "dependency lane")

# Canonical Wiki source and explicit publication manifest.
manifest = json.loads((WIKI / "manifest.json").read_text(encoding="utf-8"))
pages = manifest.get("pages")
checks += 1
if not isinstance(pages, list) or not pages or any(not isinstance(item, str) for item in pages):
    failures.append("wiki/manifest.json: pages must be a non-empty string list")
    pages = []

manifest_pages = set(pages)
source_pages = {path.name for path in WIKI.glob("*.md") if path.name != README_PATH}
checks += 3
if len(pages) != len(manifest_pages):
    failures.append("wiki/manifest.json: duplicate page entries")
if manifest_pages != source_pages:
    missing = sorted(source_pages - manifest_pages)
    extra = sorted(manifest_pages - source_pages)
    failures.append(f"wiki/manifest.json: source mismatch missing={missing} extra={extra}")
if README_PATH in manifest_pages:
    failures.append("wiki/manifest.json: source-control README must not be published")

for required_page in (
    HOME_PAGE,
    "Current-Production-Status.md",
    "Operations-Playbook.md",
    "Trust-and-Safety.md",
    PUBLIC_STATEMENTS_PAGE,
    TRINITY_STATEMENT_PAGE,
):
    checks += 1
    if required_page not in manifest_pages:
        failures.append(f"wiki/manifest.json: missing required page {required_page}")

current_wiki = [
    page
    for page in manifest_pages
    if page not in {PUBLIC_STATEMENTS_PAGE, TRINITY_STATEMENT_PAGE}
]
stale_wiki = re.compile(
    r"Gemini 2\.5 Flash|MCP 2025-03-26|server v0\.5\.49|registry v?3\.11\.0|"
    r"(?:3|6) months? free|save_to_history.{0,30}default `?true`?",
    re.IGNORECASE | re.DOTALL,
)
for page in current_wiki:
    checks += 1
    if stale_wiki.search((WIKI / page).read_text(encoding="utf-8")):
        failures.append(f"wiki/{page}: contains a known stale current claim")

# Preserve the already-published trust ledger exactly in this migration.
expected_trust_hashes = {
    page: metadata.get("sha256Lf")
    for page, metadata in manifest.get("protectedPages", {}).items()
    if isinstance(metadata, dict)
}
checks += 2
if set(expected_trust_hashes) != {
    PUBLIC_STATEMENTS_PAGE,
    TRINITY_STATEMENT_PAGE,
}:
    failures.append("wiki/manifest.json: protected trust-ledger set is incomplete")
if manifest.get("sourceWikiHead") != "774620481d13b123d9882af24aeacba3fdf8ae9a":
    failures.append("wiki/manifest.json: source Wiki head is not pinned")
for page, expected in expected_trust_hashes.items():
    checks += 1
    canonical_bytes = (WIKI / page).read_bytes().replace(b"\r\n", b"\n")
    actual = hashlib.sha256(canonical_bytes).hexdigest()
    if actual != expected:
        failures.append(f"wiki/{page}: trust-ledger content changed during migration")

# Validate local Wiki links without requesting the network.
markdown_link = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
http_probe = "".join(("http", ":", "//", "example.invalid", "/docs"))
ftp_probe = "".join(("ftp", ":", "//", "example.invalid", "/archive"))
link_classification_cases = (
    ("", (LINK_SKIP, "")),
    ("#section", (LINK_SKIP, "")),
    ("Home", (LINK_LOCAL, "Home")),
    ("Home.md#section", (LINK_LOCAL, HOME_PAGE)),
    ("./Home.md?view=1#section", (LINK_LOCAL, f"./{HOME_PAGE}")),
    ("Some%20Page.md#section", (LINK_LOCAL, "Some Page.md")),
    ("../Roadmap.md#section", (LINK_LOCAL, "../Roadmap.md")),
    ("https://example.invalid/docs", (LINK_EXTERNAL_URI, "")),
    ("mailto:docs@example.invalid", (LINK_EXTERNAL_URI, "")),
    (ftp_probe, (LINK_INSECURE_URI, "")),
    ("data:text/plain;base64,SGVsbG8=", (LINK_EXTERNAL_URI, "")),
    ("javascript:void%280%29", (LINK_EXTERNAL_URI, "")),
    ("web+demo:resource", (LINK_EXTERNAL_URI, "")),
    ("//example.invalid/docs", (LINK_EXTERNAL_URI, "")),
    (http_probe, (LINK_INSECURE_URI, "")),
    (http_probe.upper(), (LINK_INSECURE_URI, "")),
    ("https://[", (LINK_MALFORMED_URI, "")),
)
for target, expected_result in link_classification_cases:
    checks += 1
    actual_result = classify_wiki_link(target)
    if actual_result != expected_result:
        failures.append(
            "link-classifier regression: "
            f"{target!r} classified as {actual_result!r}, expected {expected_result!r}"
        )

link_validation_cases = (
    (HOME_PAGE, "Home", None),
    (HOME_PAGE, f"./{HOME_PAGE}?view=1#section", None),
    (HOME_PAGE, "https://example.invalid/docs", None),
    (HOME_PAGE, "data:text/plain,hello", None),
    (
        HOME_PAGE,
        "D-129-10-missing-probe",
        f"wiki/{HOME_PAGE}: broken local link D-129-10-missing-probe",
    ),
    (
        HOME_PAGE,
        http_probe,
        f"wiki/{HOME_PAGE}: insecure URI-scheme link {http_probe}",
    ),
    (
        HOME_PAGE,
        ftp_probe,
        f"wiki/{HOME_PAGE}: insecure URI-scheme link {ftp_probe}",
    ),
    (
        HOME_PAGE,
        "https://[",
        f"wiki/{HOME_PAGE}: malformed URI reference https://[",
    ),
)
for page, raw_target, expected_failure in link_validation_cases:
    checks += 1
    actual_failure = wiki_link_failure(page, raw_target)
    if actual_failure != expected_failure:
        failures.append(
            "link-validator regression: "
            f"{raw_target!r} returned {actual_failure!r}, expected {expected_failure!r}"
        )

for page in sorted(source_pages):
    body = (WIKI / page).read_text(encoding="utf-8")
    for raw_target in markdown_link.findall(body):
        checks += 1
        failure = wiki_link_failure(page, raw_target)
        if failure:
            failures.append(failure)

if failures:
    print(f"PUBLIC_DOCS_CONTRACT_FAIL checks={checks} failures={len(failures)}")
    for failure in failures:
        print(f"- {failure}")
    sys.exit(1)

print(
    "PUBLIC_DOCS_CONTRACT_PASS "
    f"checks={checks} publishable_wiki_pages={len(manifest_pages)}"
)

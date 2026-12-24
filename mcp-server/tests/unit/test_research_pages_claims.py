"""The research pages must not repeat claims withdrawn in December 2026.

Correction notes quote the old wording on purpose, so they are removed from the
page before the check. Every pattern is also run against the old wording it was
written for, so a pattern that can no longer match anything fails here.
"""

from html import unescape
import json
from pathlib import Path
import re

import pytest

import http_server
from verifimind_mcp.pages import (
    COWORK_ARCHIVE_URL,
    get_cowork_page,
    get_library_page,
    get_paradox_page,
    get_research_page,
)

PAGES = {
    "/research": get_research_page,
    "/library": get_library_page,
    "/research/cowork": get_cowork_page,
    "/research/paradox": get_paradox_page,
}

FEEDS = {
    "/research/index.json": http_server._RESEARCH_INDEX,
    "/library/index.json": http_server._LIBRARY_INDEX,
}

# pattern -> the published wording it was written for
WITHDRAWN = {
    r"hallucination reduction via MACP": (
        "Hallucination reduction via MACP's multi-model heterogeneous council"
    ),
    r"35\.9% (relative )?hallucination reduction": (
        "35.9% relative hallucination reduction on HaluEval"
    ),
    r"prior[- ]art lead": "MACP's prior art lead over MPAC",
    r"only (Layer 5|protocol at Layer 5)": "MACP remains the only protocol at Layer 5",
    r"0 (other )?protocols at Layer 5": "0 protocols at Layer 5",
    r"peer-reviewed protocol": "A peer-reviewed protocol — MPAC",
    r"validates? the exact architecture": (
        "Independently validates the EXACT architecture we built"
    ),
    r"validating papers": "20+ validating papers",
    r"papers validating": "20+ academic papers validating multi-model AI validation",
    r"independently validated": "From defensive publication to independently validated system",
    r"validated by independent third parties": (
        "it is being validated by independent third parties"
    ),
    r"AI Council Validated": "AI Council Validated",
    r"2,800% reduction": "achieves 2,800% reduction in hallucination scores",
    r"mirrors our \"Human-as-Orchestrator\"": (
        'governance model mirrors our "Human-as-Orchestrator" model'
    ),
    r"live[_ ]endpoints": "2,162 Live Endpoints",
    r"aggregate views": "995+ aggregate views",
    r"genuinely think you are doing": "I genuinely think you are doing something great.",
    r"[\u2605]": "\u2605\u2605\u2605\u2605\u2605",
    # The report was never posted: #144 is a pull request.
    r"(#|discussions/)144\b": "Read full report and join the discussion on GitHub (#144)",
    # The April analysis of Claude Cowork: its sources did not support these.
    r"through any OpenAI-compatible LLM gateway": (
        "Cowork on 3P routes inference through any OpenAI-compatible LLM gateway"
    ),
    r"runs? any LLM": "Cowork on 3P does run any LLM via OpenAI-compatible gateway",
    r"confirmed working with": "Confirmed working with GPT-5/5.5, Gemini 3.1 Pro, Grok",
    r"hosted vendor IDE": "Anthropic = #1 hosted frontier LLM + #1 hosted vendor IDE.",
    r"exit node working as designed": (
        "a real-time case study of the Validation Paradox exit node working as designed"
    ),
}

BORROWED_FIGURE = "35.9%"
ATTRIBUTION = re.compile(r"another team|first version", re.IGNORECASE)


def _page_text(html: str) -> str:
    """Page text and metadata without correction notes, styles and tags."""
    html = re.sub(r'<div class="correction-note".*?</div>', " ", html, flags=re.S)
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S)
    metadata = " ".join(re.findall(r'<meta [^>]*content="([^"]*)"', html))
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", unescape(f"{metadata} {text}"))


def _feed_text(feed: dict) -> str:
    kept = {key: value for key, value in feed.items() if key != "corrections"}
    return re.sub(r"\s+", " ", json.dumps(kept, ensure_ascii=False))


@pytest.mark.parametrize("pattern,old_wording", WITHDRAWN.items())
def test_each_pattern_still_catches_the_old_wording(pattern, old_wording):
    assert re.search(pattern, old_wording, re.IGNORECASE)


@pytest.mark.parametrize("path", PAGES)
def test_pages_do_not_repeat_withdrawn_claims(path):
    text = _page_text(PAGES[path]())
    if path == "/research/paradox":
        # Question 3 keeps its original wording, followed by a dated note.
        question = "Is the 35.9% hallucination reduction claim"
        assert text.count(question) == 1
        assert "Note, December 23, 2026" in text.split(question)[1][:300]
        text = text.replace(question, "")
    found = [p for p in WITHDRAWN if re.search(p, text, re.IGNORECASE)]
    assert found == []
    assert "discussions/144" not in PAGES[path]()


@pytest.mark.parametrize("path", FEEDS)
def test_feeds_do_not_repeat_withdrawn_claims(path):
    text = _feed_text(FEEDS[path])
    found = [p for p in WITHDRAWN if re.search(p, text, re.IGNORECASE)]
    assert found == []
    assert FEEDS[path]["corrections"]


@pytest.mark.parametrize("path", ["/research", "/library"])
def test_borrowed_figure_always_names_its_owner(path):
    html = PAGES[path]()
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html)))
    positions = [m.start() for m in re.finditer(re.escape(BORROWED_FIGURE), text)]
    assert positions, "the correction itself should still name the figure"
    for position in positions:
        nearby = text[max(0, position - 200):position + 250]
        assert ATTRIBUTION.search(nearby), nearby


def test_pages_state_what_we_have_measured_ourselves():
    for path in ("/research", "/library"):
        text = _page_text(PAGES[path]())
        assert "our own answer key on 58" in text
        assert "one human annotator on 68" in text
        assert "We have not shown that several models do better" in text
    assert "None of them tested it" in unescape(get_library_page())


@pytest.mark.parametrize("path", PAGES)
def test_structured_data_is_valid_and_types_no_ai_agent_as_a_person(path):
    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', PAGES[path](), re.S
    )
    if path != "/research/cowork":
        assert blocks
    for block in blocks:
        people = re.findall(
            r'"@type": "Person", "name": "([^"]+)"', json.dumps(json.loads(block))
        )
        assert set(people) <= {"Alton Lee"}


def test_withdrawn_cowork_analysis_is_marked_wherever_it_appears():
    page = get_cowork_page()
    assert "<title>Withdrawn: " in page
    assert "<h1>Withdrawn: " in page
    assert COWORK_ARCHIVE_URL in page
    # Truncated previews must lead with the withdrawal on each sharing surface.
    for field in ("description", "og:description", "twitter:description"):
        assert f'{field}" content="Withdrawn. ' in page

    card = get_research_page().split('id="cowork-analysis"')[1].split("</div>\n\n<!--")[0]
    assert "<h2>Withdrawn: " in card
    assert "Please don't cite the analysis" in card

    entry = next(
        paper for paper in http_server._RESEARCH_INDEX["papers"]
        if paper["id"] == "cowork-analysis"
    )
    assert entry["status"] == "withdrawn"
    assert entry["title"].startswith("Withdrawn: ")
    assert entry["abstract"].startswith("Withdrawn. ")
    assert entry["archive"] == COWORK_ARCHIVE_URL


@pytest.mark.parametrize("path", PAGES)
def test_menus_say_the_cowork_analysis_is_withdrawn(path):
    labels = re.findall(
        r'<a href="/research/cowork"(?: class="[^"]*")?>([^<]*)</a>', PAGES[path]()
    )
    menu = [label for label in labels if label.startswith("Cowork")]
    assert menu, "the page should still link to the correction"
    assert set(menu) == {"Cowork (withdrawn)"}


def test_the_withdrawn_text_is_kept_and_marked():
    name = COWORK_ARCHIVE_URL.split("/blob/main/")[1]
    archive = Path(__file__).resolve().parents[3] / name
    text = archive.read_text(encoding="utf-8")
    assert text.startswith("# Withdrawn: ")
    assert "Please don't cite this text" in text
    assert "[The correction](https://verifimind.ysenseai.org/research/cowork)" in text
    # The old claims stay readable in the archive, and only there.
    assert "Confirmed working with" in text
    assert "hosted vendor IDE" in text

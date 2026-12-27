# Changelog

All notable changes to the VerifiMind PEAS project will be documented in this file.

Full version history also available at [verifimind.ysenseai.org/changelog](https://verifimind.ysenseai.org/changelog).

> **Disclosure policy (current from v0.5.58):** This public `CHANGELOG.md` is
> the technical release record. Credentials, private-user facts, new specific
> network indicators, probe paths, and other sensitive forensic evidence belong
> in the owner-controlled incident record, not in new public release prose.
> Older entries preserve details that were already published under the former
> policy; their presence is historical, not permission to repeat that practice.
> Public Statements carry sanitized incident status, evidence limits, and
> explicit non-claims.
>
> Entries below v0.5.58 are historical release-time records. Their version,
> model, candidate, and roadmap references do not describe current production;
> use [`SERVER_STATUS.md`](SERVER_STATUS.md) for the dated operational snapshot.

---

## v0.5.73 - HTTPS Redirect Fix (December 18, 2026)

**DEPLOYED.** PR #429 merged at 2026-12-18 01:40 UTC (09:40 in Malaysia) as merge
commit `eb2a583f900591a104929a17937c85ff37c492b9`. Its tree equals the
CTO-reviewed head `0a5c2a79`. Cloud Build `92e71a95-36d1-42be-b2bb-1a0222cd82e1`
(`COMMIT_SHA` bound to the merge) → image
`sha256:9e962394de7b9843f6a2d0d92edbce622e7d4c0b68fd7d470638efb4c8a4a489` →
revision `verifimind-mcp-server-00530-hl8` at 100% traffic. Configuration is
identical to `verifimind-mcp-server-00529-csx`, the rollback target; only the
image differs. The maintainer published
[GitHub Release v0.5.73](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.73) on
December 18, 2026 at 02:18 UTC, tagged on the deployed merge itself; its registry
workflow published Registry 3.50.0.

**Connecting to the server.** Use `https://verifimind.ysenseai.org/mcp/` with
the final slash for a direct connection. Starting with v0.5.19 on April 21,
2026, our server redirected requests for `/mcp` to an HTTP address because
it used the internal scheme behind the HTTPS proxy. In our tests the MCP
Python SDK refused the downgrade. Node followed the redirect, received a
`302` back to HTTPS and retried with `GET`, which returned `405`.

**Security impact.** Clients that followed the old redirect could resend
request headers and body over unencrypted HTTP. In the 30 days of logs
reviewed (November 17 to December 17, 2026), we found no tool invocation
within five seconds after a plain HTTP POST to the MCP endpoint. A request
can fail before a tool runs, so the logs cannot rule out exposure of request
contents. Earlier logs were unavailable.

**The fix.** The `308` redirect uses the relative path `/mcp/` and keeps
the query string. Clients following it from HTTPS stay on HTTPS and keep
the POST method and body. Clients that do not follow redirects still need
the final slash.

- The health response, configuration generator, setup script and Registry
  workflow summary advertise the direct address.
- Authentication, provider routing, models, prompts, rate limits and
  dependencies are unchanged.
- Server version 0.5.73; Registry manifest 3.50.0.

**Verification before the merge.** The original proxy tests reproduced the issue on v0.5.72.
With the fix, the MCP Python SDK 2.3.0 listed 13 tools and Node completed
initialization against a local TLS proxy. Regression tests cover the direct
endpoint, redirect target, POST body and query parameters. Hosted checks: nine
of nine on the reviewed head, eight of eight on the merge.

**Post-deploy** (production, revision `00530-hl8`, December 18, 2026):
- `/health` reports 0.5.73 and this revision, names `/mcp/` as the MCP
  endpoint, and keeps the BYOK model catalogue `current` with no issues. The
  sign-in routes answer `503`, as they should while authentication is dark.
- Binding: the build ran from the exact merge, the serving revision runs the
  build's image digest, and its configuration matches `00529-csx` without
  printing any value. The CTO and a second reviewer ran the comparison
  separately and got the same result.
- The address without the final slash: `POST`, `GET` and `HEAD` on `/mcp`
  answer `308` with `Location: /mcp/`, and a query string is kept. The MCP
  Python SDK 2.3.0 listed 13 tools there, where on v0.5.72 it refused the
  redirect, and Node's `fetch` received HTTP 200 where it had received `405`.
- Versioned smoke oracle, keyless legs: 45 pass / 0 stop / 0 instrument, after a
  known-positive that, told to expect 0.5.72, stopped on all four of its version
  checks. That control also met our own rate limit, because two team members
  ran checks at once from one address.
- Trinity: no post-deploy Trinity run was made for v0.5.73, because the release
  changes only the `/mcp` redirect and the advertised address, with no hosted
  routing, provider, model or prompt change. The four v0.5.69 runs remain the
  most recent post-deploy observations.

**Included later in v0.5.73: PR #433 (December 22, 2026; December 23 in Malaysia).**
[PR #433](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/433)
corrects our research pages (`/research`, `/library`, `/research/cowork` and
`/research/paradox`), their two JSON feeds and five documents. The pages had credited MACP with another team's 35.9%
hallucination result, called MACP a validation layer, and presented other teams'
papers as proof that VerifiMind works. None of those papers tested it. Each page
now carries a dated note that says what changed. No tool, routing, model, prompt,
policy or dependency change.
- **Merge:** the maintainer merged head
  `814796e2fb6117e92c529eb5708473e981ddd835` at 17:48 UTC as
  `b22c89c2bf94c87c86e043fb870a4fc2d3ab897f`, with the merge tree identical to
  that head's tree. The CTO's wording review and the CIO's citation check were
  still open at the merge; any fix they ask for will follow.
- **Build:** Cloud Build `ab6eec03-7883-454e-9d8d-82633036c7d3` built it from
  that merge as image
  `sha256:a2d890a68519e5d88fda38dfdc5b667c8b3c96dfaf00a3d3c7685b7aacd48a3b`.
- **Revision:** `verifimind-mcp-server-00531-rgm` took 100% of traffic at
  17:51 UTC. Its configuration is identical to `00530-hl8`, which is retained as
  its rollback target; only the image differs. Rolling back would restore the old
  research pages.
- **Identity:** the version stays 0.5.73, and the v0.5.73 Release tag and
  Registry 3.50.0 remain at `eb2a583f`.
- **Verification:** the four live pages and both feeds match the merged code.
  Versioned smoke oracle, keyless legs: 45 pass / 0 stop / 0 instrument, after a
  known-positive that, told to expect 0.5.72, stopped on its four version checks
  and nothing else. No Trinity run was made for this deploy.

**Included later in v0.5.73: PR #436 (December 24, 2026).**
[PR #436](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/436)
withdraws our April 2026 analysis of Claude Cowork (`/research/cowork`). It listed
AI models as confirmed to work through any OpenAI-compatible gateway, and we had
not tested them. The page now says what we got wrong and what the sources show,
and links the original, which is kept in
[an archive](docs/research/archive/cowork-v1.2-withdrawn.md). The research feed,
the feature list and the troubleshooting guide were corrected with it. No tool,
routing, model, prompt, policy or dependency change.
- **Merge:** the maintainer merged head
  `5ad6c62e7cfe22e194b14cfd23ce8dbf3a59c987` at 07:53 UTC as
  `382b8572ed5ab239225eef0ac996eda9d521d914`, with the merge tree identical to
  that head's tree. The CTO edited the wording before the merge. The CIO's check
  of the sources is still open; any fix it asks for will follow.
- **Build:** Cloud Build `fa97d231-af86-4227-a845-8efdac061c49` built it from
  that merge as image
  `sha256:a8420653f87cced22ea83f6ce48c2795924d3f023fd8646002800d167be97e35`.
- **Revision:** `verifimind-mcp-server-00532-28h` took 100% of traffic at
  07:55 UTC. Its configuration is identical to `00531-rgm`, which is retained as
  its rollback target; only the image differs. Rolling back would restore the
  withdrawn analysis.
- **Identity:** the version stays 0.5.73, and the v0.5.73 Release tag and
  Registry 3.50.0 remain at `eb2a583f`.
- **Verification:** the four live pages and both feeds match the merged code.
  Versioned smoke oracle, keyless legs: 45 pass / 0 stop / 0 instrument. No
  Trinity run was made for this deploy.

**Documents only: a new free-tools pledge.** From January 15, 2027, the tools
on our server are free to use while the server runs, and the code is always
free under the MIT License. This replaces the Core Tools Always Free Pledge of
May 9, 2026, which said "free to use, forever". We can keep the code free, but
we can't promise to run a server forever. The README and guides carry the new
wording. The tools, their limits, the code and the Terms are unchanged, and
nothing is deployed.

---

## v0.5.72 - BYOK Catalogue Refresh (December 17, 2026)

**DEPLOYED.** PR #421 merged at 2026-12-17 09:07 UTC (17:07 in Malaysia) as merge
commit `84e9d6d39488bc37441bc336be8fc956499b0cf7`. Its tree equals the
CTO-reviewed head `4d8b2ea2`. Cloud Build `21a0772d-8623-4fad-adea-25437d092573`
(`COMMIT_SHA` bound to the merge) → image
`sha256:980c0b7bf41d3a174c437217098dd28932eb8e04c785403019d793af65cb9d3d` →
revision `verifimind-mcp-server-00529-csx` at 100% traffic. Configuration is
identical to `verifimind-mcp-server-00528-8t6`, the rollback target; only the
image differs. The maintainer published
[GitHub Release v0.5.72](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.72) on
December 18, 2026 at 01:06 UTC, tagged on the deployed merge itself; its registry
workflow published Registry 3.49.0.

**Why now.** Each BYOK provider's model list carries a verification date that
counts as current for 90 days. OpenAI's date (2026-09-20) would lapse on
2026-12-20, and the Gemini, Anthropic and Mistral dates (2026-09-23) on
2026-12-23. From those days `/health` would report
`byok_model_catalog.status: review_required`, and the unit test that reads the
live contract would fail on any server pull request tested after them.

**Five model names leave the catalogue.** All five still appear in their
provider's model listing, so the listing check this catalogue relied on did not
catch them. The providers' own documentation, read on 2026-12-17, did.

| Model | What the provider says |
|---|---|
| OpenAI `gpt-4.1`, `gpt-4.1-mini` | Shut down on 2027-01-14 (notice given 2026-10-14) |
| Gemini `gemini-2.5-flash` | Requests are answered by `gemini-3.5-flash-lite` |
| Gemini `gemini-3.5-flash` | Requests are answered by `gemini-3.6-flash` |
| Mistral `mistral-medium-3` | The model retired on 2026-08-31; the API now lists the name as an alias of `mistral-medium-3.5` |

The catalogue is advisory and is not shown on any live page: it feeds the
`/health` currency status and the BYOK guide. A BYOK caller can still ask for any
model with `provider/model`, and the provider decides. The hosted service uses
none of the five.

**Re-verification on 2026-12-17 (UTC).** Two checks per provider, with no
inference and no token spend: one model-listing call on a real key, and the
provider's deprecation page.

| Provider | Names in the live list | Deprecation page | Verification date |
|---|---|---|---|
| Gemini | 3 of 3 (default `gemini-3.5-flash-lite`) | No shutdown date announced | 2026-09-23 → 2026-12-17 |
| OpenAI | 3 of 3 (default `gpt-5.5`) | None scheduled for shutdown | 2026-09-20 → 2026-12-17 |
| Anthropic | 6 of 6 (default `claude-sonnet-4-6`) | All Active | 2026-09-23 → 2026-12-17 |
| Mistral | 2 of 2 (default `mistral-medium-3.5`) | Default deprecated, retires 2027-04-30 | 2026-09-23 → 2026-12-17 |
| Cerebras | 1 of 1 (default `gpt-oss-120b`) | Not listed as deprecated | 2026-11-04 → 2026-12-17 |
| Groq | Not re-checked: the verification key was rejected | Not listed as deprecated | 2026-11-04, unchanged (current through 2027-02-02) |

- **Mistral's default needs a replacement before 2027-04-30.** It stays for now
  because it works until then, and a new default needs its own live test.
- **BYOK guide corrected.** The freshness table still named `llama-3.3-70b` for
  Cerebras (noted in v0.5.68) and said no end date was confirmed for Mistral. The
  guide also promised updates within 7 days of a provider's announcement. We did
  not keep that promise, so it now states what the server enforces: a check at
  least every 90 days.
- No default model changes, no hosted routing change, and no dependency changes.
- Server version 0.5.71 → 0.5.72; `server.json` Registry version 3.48.0 → 3.49.0.
- Tests: the four that required the dropped names now require their absence, and
  a new one proves the catalogue check fails if any of the five returns.

**Evidence before the merge (local, Python 3.13, the pinned set installed as CI installs it):**
unit 1,738 passed and 2 skipped (coverage 81.41%), registration 84 passed,
integration 7 passed and 11 skipped: 1,829 passed, 0 failed. The public-docs
contract (382 checks) and the security-CI contract pass. Before the change the
catalogue check reads `review_required` from 2026-12-20; after it, every
provider stays current until Groq's date lapses on 2027-02-03. Hosted checks:
nine of nine on the reviewed head, eight of eight on the merge.

**Post-deploy** (production, revision `00529-csx`, December 17, 2026):
- `/health` reports 0.5.72 and this revision, with the BYOK model catalogue
  `current` and no issues. `/oauth/authorize` answers `503`, as it should while
  authentication is dark.
- Binding: the build ran from the exact merge, the serving revision runs the
  build's image digest, and its configuration matches `00528-8t6` without
  printing any value. The same comparison, run on two older revisions, detects
  their different image and environment. An independent re-run at about
  18:15 UTC gave identical output.
- Versioned smoke oracle, keyless legs (09:15–09:25 UTC): 45 pass / 0 stop / 0
  instrument, after a known-positive that, told to expect 0.5.71, stopped on
  exactly its four version checks.
- Trinity: no post-deploy Trinity run was made for v0.5.72, because the release
  changes only the BYOK model catalogue, with no hosted routing, provider, model
  or prompt change. The four v0.5.69 runs remain the most recent post-deploy
  observations.

---

## v0.5.71 - Dependency Currency (December 11, 2026)

**DEPLOYED.** PR #419 merged at 2026-12-11 12:17 UTC (20:17 in Malaysia) as merge
commit `f6e60d8329cb1bab5f9d5e7331f3deee9463aea2`. Its tree equals the
CTO-reviewed head `cf0f6a07`. Cloud Build `1724e66f-3a66-4df9-8d64-061c1d6d26b8`
(`COMMIT_SHA` bound to the merge) → image
`sha256:9a55a1bf6dea3c1d19030e84c2c7df0d4eaa8ca0cab4c11bb9f34d16ab5a0224` →
revision `verifimind-mcp-server-00528-8t6` at 100% traffic. Configuration is
identical to `verifimind-mcp-server-00527-6md`, the rollback target; only the
image differs. The maintainer published
[GitHub Release v0.5.71](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.71) on
December 12, 2026 at 00:01 UTC, tagged on the deployed merge itself; its registry
workflow published Registry 3.48.0.

One tested set of dependency updates replaces Dependabot PRs #414–#418, so
production changed once instead of five times.

**Changes (exact pins in `mcp-server/pyproject.toml`, mirrored in `requirements.txt`):**

| Package | From | To | Note |
|---|---|---|---|
| Authlib | 1.9.4 | 1.9.11 | Security currency for the dark OAuth core; 1.9.11 is the newest release. See the advisory note below. |
| fastmcp | 4.1.2 | 4.2.8 | Newest 4.2 patch (Dependabot proposed 4.2.6). Requires the MCP SDK move below. |
| mcp | 2.2.0 | 2.3.0 | Required by fastmcp 4.2.x. The SDK's HTTP client changes from `httpx` to `httpx2` (pydantic organisation); our own direct `httpx==0.28.1` pin is unchanged. |
| fastapi | 0.143.3 | 0.165.1 | Large minor jump; starlette stays at 1.8.0. |
| pydantic | 2.14.2 | 2.14.4 | Patch. |
| pytest (test-only) | >=9.1.1 | >=9.2.0 | Never installed in the production image. |

- Server version 0.5.70 → 0.5.71; `server.json` Registry version 3.47.0 → 3.48.0.
- `THIRD_PARTY_NOTICES.md`: Authlib re-bound to 1.9.11. Both PyPI artifacts
  verified against their published SHA-256 and attestation bundles (Trusted
  Publisher `authlib/authlib`, `pypi.yml`); the `LICENSE` bytes are unchanged.
- **Authlib advisory note.** The CTO review read the ten published Authlib
  advisories whose ranges include the old pin 1.9.4; nine exclude 1.9.11. The
  tenth, GHSA-2c3j-qwxw-7hg9 (medium, December 2, 2026), names 1.9.11 in both its
  affected range and its patched field, and its narrative ends the affected line
  at 1.9.10. It concerns Authlib acting as an OAuth client; the review identified
  no use of that client flow on the inspected hosted authorization-server path,
  and OAuth remains dark. The metadata discrepancy stays open for the review that
  precedes any activation.

**Evidence before the merge (local, Python 3.13):** unit, registration and
integration suites — 1,824 passed, 13 skipped, 0 failed. A local server on the
candidate pins answered `/health` (0.5.71, mock inference, no provider keys) and a
real streamable-HTTP MCP session listed all 13 tools and called two non-inference
tools. No provider call was made. Hosted checks: nine of nine on the reviewed
head, 14 of 14 on the merge.

**Post-deploy** (production, revision `00528-8t6`, December 11, 2026):
- `/health` reports 0.5.71 and this revision. From 12:22 UTC the CTO ran 18
  read-only public checks, all passing; `/oauth/authorize` answers `503`, as it
  should while authentication is dark.
- Binding, re-checked independently at 23:32 UTC: the build ran from the exact
  merge, the serving revision runs the build's image digest, and its
  configuration matches `00527-6md` without printing any value; the same
  comparison flags the known notice change between `00524-wvn` and `00523-pwq`.
- Versioned smoke oracle, keyless legs (23:38–23:42 UTC): 45 pass / 0 stop / 0
  instrument, after a known-positive that, told to expect 0.5.70, stopped on
  exactly its four version checks. Its protocol legs pass in both eras after the
  MCP SDK move.
- Trinity: no post-deploy Trinity run was made for v0.5.71, because the release
  changes pinned dependencies only, with no routing, provider, model or prompt
  change. The four v0.5.69 runs remain the most recent post-deploy observations.

---

## v0.5.70 - Provider Data-Use Notice (December 4, 2026)

**DEPLOYED.** PR #412 merged at 2026-12-04 05:44 UTC (13:44 in Malaysia) as merge
commit `def3db58c8a2e4a287be289577d35b19219811e3`. Its tree equals the
CTO-reviewed head `3f1137f7` (the review returned the earlier head `968c6abd` for
one bilingual correction, then cleared the corrected head). Cloud Build
`e5ba5302-2f9d-4dc8-97c5-b964daf19935` (`COMMIT_SHA` bound to the merge) → image
`sha256:f206b1f55bb2f0a0d6e6b19b21d72391e9afa8e408dfe06ba399f71f09c3bbf6` →
revision `verifimind-mcp-server-00527-6md` at 100% traffic. Configuration is
identical to `verifimind-mcp-server-00526-krk`, the rollback target; only the
image differs. Dependencies are unchanged from v0.5.69. Both policies are
published and effective December 4, 2026, the day of the merge, so no further
identity commit was needed. The maintainer published
[GitHub Release v0.5.70](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.70) on
December 4, 2026 at 10:04 UTC, tagged on the deployed merge itself; its registry
workflow published Registry 3.47.0.

**Why.** The hosted X stage of every run, and Z and CS whenever Groq cannot be
configured, calls Google's Gemini API with a key whose Google Cloud project has
no active billing account. Google's terms for unpaid services therefore apply:
Google uses submitted content and generated responses to provide, improve and
develop its products and machine-learning technologies, and human reviewers may
read them. Privacy Policy v2.7 named Gemini and Groq as hosted providers but said
none of this. On December 2, 2026 the maintainer decided to disclose it. Users
in the European Economic Area, Switzerland and the United Kingdom get a notice
rather than a restriction: the hosted service uses the unpaid tier although
Google's terms call for its paid services when serving users there.

- **Privacy Policy v2.8**, in English and Bahasa Malaysia (Section 7 and its
  mirror), now states:
  - which hosted stage uses which provider;
  - Google's unpaid-tier data use, its human review, and its request not to
    submit sensitive, confidential or personal information;
  - Groq's bar on training without the customer's permission; its default
    logging of inputs and outputs for up to 30 days (longer only where the law
    requires) for reliability and abuse investigation; and that Groq's Zero
    Data Retention setting, which turns that logging off, has been on for the
    hosted service's Groq account since December 3, 2026;
  - the dated provider terms these statements rest on;
  - the user's choices: leave the material out, or choose a provider and plan
    with suitable data terms for every stage used, including any fallback.
    BYOK applies stage by stage: in `run_full_trinity` a key for one stage
    leaves the other two on the hosted defaults, the general `api_key` covers
    all three, and a cloud provider named without a key stays hosted. The same
    choice applies to self-hosting;
  - the region notice, which names hosted X and the possible Z/CS fallback.

  Each Changes section names the correction and keeps the v2.7 note as history.
  No processing changes.
- **CTO review correction.** The review of head `968c6abd` found that the advice
  "use BYOK, or self-host" promised more than a key for one Trinity stage
  delivers. The other stages stay on the hosted defaults, which include
  Google's unpaid tier for X, and a self-hosted install on an unpaid Gemini key
  is under the same unpaid terms. The corrected English and Malay text says
  that BYOK applies stage by stage, and the region notice names every hosted
  stage that can reach the unpaid tier.
- **Terms v2.7** updates only the Privacy Policy references in Sections 2 and
  10, from v2.7 to v2.8. The v2.6 note stays as history.
- **Tests:** `test_v0570_provider_data_use_notice.py`, 15 cases, checks that:
  - the disclosure sits in the operative Section 7 and its Malay mirror, not
    only in a Changes note;
  - the notice's routing claims match `AGENT_PROVIDER_DEFAULTS`, so a release
    that moves a hosted stage to another provider fails until the notice is
    rewritten;
  - the notice's BYOK claims match per-stage provider resolution in
    `run_full_trinity`: a key for one stage, the general key, and a cloud
    provider named without a key, with providers stubbed offline;
  - Terms cite only the served Privacy Policy version;
  - the browser page renders the disclosure in both languages.

  Known-positives: on the v2.7 and v2.6 texts, 10 of the 15 fail; the other
  five check code and configuration rather than text. On the `968c6abd` text,
  the four tests that carry the per-stage wording fail. Three code mutations
  each fail their binding test: a stage key leaking to the other stages, the
  general key not reaching each stage, and a keyless cloud provider leaving the
  hosted default. Local runs on the candidate, in an environment matching the
  pinned set: unit 1,733 passed and 2 skipped; registration 84 passed;
  integration 7 passed and 11 skipped. The public docs contract passes 342
  checks.
- **No behaviour change.** Routing, providers, models, the registration gate
  (default-off), the HTTP authorization boundary, legacy-UUID containment and
  the pinned dependency set are untouched.
- **Provider setting outside the code.** On December 3, 2026 the maintainer
  turned on Groq's Zero Data Retention for the Groq organization that holds the
  hosted key. The console showed both the global and the inference settings as
  enabled. Groq applies it to the whole organization. Nothing in this repository
  can detect the setting being switched off, so if it ever is, the notice must
  change first.
- **Identity:** `SERVER_VERSION` 0.5.70 on both constants; Registry manifest
  3.47.0, published by the v0.5.70 GitHub Release.
- **Not in this release:**
  - An age statement. Google's terms require that a service using the API is
    not directed to, or likely to be used by, people under 18. The wording is
    open with the CTO and the maintainer.
  - Any change to which provider runs Z.

**Post-deploy** (production, revision `00527-6md`, December 4, 2026, 09:20–09:53
UTC):
- `/health` reports 0.5.70 and this revision. The live `/privacy` and `/terms`
  pages, in HTML and in JSON, are byte-identical to the pages rendered from the
  merged tree; two independent reads agree. The Privacy Policy carries the
  per-stage BYOK wording in English and Malay, and none of the superseded advice.
- Versioned smoke oracle, keyless legs: 45 pass / 0 stop / 0 instrument, after a
  known-positive that stopped on exactly its four version checks. Its
  policy-text checks were re-pinned first: the previous checks looked for
  version strings that the new pages still carry in their version history, so
  they could no longer tell the releases apart. The re-pinned checks anchor on
  each page's version and date line, and they stop on the v0.5.69 and
  `968c6abd` texts.
- Trinity: no post-deploy Trinity run was made for v0.5.70, because the release
  changes policy text only. The four v0.5.69 runs below remain the most recent
  observations.

---

## v0.5.69 - First-Use Readiness (December 1, 2026)

**DEPLOYED.** PR #409 merged at 2026-12-01 18:13 UTC (02:13 on December 2 in
Malaysia) as merge commit `bc700a58cdeafd7188f490cf507f27a80bae57e4`. Its tree
equals the CTO-reviewed head `12799594` (review held the first head `a1ba2814` for
two corrections, then cleared the corrected head). Cloud Build
`05790e2d-8923-43ca-b3d0-c4efe44952ab` (`COMMIT_SHA` bound to the merge) → image
`sha256:a1f6f1dd0155fe37c6d448dc09aad4a8e540e45b87c87e25259b87999e307851` →
revision `verifimind-mcp-server-00526-krk` at 100% traffic. Configuration is
identical to `verifimind-mcp-server-00525-6sr`, the rollback target; only the image
differs. Dependencies are unchanged from v0.5.68. The maintainer published
[GitHub Release v0.5.69](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.69) on December 1, 2026 at 19:13 UTC; its tag
resolves to the deployed merge, and it published MCP Registry 3.46.0, now marked
latest.

**Why.** An external first-time-user test and a production baseline on December 1,
2026 showed `run_full_trinity` stopping partway on ordinary first-use input. The CS
stage ran out of completion room, and the user was told to "repeat the incomplete
Trinity checks". In the baseline, the shortest of four inputs (123 characters) was
the one that failed. That points to CS's variable hidden reasoning rather than input
length as the likely driver (one observation per input, not a causal proof):
- **Hidden reasoning:** 747 to 1,789 tokens.
- **Completion room:** about 3,300 to 3,700 tokens, under the Groq 8,000
  tokens-per-minute admission limit for `openai/gpt-oss-120b`.

**Changes**
- **Hosted CS reasoning effort.** The hosted CS seat runs `openai/gpt-oss-120b` with
  `reasoning_effort: low`.
  - Z, X, every other model and every BYOK path are unchanged.
  - The setting is sent only for gpt-oss models and only where configured.
- **Plain recovery guidance.** When a stage stops because the provider's output was
  truncated, the founder summary now says to run the request again, and to shorten
  the description only if it stops again. This replaces "Repeat the incomplete
  Trinity checks before proceeding."
- **Revision identity.** Every tool response carries `_server_revision`, and
  `/health` reports `revision`. Both come from the Cloud Run revision name, so two
  behaviours under one version string can be told apart.
- **Honest tool descriptions.**
  - `run_full_trinity` asks for a short description in a few sentences, instead of
    a "detailed" one.
  - The two contained template tools (`register_custom_template`,
    `import_template_from_url`) now say in their MCP descriptions that they are
    temporarily unavailable and store nothing.
- **Z prompt.** The example output is no longer internally contradictory (a
  detected market with an empty framework tier). Jurisdictions are additive.
  Z is asked to say whether each compliance date is already in force or still
  upcoming. The Colorado entry now reflects SB 26-189 (signed May 14, 2026), which
  repeals and re-enacts the SB 24-205 AI Act provisions, with developer
  documentation duties from January 1, 2027.
- **Version identity** 0.5.69; MCP Registry manifest 3.46.0.

**Pre-merge measurement** (candidate tree on a local server with the hosted keys,
4 runs at about 130, 250, 600 and 1,500 characters):
- All four completed with X, Z and CS real.
- CS hidden reasoning fell to 13–31 tokens (under 2% of its output), leaving
  1,239–1,988 tokens of completion room unused.
- On the same four inputs, production v0.5.68 completed three of four, and the
  failure was the shortest.
- Spare CS completion room (reservation minus completion) was 0, 879, 81 and 294
  tokens on v0.5.68 and 1,988, 1,915, 1,936 and 1,239 on the candidate: 0–879
  against 1,239–1,988. (An earlier draft printed 80–620 for v0.5.68; that range
  was wrong and was corrected in the CTO review.)
- These are four observed completions, one per input. They are not a reliability
  rate, they do not show the failure cannot recur, and they do not establish that
  CS's findings are of equal quality. Retry success was not measured.

**Post-deploy** (production, revision `00526-krk`, December 1, 2026, 18:20–18:31
UTC, the same four inputs): three full (X real, Z real, CS real) and one partial (X real, Z unavailable after a Groq rate limit, CS real) — four observations, not a reliability figure.
- CS finished without truncation in all four, with 13–64 hidden-reasoning tokens
  and 1,250–1,839 tokens of completion room left. The 123-character input that
  failed on v0.5.68 completed in full.
- On the largest input Z, which shares CS's Groq model and per-model budget, was
  rate-limited and returned no result after about three minutes. Whether it hit
  the per-minute or the per-day limit is not known: other callers were running
  long requests at the same time, and our own 12 hosted test runs that day had
  used much of the model's published 200,000 tokens-per-day budget (an estimate).
  The server log records only the error class.
- The shared Z/CS budget described under Known limitations in `SERVER_STATUS.md`
  is unchanged by this release.
- Versioned smoke oracle, keyless legs: 38 pass / 0 stop / 0 instrument, after a
  known-positive that stopped on exactly its four version checks.

---

## v0.5.68 - Security Currency (November 5, 2026)

**DEPLOYED.** PR #399 merged at 2026-11-05 09:14 UTC (17:14 in Malaysia, the
operator's timezone) as merge commit
`35ea615d491da1aa590ef89b839c1683dbc149be`. Its parents are the public base
`f0c2782466592b94bb4092ea6340a556557b32bb` and the CTO-reviewed head
`7059cde74c97c88250ace95ad9602eb3481b7ec3`, and the merge tree is identical to
that head's tree. Cloud Build `5401b7a8-cb46-4b22-8074-38933b0e9ce8` started 7
seconds after the merge, from the merge commit, and built image
`sha256:44174c353bcfed93064d745a747058d40b4cdc051399d192c805b5ce32d44340`. Its
log lists the installed pins: Authlib 1.9.4, joserfc 1.7.7, pydantic 2.14.2 and
pydantic-core 2.50.2, with fastmcp 4.1.2, mcp 2.2.0, starlette 1.8.0, fastapi
0.143.3, uvicorn 0.54.0 and cryptography 50.0.2 unchanged, on Python 3.12.12.
Revision `verifimind-mcp-server-00523-pwq` took 100% of traffic on that image
at 09:15 UTC, with the same configuration as `00522-hnp`, which is retained as
the rollback target. On November 9 at 15:15 UTC the ambient service notice
was refreshed by the configuration-only revision
`verifimind-mcp-server-00524-wvn`, on the same image, which served until
December 1; the notice no longer names a version. The v0.5.63 authentication
layer remains deployed dark; no gate variable is set.

**Included later in v0.5.68: PR #406 (December 1, 2026).** PR #406 fixes the
plain-language founder summary on incomplete Trinity runs. Where the overall
score is withheld, `founder_summary.score_plain` now reads "Score unavailable";
before the fix it showed the internal 4.0 cap that keeps an incomplete run out
of passing recommendations, as though it were the concept's score. Tests now
cover the full, veto, degraded and synthetic paths.
- **Merge:** after a CTO review of head
  `573a08bb7bfeb6160c13cfafe178e7ccedc08ffb`, the PR merged at 08:14 UTC as
  `1b4b72a9bcfcec91d3193a4f16300b5f8dd75fb0`, with the merge tree identical to
  that head's tree.
- **Build:** Cloud Build `b16fdf67-a01b-4895-a6fd-ad866f302f3f` built it from
  that merge as image
  `sha256:cdfc58c14a07f1626265c1ecf27744a92a71a30b876bcca0fc92355b2bedc316`.
- **Revision:** `verifimind-mcp-server-00525-6sr` took 100% of traffic at
  08:16 UTC and now serves. Its configuration is identical to `00524-wvn`,
  which is retained as its rollback target; only the image differs.
- **Identity:** the version stays 0.5.68, and the v0.5.68 Release tag and
  Registry 3.45.0 remain at `35ea615d`.
- **Verification:** read-only (build, revision, traffic, health). No Trinity
  run was made for this deploy, so the corrected path was verified by the
  tests, not by a live incomplete run.

The version identity is 0.5.68 and the MCP Registry package 3.45.0, published
by the [v0.5.68 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.68)
on November 6, 2026 at 04:49 UTC (12:49 in Malaysia) through the registry
workflow; API-verified live and marked latest. The Release tag resolves to the
deployed merge `35ea615d` itself, and the Release also covers v0.5.67: the
3.44.0 manifest prepared for v0.5.67 was never published, so the Registry went
from 3.43.0 to 3.45.0.

**Post-deploy check (2026-11-05, 09:19 to 09:29 UTC).** The post-deploy oracle
used since v0.5.66, run unchanged with the expected version set to 0.5.68,
passed 46 of 46 checks with no stops: public truth, legal surfaces, containment
of the legacy-identity routes, dark OAuth (the five endpoints answer 503), the
unavailable-tool denials, protocol eras, the typed BYOK failure contract with
an invalid key, and a reflection scan. Before it ran, the same oracle told to
expect 0.5.67 stopped on exactly its four version checks, as it must.
`/health` reports the BYOK model catalogue as `current`. One anonymous Trinity
run is recorded as observed: X real, Z real, CS real, so the run completed with
a full decision surface, in 39.5 seconds; CS used 3,578 tokens of its
3,757-token completion reservation. One run is not a reliability figure. After
the merge, GitHub closed all 18 Dependabot alerts (nine advisories, each in
both manifests), and the dependency audit passed on the merge commit.

Three exact pins move **as one tested set**, in both manifests
(`mcp-server/pyproject.toml`, the deployment dependency authority, and
`mcp-server/requirements.txt`, the CI mirror). Nothing else in the pinned set
changes. Apart from the BYOK model catalogue entries described below, no
application code, prompt, routing, retry, failover, quota, scoring or policy
text changes.

**Advisory records that name the old pins.** On November 5, 2026 at 09:19 UTC
three sources were read: the upstream repositories' published advisories,
GitHub's advisory database and OSV. Seventeen records name at least one old pin
in at least one source, and no source names Authlib 1.9.4, joserfc 1.7.7 or
pydantic 2.14.2. The sources disagree on three of the records, and eight were
still only in the upstream repositories, so neither the dependency audit nor
GitHub's alerts had reported them. This is a dated reading of three sources,
not a complete inventory.

| Package | From | To | Records that name the old pin, grouped by the sources that name it |
|---|---|---|---|
| Authlib | 1.8.0 | 1.9.4 | **All three sources:** GHSA-6v38-4h7w-rj9h (critical); GHSA-7vr2-2fgp-9w7p and GHSA-c73q-w75p-j82v (high); GHSA-c5mf-xmp2-59rc, GHSA-fch4-3c6x-j4gc and GHSA-q686-2qmg-hqc7 (moderate). **GitHub's database and OSV only:** GHSA-8m4g-j4wp-wgcg (high; the upstream record's range ends at 1.7.2) and GHSA-x4rv-c3wx-4cr8 (moderate; the upstream record gives no range). **Upstream only:** GHSA-gp2m-377p-m4j3 (high). |
| joserfc | 1.7.5 | 1.7.7 | **GitHub's database and OSV only:** GHSA-9pg5-8c7x-5hfx (moderate; the upstream record's range ends at 1.7.4). **Upstream only:** GHSA-hwgg-pgp5-r4ch and GHSA-vvgp-wfq3-pjxj (high; vvgp is fixed in 1.7.7, not 1.7.6); GHSA-mcm9-p458-pjmc (low). |
| pydantic | 2.13.5 | 2.14.2 | **Upstream only:** GHSA-3r8g-cqwr-jr29 and GHSA-qpmf-fgh3-ff25 (moderate; fixed in 2.14.2); GHSA-955g-x97g-8mcp and GHSA-gj4f-r7mf-jjxh (moderate; fixed in 2.14.0). |

Two further Authlib records concern the ID-JAG grant in releases after 1.8.0,
and 1.9.4 fixes both: GHSA-f3fg-34g9-v7jx (1.9.0 to 1.9.1, fixed in 1.9.2) and
GHSA-9qr6-8289-9j56 (1.9.0 to 1.9.3, fixed in 1.9.4).

**A later record (read November 9, 2026).** After this release, on November 5
at 16:18 UTC, the Authlib repository published GHSA-f7j6-p4qx-gq99 (high): in
1.3.1 through 1.9.4, including the 1.9.4 this release ships, `authlib.jose`
accepts an OpenSSH public key with a tab separator, or an OpenSSH certificate,
as an HMAC secret. Authlib 1.9.5 fixes it. On November 9 GitHub's advisory
database and OSV did not list it yet. The application imports no
`authlib.jose` module, and nothing under it is loaded when the production
entry point is imported with the served pins (imports at request time were
not measured); the OAuth layer is deployed dark. This is a bounded reading,
not proof that no path exists.

**Correction to the candidate text.** The candidate version of this section
said that sixteen published advisories cover the old pins, and listed them as
if the list were complete. It omitted GHSA-3r8g-cqwr-jr29, did not show where
the sources disagree, and gave the range of GHSA-f3fg-34g9-v7jx as 1.9.0 to
1.9.3. The CTO's exact-head review found the omission, two of the
disagreements and the GHSA-f3fg range; a three-source re-reading found the
third disagreement. The PR #399 description was corrected before the merge,
and this section is corrected here.

**Exposure before this release.** The statements below describe the paths that
were inspected on the deployed source tree, with the old pins and again with
the new ones. They are not a proof that no other path exists; this release
removes the dependence on them.

- **Authlib.** At server start the service loads 42 Authlib modules: Authlib's
  shared helpers and, from its OAuth 2.0 package, the RFC 6749 core and grant
  classes, RFC 6750 bearer tokens, RFC 7009 revocation, RFC 7636 PKCE and,
  through the package's own imports, the OAuth 2.0 client base, which the
  service does not use. The service registers only the authorization-code and
  refresh-token grants. None of the code the nine Authlib records concern is
  loaded: JOSE, OpenID Connect, the RFC 7523 JWT-bearer grant, RFC 7591 and
  RFC 7592 client registration and management, and RFC 9101 JWT-secured
  requests. The service registers OAuth clients with its own redirect-URI
  validator, which rejects the `javascript:` URIs that GHSA-gp2m-377p-m4j3
  concerns. Every OAuth endpoint answers 503.
- **joserfc.** At server start FastMCP's auth module imports joserfc's JWS
  module, which loads 43 joserfc modules, among them the JWS parsing and key
  code that GHSA-9pg5-8c7x-5hfx and GHSA-vvgp-wfq3-pjxj concern. The JWE JSON
  and JWT-claims code of the other two joserfc records is not loaded. FastMCP
  calls that JWS code only in its private-key-JWT client authenticator, part of
  the token endpoint it mounts when an auth provider is configured. In FastMCP
  4.1.2 an auth provider can only be passed to the server constructor; this
  service passes none, the serving revision sets no `FASTMCP_*` environment
  variable, and the service's own code does not use joserfc. The v0.5.67
  section said only that the service does not import joserfc; that is true of
  the service's own code, not of the running process, and it is corrected
  there.
- **pydantic.** GHSA-3r8g-cqwr-jr29 (aliased fields in a `TypedDict` or
  dataclass that allows extra data) concerns a schema on the request path: the
  MCP types package (`mcp-types` 2.2.0) validates a request's `_meta` with an
  aliased `TypedDict`. With a synthetic payload, pydantic 2.13.5 let an
  unvalidated value replace the validated `progressToken`, while 2.14.2 keeps
  the validated value. The service's own code never reads the progress token,
  and the MCP transport reads it from the raw request with its own type check,
  so no inspected path used the unvalidated value. That is a library-level
  witness, not a demonstrated production exploit. For the other three records
  (`Fraction` values, multi-host URLs, constrained `__pydantic_extra__` keys),
  a source search of the service and of the installed `mcp`, `mcp-types`,
  FastMCP, Starlette and FastAPI packages found no use of the affected
  constructs. The candidate section said that no affected pydantic type was
  used on the request path; that statement is withdrawn.

The precondition for staging or activating the authentication layer becomes
Authlib 1.9.4 and joserfc 1.7.7 or later; this release meets it.

**Upstream changes on paths this service runs.** Authlib 1.9.0 to 1.9.4, by its
changelog: every change is in code the service does not load (JOSE, OpenID
Connect, JWT-secured requests, the JWT-bearer and ID-JAG grants, RFC 7592
client management, OAuth 1.0), except one in how the OAuth 2.0 client handles a
token response whose body is not JSON; that module is loaded with the package,
but the service does not use it. joserfc 1.7.6 and 1.7.7: JWS, JWE, JWK and JWT
hardening, in the modules described above. pydantic 2.14: validation and
serialization fixes, and one behavior change in JSON-mode validation (keys that
match only a field name are now handled as in Python mode). The MCP transport
served here parses JSON first and validates in Python mode, and FastMCP
validates tool arguments in Python mode because its strict input validation,
off by default, is not enabled here, so the service is not on that path. That
change is separate from GHSA-3r8g-cqwr-jr29, which the witness above
reproduces in Python mode.

`mcp-server/THIRD_PARTY_NOTICES.md` is re-bound to Authlib 1.9.4 and joserfc
1.7.7. Both license files are byte-identical to the previously bound ones; the
artifacts, digests, source tag and Trusted Publisher are re-recorded.

**BYOK model catalogue re-verified (Cerebras, Groq).** One model-listing call
per provider on 2026-11-04 (UTC) re-verified both catalogues before their 90-day
windows lapsed (Cerebras on 2026-11-05, Groq on 2026-11-28). Cerebras's listing
no longer carries `zai-glm-4.7` or `gemma-4-31b`, and Groq's no longer carries
`qwen/qwen3.6-27b`. As with earlier retirements, they leave the advertised
catalogue and join the retired-ID guard rather than being left to fail at the
provider. The catalogue is advisory: a BYOK caller can still name any model, and
the provider decides. The hosted route (`openai/gpt-oss-120b` on Groq for Z and
CS) is present and unchanged. In `mcp-server/docs/BYOK_GUIDE.md` the provider
table now names the current Cerebras default (`gpt-oss-120b`, not the retired
`llama-3.3-70b`) and Groq fast option (`qwen/qwen3.8-27b`). The guide's
model-freshness table still names `llama-3.3-70b` for Cerebras; it is corrected
with the next runtime change, because any change under `mcp-server/` deploys.
The next catalogue windows lapse on 2026-12-20 (OpenAI) and 2026-12-23 (Gemini,
Anthropic, Mistral).

---

## v0.5.67 - Runtime Currency II (October 27, 2026)

**DEPLOYED, together with #368.** PR #385 merged at 2026-10-27 10:14 UTC
(18:14 in Malaysia, the operator's timezone) as merge commit
`1109bb61373c276aa0cb30e83237f4af88bf1847`, whose second parent is the reviewed
head `d1f12e33fcca33f5537af173d3035397caa3d3c2`. Cloud Build
`8d935f95-cbde-4552-9298-a98e4f890e81` built it as image
`sha256:433f9ca8e120b71392bfd1e31a689694cd1da38279807c5a6e9d436ec2720d18`
(revision `verifimind-mcp-server-00519-4c2`). About a minute later PR #368
(completion diagnostics, below) merged as
`798f0c4e136a923fe8d99f3c0319a95d551680a2`; Cloud Build
`15a851f5-ce4d-45b5-85c8-6da20f7310a9` built image
`sha256:26c6bd4916a28a6b85faf9fe057d93d8f3c2d485879c4ab7c601e2d8cb5ba9c1`, and
revision `verifimind-mcp-server-00520-v5b` has served 100% of traffic since
10:20 UTC. Production v0.5.67 is therefore the pinned set below **plus** #368.
Both PRs were reviewed and passed their hosted checks at their own heads before
merge; the combined tree was tested only by the hosted test suite after the
merge (it passed). #385 merged with its release-evidence hold open and #368
with three hardening items open; both are described below. The v0.5.63
authentication layer remains deployed dark; no gate variable is set.

**Post-deploy check (2026-10-27, about 16:00 UTC, on the operator's GO).** The
post-deploy oracle used for v0.5.66, run unchanged with the expected version
set to 0.5.67, passed 48 of 48 checks with no stops: public truth, legal
surfaces, containment of the legacy-identity routes, dark OAuth, the
unavailable-tool denials, protocol eras, the typed BYOK failure contract with
an invalid key, and a reflection scan. Before it ran, the same oracle told to
expect 0.5.66 stopped on the version, as it must. One anonymous Trinity run is
recorded as observed: X real, Z real, CS unavailable (a Groq rate limit, with
a provider-stated wait of 22 seconds, above the 15-second retry ceiling). The
run was therefore partial, and the honest-degradation contract held: no score,
analysis marked incomplete, recommendation `revise`, nothing written to
history. The #368 envelope was present for all three agents (X `unsupported`,
Z `reported`, CS `no_response`). One run is not a reliability figure.

**Update — FastMCP 4.1.2 (#393), 2026-10-27 17:09 UTC.** Merged as
`19120178b4834a16ad5d34ea717c1ce7f580a6bf`. It changes FastMCP `4.1.1 → 4.1.2`
in both manifests and nothing else; its first parent is the docs-only #394
merge, which did not build. Cloud Build `c1f30520-68e1-4e25-b2c1-93b8a0e60774`
built image
`sha256:b031453eb45b00f4fde47a4e65ba76fcef9fe8920e62774f444d20864535ce05`, and
revision `verifimind-mcp-server-00521-47n` has served 100% of traffic since
17:11 UTC. The version identity stays 0.5.67. The four FastMCP alerts closed.
The same post-deploy oracle ran again at about 17:20 UTC, after its
known-positive stopped on the version. It passed 46 of 46 checks with no stops,
including the five OAuth endpoints answering 503. That is two checks fewer than
the earlier run because a run that completes skips the degradation checks. One
anonymous Trinity run is recorded as observed: X real, Z real, CS real, so the
run completed with a full decision surface. The #368 envelope was present (X
`unsupported`, Z and CS `reported`). Today's two runs were one partial and one
full; that is not a reliability figure.

**Update — diagnostics containment (#396), 2026-11-01 19:47 UTC.** Merged as
`a73ed0683c2b2559638f04629fcf7aaed409ba8c`. Its second parent is the
CTO-reviewed head `9daa40487e4e47cddf2c512c7b49e530e206984e`, and the merge tree
is identical to that head's tree. It repairs the first #368 hardening item
(below). Wherever the diagnostics are read, copied or validated, an ordinary
failure now leaves the envelope `unavailable` and the stage's result, error
detail and typed code unchanged; cancellation still propagates. Only
`base_agent.py`, `completion_diagnostics.py` and their tests change. Requests,
prompts, routing, retries, failover, quotas and scoring are unchanged. No such
failure had been observed in production; the containment is now structural
rather than circumstantial. Cloud Build `1cc6200c-bbc5-4b71-bb1e-87494b38f7d4`
built image
`sha256:1e5c9ce7ab80cac4e9d3e0dcb2df1f58a03f586525c574b9f4e8ccf64d99d63b`, and
revision `verifimind-mcp-server-00522-hnp` has served 100% of traffic since
19:48 UTC. The version identity stays 0.5.67. The same post-deploy oracle ran at
about 20:00 UTC, after its known-positive stopped on the version. It passed 48
of 48 checks with no stops, including the five OAuth endpoints answering 503.
One anonymous Trinity run is recorded as observed: X real, Z real, CS
unavailable. CS output was truncated at its 3,772-token completion reservation,
2,053 of those tokens reported as reasoning. The run was therefore partial, and
the honest-degradation contract held. The #368 envelope was present for all
three agents (X `unsupported`, Z and CS `reported`). One run is not a
reliability figure.

**Seven Authlib advisories published October 27, 2026** cover the pinned
Authlib 1.8.0: GHSA-6v38-4h7w-rj9h, GHSA-7vr2-2fgp-9w7p, GHSA-8m4g-j4wp-wgcg,
GHSA-c5mf-xmp2-59rc, GHSA-fch4-3c6x-j4gc, GHSA-q686-2qmg-hqc7 and
GHSA-x4rv-c3wx-4cr8, fixed in 1.9.0 and 1.9.1. The dependency audit on `main`
therefore still fails. They affect Authlib's JOSE (JWS/JWT) handling, OpenID
Connect, the JWT-bearer grant and JWT-secured authorization requests. This
service imports none of those: it uses only the OAuth 2.0 server core,
bearer-token validation and PKCE. Every OAuth endpoint it serves is dark and
returns 503, re-probed after this deployment. The update to Authlib 1.9.1 is
required before the authentication layer is staged or activated; it is not
part of this release.

**Two more advisories were published October 30, 2026:** GHSA-c73q-w75p-j82v
(Authlib, the RFC 7592 client-management examples; fixed in 1.9.1) and
GHSA-9pg5-8c7x-5hfx (joserfc 1.7.5, a compact-JWS size guard; fixed in 1.7.6).
The dependency audit now reports 9 findings in 2 packages. The service has no
RFC 7592 client-management code, its own code does not import joserfc
(correction, November 2026: FastMCP does load joserfc at server start; see
v0.5.68), and every OAuth endpoint still returns 503 (re-probed after the #396
deployment). Updating to Authlib 1.9.1 and joserfc 1.7.6 or later is required
before the authentication layer is staged or activated (superseded by v0.5.68:
Authlib 1.9.4 and joserfc 1.7.7).

This release moves three exact pins of the hosted runtime stack **as one tested
set**, in both manifests (`mcp-server/pyproject.toml`, the deployment dependency
authority, and `mcp-server/requirements.txt`, the CI mirror) and nowhere else in
the pinned set. It takes the newest stable patch of each package Dependabot
proposed after v0.5.66 landed (#375, #373, #371, superseded), so the set is
current at composition time. The `mcp` SDK stays **2.2.0**, so the advertised
protocol era (`2026-07-28`) and the handshake eras are unchanged.

| Package | From | To | Upstream delta relevant to this service |
|---|---|---|---|
| FastMCP | 4.0.10 | 4.1.1 | 4.0.11 carried eleven security repairs (client schema bounds, OpenAPI component arguments, component-manager auth, Host/Origin protection on the SSE transport, hashed-tool lookups, dev preview); measured against the deployed source and the served service before this candidate, none lands on a path this service exposes (no SSE transport, no OpenAPI components, no component manager, no tool transforms, no server-side client use). 4.1.0: HTTP sessions now expire after the SDK's 30-minute idle default (the mount here is stateless; re-measured by the protocol-era legs rather than assumed), MultiAuth / OpenAPI path / skill-file / regex-search hardening (features not used here), a broad fix sweep, full Python 3.15 support, a new transitive `beartype`. 4.1.1: regex tool search bounded by length and time, linked skill folders (not used here), proxy-setting and JWKS-lock fixes. |
| Starlette | 1.7.0 | 1.8.0 | requires Python 3.11+ (the image runs 3.12); `Request.send_early_hints()`; GZip trailer and early-start changes (no `GZipMiddleware` here); `FileResponse` stops on client disconnect; `Request.stream()` generators closed deterministically under stacked `BaseHTTPMiddleware` (the IP-blocklist and rate-limit middlewares here use it). |
| FastAPI | 0.142.2 | 0.143.3 | automatic OpenTelemetry exporter setup becomes opt-in (`FASTAPI_OTEL_AUTO_CONFIGURE`), which makes the v0.5.66 statement structural rather than circumstantial; `iter_route_contexts()` metadata fix; non-finite float serialization fix in JSONL/SSE streams; frontend fallback file-check fix. |

- **Third-party notices unchanged** — none of the three packages is in the
  OAuth dependency closure (Authlib 1.8.0, joserfc 1.7.5 and cryptography
  50.0.2 stay pinned), so `THIRD_PARTY_NOTICES.md` and its test are untouched.
- **No open security advisory** applied to the pinned set at the time of the
  candidate (Dependabot alerts: none open; `pip-audit` on the candidate set:
  clean). This is currency work, not an incident response.
- **Security advisories published after the candidate.** On October 23, 2026
  two FastMCP advisories were published whose affected ranges include 4.1.1 and
  the previous 4.0.10: GHSA-7xgj-8392-5q4r (component authorization skipped
  for transformed components on direct calls) and GHSA-vqqp-x5qm-5qp4 (client
  machine-to-machine OAuth providers without issuer binding). Both are fixed in
  4.1.2. The dependency audit on `main` reported them until the one-pin update
  (#393) merged later the same day (see the update above). As far as the
  deployed source shows, neither
  precondition exists here: the service defines no FastMCP component
  authorization and no transforms, and makes no server-side FastMCP client use
  (the same facts measured for 4.0.11 above). This is a code search; it was not
  re-probed on the served service.
- **Release-evidence hold, open at merge.** In the two before/after smoke pairs
  run on the candidate, the previous set completed all three agents while the
  candidate returned partial, with CS truncated at its completion reservation.
  Two selected pairs are not a rate and do not establish a cause; no
  completion-rate claim is made either way.
- **Unchanged by #385:** VerifiMind application code, hosted-provider routing,
  retry and failover policy (runtime failover remains disabled), tool
  availability (13 defined / 8 active / 5 temporarily unavailable), the policy
  texts (Privacy v2.7 / Terms v2.6) and their standing registration-notice
  promise, and the authentication layer, which remains deployed dark with no
  gate variable set.
- **MCP Registry manifest** `3.44.0` — published by the GitHub Release for this
  version, which had not been cut at this conversion; Registry `3.43.0` remains
  the live package. (Superseded: no v0.5.67 Release was cut, and 3.44.0 was
  never published. The v0.5.68 Release, which also covers v0.5.67, published
  3.45.0 on November 6, 2026.)

### Also deployed: completion diagnostics (#368)

PR #368 adds one diagnostics envelope to each agent result: a nullable,
re-validated snapshot of the completion attempt (provider, model, status,
completion reservation sent, provider-reported completion and reasoning token
counts, reasoning share, scope, note). Groq attempts carry a snapshot; other
providers report `unsupported`. It is designed as observability only: the
requests sent to providers and the routing, retry, failover and verdict logic
are unchanged, and the `summary` detail level keeps its previous bytes. Its
review found three hardening items. The first could change a result: in rare
failure paths, a fault inside the diagnostics could replace a stage's original
result or error detail. #396 repaired it (see the update above). Two remain
open: after a retry, the diagnostics can report an earlier attempt's snapshot
as the final one; and a received but empty or inconsistent provider response
can be reported as no response, or with an inconsistent reasoning share.

---

## v0.5.66 - Runtime Currency (October 18, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`2903bb8d3ec4a24e143b359d52b77920ffa8fe25` (PR #382), whose parents are the
public base `a65b3aec209ef223aa61f7b6b36868fa4d01bede` and the CTO-reviewed head
`5a56e137c079c0a48fc6090ddc03835c740227f6`. The merge tree
`a05076e23cbf46e655ae91dd96734dae6ce6d4d4` is identical to the reviewed head's
tree, which is the tree every hosted check (9 of 9) and the pre-merge smoke
exercised. The merge landed at 2026-10-18 03:04 UTC (11:04 in Malaysia, the
operator's timezone). Cloud Build `019112d5-b6b8-4497-a136-3276df9038f9` ran
from the exact merge source (`COMMIT_SHA` bound; Python 3.12.12; the build log
lists the installed pins) and produced image
`sha256:fc705da94716925264c316b99ccba695258635f4361895458de634ff933fd5de`; revision
`verifimind-mcp-server-00517-l2d` took 100% of traffic at 03:06 UTC with a
configuration identical to its predecessor `00516-48g`. The ambient service
notice was then refreshed on the same image as the configuration-only revision
`verifimind-mcp-server-00518-pkp` (04:33 UTC), which now serves. The v0.5.63
authentication layer remains deployed dark; no gate variable is set.

This release moves five exact pins of the hosted runtime stack **as one tested
set**, in both manifests (`mcp-server/pyproject.toml`, the deployment dependency
authority, and `mcp-server/requirements.txt`, the CI mirror) and nowhere else in
the pinned set. The five Dependabot proposals (#370, #371, #373, #374, #375)
are superseded by this one change because every merge under `mcp-server/**` is
a production deployment, and one production transition is one tested release.

| Package | From | To | Upstream delta relevant to this service |
|---|---|---|---|
| FastMCP | 4.0.5 | 4.0.10 | Fixes only: resource-template literal and query matching, completion visibility returned to the 4.0.5 behaviour (4.0.8), a bounded template-pattern cache, OAuthProxy upstream refresh-token revocation, stdio teardown. The `mcp` SDK pin stays **2.2.0**, so the advertised protocol era (`2026-07-28`) and the handshake eras are unchanged. |
| Starlette | 1.6.0 | 1.7.0 | Requires AnyIO 4 (already installed); `Vary: Origin` on every normal CORS response; consistent handling of malformed `Host` headers and IPv6 authorities; `BaseHTTPMiddleware` runs background tasks only after the response is sent; an experimental OpenTelemetry middleware that this service does not add. |
| FastAPI | 0.141.1 | 0.142.2 | Native OpenTelemetry support that stays inactive unless an OpenTelemetry SDK provider is configured or OTLP exporter variables are set (neither is the case for this service: only the API package is present, as a FastMCP dependency); a fix for repeated endpoint wrapping in included routers; startup tolerates a failed automatic OpenTelemetry configuration. |
| uvicorn[standard] | 0.53.0 | 0.54.0 | HTTP/2 response trailers and `103 Early Hints` in the experimental, opt-in HTTP/2 implementation; the HTTP/1.1 server this service runs is unchanged. |
| cryptography | 50.0.1 | 50.0.2 | Wheels rebuilt against OpenSSL 4.0.3; PyO3 0.29.2; free-threaded CPython 3.15 wheels added; no API change. |

- **Third-party notices re-bound** — `mcp-server/THIRD_PARTY_NOTICES.md` now
  cites the cryptography 50.0.2 sdist and x86_64 wheels, with their PyPI
  digests and Trusted Publisher attestations re-verified for this version; the
  three license texts are byte-identical to the 50.0.1 texts and remain
  reproduced verbatim with their SHA-256 receipts, now bound to the 50.0.2
  installed paths. `test_third_party_notices.py` pins 50.0.2. This is the test
  that failed on Dependabot's cryptography-only proposal (#374): the notice
  binds the license evidence to the exact artifact, so a pin cannot move
  without it.
- **No open security advisory** applies to any of the five packages at the
  time of this candidate (Dependabot alerts: none open; `pip-audit` on the
  candidate set: clean). This is currency work, not an incident response.
- **Unchanged:** VerifiMind application code, hosted-provider routing, retry
  and failover policy (runtime failover remains disabled), tool availability
  (13 defined / 8 active / 5 temporarily unavailable), the policy texts
  (Privacy v2.7 / Terms v2.6) and their standing registration-notice promise,
  and the authentication layer, which remains deployed dark with no gate
  variable set.
- **MCP Registry manifest** `3.43.0` — published by the [v0.5.66 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.66)
  on October 18, 2026 at 05:08 UTC (13:08 in Malaysia) through the registry
  workflow; API-verified live and marked latest. The Release tag resolves to
  `623f0203`, the docs-only truth-conversion merge that followed the
  deployment; its `mcp-server/` subtree and `server.json` are identical to the
  deployed merge `2903bb8d`, and the Release notes name that merge.

Post-deploy verification (October 18, 2026, 04:21–04:34 UTC): a paced anonymous
read-back passed 20 of 20 checks (`/health` 0.5.66, healthy, `protocol_version
2026-07-28`, Firestore connected, inference live; server card in agreement;
containment 8/8; OAuth discovery served and endpoints dark; three handshake eras
and the sessionless 2026-07-28 era with `server/discover`; Terms v2.6 / Privacy
v2.7 dated October 15, 2026). The versioned smoke oracle passed 48 / 0 stop /
0 instrument against production after a known-positive on local keyless servers
of both trees, where exactly the four version legs fired on the previous tree
(v0.5.65) and every leg passed on the deployed tree. **Post-deploy Trinity, as
observed: one anonymous run — X real, Z real, CS unavailable** (the Groq
completion output for CS was truncated at its 3,775-token reservation and
labelled `PROVIDER_OUTPUT_TRUNCATED`); outcome `partial`, 36 s; the
honest-degradation contract held (analysis marked incomplete, confidence
withheld, recommendation capped, CS analysis block withheld, nothing written to
history); no failover attempt. One run is not a reliability figure: the
pre-merge smoke on this identical tree completed X/Z/CS real/real/real locally,
and the Z/CS completion-reservation limitation recorded in
[`SERVER_STATUS.md`](SERVER_STATUS.md) remains the standing condition, not a
regression of this release. The typed BYOK failure contract held (invalid key →
`BYOK_AUTH_FAILED` per stage, decision surface withheld).

---

## v0.5.65 - Registration Date Amendment (October 15, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`ba9b20a6784f15dd56f4bab2d9a82da0c489a665` (PR #377), whose parents are the
public base `9d87787cca40bd1c16a428e0d1ff2e96d657b6e4` and the merged head
`c668fe6319e16eeb3f9f04cb72c23b00056578ae` (the reviewed head `6a26526` plus its
identity commit). The merge tree `a73cbbda109708f90b08d9f654ca9e7a81467c75` is
identical to the head's tree, which is the tree every hosted check exercised.
The merge landed at 2026-10-15 14:49 UTC (22:49 in Malaysia, the operator's
timezone), inside the day the policies name. Cloud Build `da4c87ec-d836-452b-a312-6c64178cb389`
ran from the exact merge source (`COMMIT_SHA` bound) and produced image
`sha256:4796119eeedf65bb92d9ae492a112abc19cd357fb73e2685d90ed58b7cb9e13a`; revision
`verifimind-mcp-server-00515-q9f` serves 100% of traffic with a configuration
identical to its predecessor `00514-dnc`. The v0.5.63 authentication layer
remains deployed dark; no gate variable is set.

This release changes served policy text and nothing else. Privacy Policy
v2.6 and Terms v2.5 (September 22, 2026) announced that from October 20, 2026
the four execution tools would require a free registered account. The
authentication lane that would enforce that requirement is still deployed dark,
and the proof steps in front of its activation carry no calendar date, so the
announced date could not be met. Rather than let a false date stand on two public
legal pages in two languages, this release publishes **Privacy Policy v2.7 and
Terms v2.6, effective October 15, 2026**: the registration requirement will take
effect on a date announced on those pages at least 14 days in advance, and not
before. Anonymous execution continues.

- **Policy text, one source** — every carrier of the fixed date (Privacy
  Sections 2, 3, 5 and 8 and the Bahasa Malaysia mirror; Terms Section 3)
  renders the standing promise from `policies/activation_notice.py`, whose
  `REGISTRATION_GATE_EFFECTIVE_DATE` is now `None` until an activation release
  sets it. Each policy's Changes section names the date it replaces. The
  revision defers a restriction and is effective on publication; the 14-day
  promise for future material adverse changes is unchanged.
- **Publication dates rendered, not retyped** — both policies' "Published and
  effective" lines (English and Bahasa Malaysia) render from the same ISO
  constants the JSON carriers at `/privacy` and `/terms` serve, so the two
  cannot drift. Those constants are the release-identity edit point: the
  identity commit `c668fe6` set them to the publication day, October 15, 2026.
- **Tests follow the state** — the policy-notice tests check whichever state
  the constant is in: an announced date must fall at least 14 days after the
  announcing revision's effective date and must appear in every carrier; an
  unannounced state must render the promise in every carrier and may name the
  replaced date only in the Changes sections.
- **No behaviour change** — the registration gate (default-off), the HTTP
  authorization boundary, routing, providers, legacy-UUID containment and the
  pinned dependency set are untouched.
- **Identity** — `SERVER_VERSION` 0.5.65 on both constants; Registry manifest
  3.42.0 — published by the [v0.5.65 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.65)
  on October 15, 2026 at 17:47 UTC through the registry workflow (API-verified live).

Post-deploy verification (October 15, 2026, 15:10–16:30 UTC, anonymous GET):
`/health` 0.5.65 healthy with `protocol_version 2026-07-28`; `/privacy` v2.7 and
`/terms` v2.6 with `effective_date 2026-10-15` in JSON and on both HTML pages, in
both languages; the CTO's post-merge verification hashed both JSON content
strings and both HTML pages against the exact merge source (four SHA-256
matches); the contained account routes keep their maintenance `503` and the
transport stays stateless. **Trinity:** no post-deploy Trinity run was made for v0.5.65
— the change is policy text only, and no reliability figure is claimed; the
Z/CS headroom limitation recorded in [`SERVER_STATUS.md`](SERVER_STATUS.md)
remains.

## v0.5.64 - Protocol Currency (September 24, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`2685d4c7d80bb1727a602d1e1ea23f6627958645` (PR #362), whose parents are the
public base `4bd1f327c03a19c447d955ae10fad4b8b430a6ae` and the merged head
`25a15d75b46062c804f413bb13e5b7d9b511e9eb`. The merge tree is identical to the
reviewed head's tree, which is the tree every hosted check and the pre-merge
smoke exercised. The merge landed at 2026-09-24 12:26 UTC (20:26 in Malaysia,
the operator's timezone). Cloud Build `50896a37-f06e-484a-beb8-6647435f0eb6` ran
from the exact merge source (`COMMIT_SHA` bound) and produced image
`sha256:c0844f5a84aca42d8272ce62083087034cb874173389391965998fc2f566db49`; revision
`verifimind-mcp-server-00513-klm` serves 100% of traffic with a configuration
identical to its predecessor `00512-hgk`. The v0.5.63 authentication layer
remains deployed dark; no gate variable is set.

This release moves the hosted MCP service to the current framework pair as
one tested set: **FastMCP 3.4.7 → 4.0.5 and MCP SDK 1.28.1 → 2.2.0**. The two
pins are coupled (FastMCP 4 requires MCP 2), so they change together in both
manifests and nowhere else in the pinned set; two transitive packages appear
(`mcp-types 2.2.0`, `httpx2` — 2.13.1 in the deployed image).

- **MCP protocol currency** — the SDK's latest protocol version moves from
  2025-11-25 to **2026-07-28**; `/health` advertises it as `protocol_version`
  and the stateless mount serves the sessionless modern era (verified at
  runtime: `tools/list`, `resources/list`, `resources/read` and `tools/call`
  with no `initialize`, and `server/discover` declaring `2026-07-28`).
  Handshake-era clients negotiate exactly as before (up to 2025-11-25; the SDK
  default era unchanged), and the era-gated transport tests that skipped under
  MCP 1.x now run.
- **Authorization boundary, registration gate and legacy-UUID containment
  unchanged** — both gates remain default-off, the contained routes keep their
  maintenance `503`, and the public `ToolResult` import is preserved.
- **MCP Registry manifest** `3.41.0` — published by the [v0.5.64 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.64) on September 24, 2026 (API-verified live).

Post-deploy verification (September 24, 2026, 12:30–12:55 UTC): a paced
anonymous read-back passed 20 of 20 checks (containment 8/8, OAuth discovery
served and endpoints dark, three handshake eras, the modern era with
`server/discover`, dated policies); the versioned smoke oracle passed
47 / 0 stop / 0 instrument against production after a known-positive test on
local servers of both frameworks, where exactly the version and protocol-era
legs fired on the previous framework. **Post-deploy Trinity smoke:
one anonymous run, X/Z/CS = real/real/real, complete** (36 s; Z used 2,625 of
4,096 and CS 3,204 of its 3,740-token Groq completion reservation), and the
invalid-key probe returned typed `BYOK_AUTH_FAILED` per stage with the
decision surface withheld. One complete run is not a reliability figure: the
pre-merge smoke on this same tree and on the previous framework saw CS fail on
Groq at that reservation, and the Z/CS headroom limitation recorded in
[`SERVER_STATUS.md`](SERVER_STATUS.md) remains.

No application code, hosted-provider routing, retry or failover policy, or
tool-availability change is included; the delta outside the version identity
is two dependency pins in `pyproject.toml` and `requirements.txt`.

---

## v0.5.63 - Authentication Foundation (September 22, 2026)

**DEPLOYED, DARK.** Production deployment is bound to merge commit
`07b422f103cb7227bdddafe1994742de38eb233d` (PR #346), whose parents are the
public base `4e357fecf98bab5e83e77ac0746b2197ad88bd45` and the merged head
`8cd78bbc951903bee58ac4b7597405b5df9e210a`. The merge tree is identical to the
tree exercised locally and by every hosted check. The merge landed at
2026-09-21 16:24 UTC, which is 00:24 on September 22 in Malaysia, the
operator's timezone and the date the policies carry. Cloud Build
`6b1216e9-94dc-45ef-8f3a-788b3d02dda4` ran from the exact merge source;
revision `verifimind-mcp-server-00508-dj8` serves 100% of traffic with an
unchanged configuration and **no gate variable set**, so both gates sit at
their default: off.

Post-deploy read-back: `/health` 0.5.63; Privacy v2.6 and Terms v2.5 served
dated September 22, 2026 in English and Bahasa Malaysia; all eight legacy
identity routes still answer the maintenance `503`; the OAuth endpoints answer
`503` while dark; anonymous MCP `initialize` answers `200` with no challenge
and no session header. A real MCP client connected on its first call across
the deploy.

**Post-deploy Trinity smoke: not clean.** Two anonymous runs, neither fully
complete. Run 1 returned X real, CS real and Z on fallback, with four
structured fields missing from Z's answer. Run 2 returned X and Z real and CS
truncated at its 3,652-token effective completion reservation. In both, the
quality gate failed closed, the recommendation was capped at REVISE, aggregate
confidence was withheld and human review was required; nothing was silently
mocked. This is the standing hosted Z/CS limitation recorded in
[`SERVER_STATUS.md`](SERVER_STATUS.md). The same failure classes were observed
on the two previous revisions, and this version does not change the agent
prompts, provider calls, token budgets or response parsing.

This release adds a native OAuth 2.1 authorization layer for the hosted MCP
service and publishes the policy texts that announce it. **Nothing is activated
by this version:** credential issuance and MCP enforcement sit behind two
independent gates, both default-off, and every tool that is anonymous today
stays anonymous.

- **OAuth 2.1 authorization server (Authlib), dark by default** —
  authorization-code and refresh-token grants, S256-only PKCE, standards-bound
  discovery metadata, opaque credentials stored as hashes, issuer, audience,
  resource and scope validation, and a transactional credential lifecycle with
  revocation. Identity is an email address verified with a one-time code; there
  is no third-party identity provider. The two discovery documents are served
  while the endpoints they name answer `503`.
- **HTTP authorization boundary for `/mcp`, dark by default** — when enabled,
  an unauthenticated protected request is answered with `401` and the RFC 9728
  resource-metadata pointer, so OAuth-capable MCP clients can discover the
  authorization server. A token-store outage answers `503`, never an open gate.
- **Legacy-UUID containment retained in full** — the eight legacy identity
  routes keep answering the request-blind maintenance `503`. With the gate
  enabled `GET /mcp/test` stays request-blind too: the boundary passes through
  that one exact pair, and tests bind the exemption to the maintenance route in
  both directions.
- **MCP transport** — the mount runs stateless HTTP, so a request no longer
  depends on reaching the instance that created its session, and `ToolResult`
  is imported from FastMCP's public surface.
- **Privacy Policy v2.6 and Terms v2.5, published September 22, 2026** —
  advance notice that from **October 20, 2026** the four execution tools
  (`consult_agent_x`, `consult_agent_z`, `consult_agent_cs`,
  `run_full_trinity`) will require a free registered account. Until that date
  the eight active tools remain available anonymously. The notice is given
  28 days ahead; the Privacy notice is mirrored in Bahasa Malaysia.
- **Groq BYOK catalogue** — `qwen/qwen3.8-27b` added as a fast option and
  placed, conservatively, in the 8k-TPM admission set; Groq catalogue
  verification date 2026-08-29. The hosted default is unchanged, and the new
  id is used only if a caller selects it. *An earlier wording of this entry
  said no provider-catalogue change was included. That was wrong: this change
  had been part of the branch since August, and the sentence was checked
  against the final commit's diff instead of the release's.*
- **Dependencies** — `Authlib`, `joserfc` and `cryptography 50.0.1` are pinned
  in both manifests, with third-party licence texts and artifact-bound
  verification tests.
- **MCP Registry manifest** `3.40.0`, published by the v0.5.63 GitHub Release
  on September 23, 2026 (tag at the exact release merge); API-verified live.
- **Review** — a scoped source-security review passed at head
  `d5942cc8ab14844d7bf8e61f3f9d50d24b9964f5` in two independent sessions on
  two platforms, each with stated limits. The final commit `8cd78bb` changed
  only version, policy-date and changelog identity and their tests (22 files)
  and was not separately re-reviewed before the human merge. No isolated
  staging run preceded this deployment.

No hosted-provider routing, retry or failover policy, or tool-availability
change is included; hosted defaults are unchanged. Turning enforcement on is a
separate, later release decision and is not part of this version.

---

## v0.5.62 - Observability Truth (August 21, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`b434979ea68da0a2326ad3f62dac30888b93dfcd` (PR #340), whose parents are the
public base `398700276c22230a9dc0a64ecd4196f43f921f07` and the T-PASSED head
`73b3fe2049f1764437d278d43b68a6bbc3f89bcb`. Cloud Build
`e3ca9551-0292-4b02-9cbf-0cc2b92daa3e` ran from the exact merge source;
revision `verifimind-mcp-server-00496-g7s` serves 100% of traffic. Post-deploy
smoke: `/health` 0.5.62 with `Cache-Control: no-store`; live Trinity
**X/Z/CS = real/real/real** with the quality gate passed; `tool_invoked`
events live-verified in structured logs; first production effective-ceiling
receipt captured (CS at 89.5% of a 3,708-token provider reservation).

This observability release makes tool activation and completion budgets
measurable without changing any validation behavior:

- **`tool_invoked` run-lifecycle event** — a name-only, allowlisted event
  emitted at the `tools/call` boundary, so per-tool activation frequency is
  countable from structured logs for the first time. Unknown or unlisted
  names are never echoed; no arguments, payloads, or user content are logged.
- **Effective-budget token monitors** — Z and CS token monitors now report
  the provider-effective completion reservation as `ceiling` while preserving
  `configured_ceiling` and disclosing `ceiling_source`, so an admission-clamped
  budget (the v0.5.61 truncation mechanism) is visible instead of masked.
  When a stage makes no provider call, the monitor reports a null ceiling
  rather than inventing one.
- **v0.5.61 release-receipt repair** — `README.md`/`CHANGELOG.md` receipts
  corrected to the deployed evidence and the public docs contract (280 checks)
  now rejects the prior merge/build/Registry identities.
- **`server.json` encoding repair** — the four double-encoded tool
  descriptions (escaped em-dash/arrow sequences rendering as mojibake on the
  MCP Registry) restored to the intended characters, riding this Registry
  manifest change.

No hosted-provider routing, runtime failover policy, provider catalogue,
tool-availability policy, or dependency changes are included. The Trinity
validation pipeline's behavior is unchanged; this release only measures it.

- **Version surfaces:** runtime `0.5.62`; MCP Registry manifest `3.39.0`,
  API-verified live with the repaired tool descriptions.
- **Review chain:** T S142 review → T S144 EXACT-HEAD TECHNICAL PASS at
  `ff24dc1` → Alton-authorized identity commit `73b3fe2` (RNA S147) →
  T S146 exact-head rebind PASS → human merge and auto-deploy.

---

## v0.5.61 - Framework Maintenance (August 18, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`ba02fd0262ff91fb9452d2f025ee7e7cb7c59fea` (PR #338), whose parents are the
public base `f289f2796da1f7ed95fcf72a1abdd25d57f63c63` and the T-PASSED head
`fa6a35aafc2f4c9e7a33aa8f4ccfca9a3fe9a1ae`. Cloud Build
`82444203-10d0-4e79-a11b-f8d7ce3ecc76` completed successfully at
2026-08-18T21:02Z with its source bound to the merge SHA; serving revision
`verifimind-mcp-server-00495-whr` carries 100% of traffic. Post-deploy smoke:
`/health` reports 0.5.61 with `Cache-Control: no-store`; a live Trinity
returned **X/Z/CS = real/real/real** with the quality gate passed and both
token monitors live — and the completion retry recovered a rate-limited Z
stage (provider-stated 4.5s wait) on an earlier smoke leg, its second
production recovery since shipping in v0.5.60.

This maintenance release updates the server framework set as one tested
unit in both dependency manifests:

- FastMCP `3.4.6` → `3.4.7` for the upstream CIMD authorization repair.
- Starlette `1.4.1` → `1.6.0` for upstream response and range-handling fixes.
- Uvicorn `0.52.1` → `0.52.3` for bounded upstream maintenance fixes.

No VerifiMind application-code, hosted-provider routing, runtime failover
policy, or tool-availability policy changes are included in this release.
Uvicorn 0.52.4 and all other dependency updates remain outside scope. The
pre-existing escaped text encoding defects in `server.json` are also unchanged
and remain a separately reviewed cleanup.

- **Version surfaces:** runtime `0.5.61`; MCP Registry
  manifest `3.38.0`.
- **Deployed truth surfaces:** `README.md` and `SERVER_STATUS.md` are bound to
  the exact merge, build, serving revision, smoke, and Registry receipts above.

## v0.5.60 - Trinity Completion (August 17, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`41d3187672d7350b35b2f5084918db805971801c` (PR #331), whose parents are the
public base `d7396c71c65a3e2a15ae7fb441d646aaf4ec5a45` and the T-reviewed head
`1c2f56a67afc8f3c865a9956925e6f669d0b281e` — four independent T review rounds
(S135–S139) preceded the TECHNICAL PASS, each contributing exact-head
counterexamples now pinned by eight discriminating regressions. Cloud Build
`d7dd84c2-053f-4e06-85d6-c0df5ad2d9cc` completed successfully at
2026-08-18T07:44Z with its source bound to the merge SHA; serving revision
`verifimind-mcp-server-00494-qr9` carries 100% of traffic. Post-deploy smoke:
every version surface reports 0.5.60, `/health` is served `Cache-Control:
no-store`, and a live Trinity returned **X/Z/CS = real/real/real** with the
quality gate passed — after an earlier smoke leg demonstrated the completion
retry's first production execution: a rate-limited Z stage slept the
provider-stated 7.5 seconds, re-executed, and **recovered**, disclosed in
`_stage_retries`, while a CS truncation on the same run was correctly NOT
retried (no provider-stated wait) and degraded honestly per-stage.

Built from live end-user testing (technical findings report
VM-TR-2026-08-13-V0559-01): the core validation product works and its
failure-handling is honest — the constraint is completion. Two of three live
Trinity runs were ending in an honest partial because two agents share one
hosted free-tier budget, the provider's own stated retry window was being
surfaced to the caller and acted on by no one, and hard failures could
bypass the per-stage degradation machinery.

### What changed

- **The Trinity now acts on the provider's stated retry window:** when a
  stage fails rate-limited and the provider says it is retryable within a
  short stated wait (≤15s), the orchestrator sleeps that interval and
  re-executes the stage once, under a 30-second per-run budget. A failed
  retry returns the same honest degraded partial as before, now with
  `retry_attempted` disclosed and a `_stage_retries` summary of what was
  attempted. Failures without a provider-stated wait deliberately do not
  retry, and nothing in the mechanism can convert a failure into a
  fabricated success.
- **Shared-provider stagger:** when Z and CS bill the same provider family
  (the hosted default), their calls are spaced by a short fixed gap to
  reduce same-window quota collision. Split-provider configurations pay
  nothing.
- **Recovery hints tell the truth about whose problem it is:** the
  catch-all's "omit BYOK params" advice never reaches a caller who sent no
  BYOK parameters; auth-shaped failures on hosted runs are attributed to
  the hosted lane. Prior-reasoning assembly now lives inside each stage's
  degradation gate, so a failure there degrades one stage instead of
  discarding completed work.
- **Completion is finally measurable:** every run emits structured
  `trinity_run_started` / `trinity_run_completed` events (any outcome,
  including hard errors), giving operations a true completion-rate
  denominator — previously only failures were instrumented. Structured-log
  agent labels are normalized to one vocabulary.
- **Template discovery repairs:** shared (`all`-agent) templates now match
  agent queries and the `all` filter — a case-comparison defect had made
  them unreachable through every query since the feature shipped; registry
  statistics now sum to the total by construction; tag filters accept the
  JSON-array shape MCP clients actually send alongside the documented
  comma form.
- **Observability:** `/health` is served with `Cache-Control: no-store`
  (intermediaries had cached a stale version during a prior rollout); the
  CS agent gains the same token-ceiling monitor Z has had since v0.5.3
  (`_cs_token_monitor`) — CS has truncated in production with no
  instrumentation.
- **Version surfaces:** runtime `0.5.60`; MCP Registry manifest `3.37.0`.

### What deliberately did NOT change

Hosted routing (X Gemini; Z/CS Groq), `runtime_failover_enabled: false`,
and the per-stage degradation contract are all unchanged. Activating the
staged failover hop chains and splitting Z/CS across providers remain
explicit human decisions, tracked separately.

## v0.5.59 - Dependency Authority (August 13, 2026)

**DEPLOYED.** Production deployment is bound to merge commit
`505951fe663aec4df2cd0b1d984ca04d4fc8f55a` (PR #329), whose parents are the
public base `fbcdd9737b079daabf4a18548fe15e252a828b16` and the T-reviewed head
`fd661e33776bde3db7f24c3d6400b5ad6b2b018c` — no unreviewed commit rode along.
Cloud Build `2a4a666c-ef70-4e10-92a2-7eb478fd3d69` completed successfully at
2026-08-13T15:00Z with its source bound to the merge SHA; serving revision
`verifimind-mcp-server-00493-rj2` carries 100% of traffic. Post-deploy smoke:
every version surface (`/health`, server-card, `/mcp/` serverInfo, root)
reports 0.5.59, and a live Trinity run returned **X/Z/CS = real/real/real**
with the quality gate passed. An initial Trinity attempt was rate-limited on
the shared hosted Z/CS provider and returned an honestly degraded partial
with typed `PROVIDER_RATE_LIMITED` stage errors and populated retry windows —
direct operational evidence that the v0.5.58 per-stage degradation contract
survived the dependency upgrades intact.

A maintenance release with no user-facing feature change, versioned because the
production image changes materially: four framework upgrades and one package
removal. It supersedes dependency PRs #317, #326, #327, and #328, which were
individually green against a base that stopped existing once any one of them
merged.

### What changed

- **Framework batch upgrade (one tested set):** FastAPI 0.140.1 → 0.141.1,
  Starlette 1.3.1 → 1.4.1, Uvicorn 0.51.0 → 0.52.1, FastMCP 3.4.4 → 3.4.6 —
  resolved, installed, and tested together rather than as four sequential
  deployments.
- **Dependency authority declared and enforced:** the production installer
  reads `pyproject.toml`, not `requirements.txt`. The PR's first head
  changed only `requirements.txt`, so CI installed the new versions and then
  silently reverted them before testing while the built image would have kept
  the old set. Both manifests are now aligned, `pyproject.toml` is documented
  in-file as the deployment authority, and a new fail-closed parity test suite
  (`test_dependency_manifest_parity.py`) makes silent drift between the two
  manifests a test failure.
- **smithery removed from the production image:** it had zero imports anywhere
  in the codebase, and the test class asserting its removal since v0.5.0 read
  only `requirements.txt` while `pyproject.toml` still shipped it — along with
  its transitive dependencies toml, typer, art, and shellingham. Only
  smithery's absence is permanently asserted in CI (its transitives could
  legitimately return via other packages); all five were verified absent in
  the exact-head real-image run.
- **CI now proves what production runs:** after the final install step, every
  exact pin is asserted against the installed environment (`pip check` plus a
  declared-vs-installed comparison), and a new `production-image-parity` job
  builds the real container image (Python 3.12 + uv — the actual production
  path, which the Python 3.11 test job cannot represent) and asserts the
  dependency set inside it with mandatory runtime receipts: the steps fail
  unless the in-container interpreter and verdict lines actually appear in
  captured output, so a probe that executes nothing can no longer pass.
- **Deploy-surface inventory closure:** the first CI run of this branch
  combined with the v0.5.58-era documentation merge surfaced two
  documentation-lane files carrying deployment-command grammar that the
  deploy-surface oracle had never classified (a latent failure on the default
  branch, invisible because docs-only merges do not trigger the test
  workflow). Both are now classified — the operator playbook as a delegating
  document, the docs-contract verifier in a new verification-oracle class
  whose members are asserted to contain no execution capability.
- **Version surfaces:** runtime `0.5.59` in both `SERVER_VERSION` carriers and
  all current-version test assertions; MCP Registry manifest `3.36.0` with the
  description updated to `v0.5.59`.

### Review trail

Four dependency PRs batched (RNA S133) → manifest-authority HOLD and repair
(T S130, RNA S134) → vacuous-probe HOLD and repair with mandatory runtime
receipts (T S132, RNA S135) → release identity assigned on T's GO (RNA, this
entry). Every hold is preserved with its evidence in the private Hub records.

## v0.5.58 - Trinity Traceability and Provider Currency (August 7, 2026)

This release repairs the flagship Trinity failure boundary discovered by live
v0.5.57 testing. Production deployment is bound to merge commit
`3019f5c4889d8334063d4a2d9243e87d96fc93a8` (PR #324), whose parents are the
reviewed base `08f136c7faaeb3150d2c399ee7fee0d7e74fe2de` and reviewed head
`67815f7bbf2070af68bdf14bea76b2b14c4d2f42`. Cloud Build
`be6ed621-c0b8-49a3-a9f3-7ba36e68c7ea` completed successfully at
2026-08-07T20:35:03Z. Hosted routing remains X on Gemini
`gemini-3.5-flash-lite` and Z/CS on Groq `openai/gpt-oss-120b`; runtime
cross-provider failover remains disabled.

### What changed

- **Truthful founder summaries:** a high Z or CS score no longer produces an
  absence-of-risk statement when that same result lists ethical concerns or
  vulnerabilities. The summary instead reports the narrower non-veto or
  non-blocker truth and directs the reader to the findings.
- **Per-stage degradation:** a provider exception in X, Z, or CS no longer
  erases successful sibling stages. Downstream agents receive only completed
  structured analysis from stages with `inference_quality: real`; the failed
  stage is marked `unavailable`, aggregate score and confidence are withheld,
  and the recommendation cannot exceed `REVISE` unless a trusted real Z veto
  requires `REJECT`.
- **Typed failure trace:** rate-limit and output-truncation failures surface as
  `PROVIDER_RATE_LIMITED` and `PROVIDER_OUTPUT_TRUNCATED`, with sanitized
  stage/provider/model attribution and bounded retry metadata.
- **Incomplete-run persistence guard:** an exception-incomplete Trinity is not
  written to shared validation history or UUID-keyed result history, even when
  persistence was requested.
- **Sanitized observability:** provider adapters no longer log raw SDK error
  bodies. Trinity failures emit structured JSON with explicit `ERROR` severity,
  a session correlation value, exception type, and no concept, prompt, response,
  key, organization ID, or billing URL.
- **Cerebras BYOK currency:** replaces two live-404 Llama IDs with the
  2026-08-06 verified catalogue (`gpt-oss-120b`, `zai-glm-4.7`,
  `gemma-4-31b`). All six remote BYOK catalogues now carry verification dates
  and a 90-day freshness/integrity contract projected into `/health`.
- **Version surfaces:** production runtime `0.5.58`; MCP Registry package
  `3.35.0`.

### Verification and deployment

- Complete pre-merge Python collection: **1186 passed, 14 skipped, 0 failed**.
- Focused v0.5.58 truth/degradation/currency contracts: **10 passed**.
- Full Python server Bandit scan: **0 medium/high findings**.
- Syntax/data parse: **115 Python files + `server.json`**.
- `git diff --check`: clean.
- Remote automation: **9/9 passed** at the unchanged reviewed head.
- RNA security review: **PASS**.
- Independent CS run 6: **PASS**, including simultaneous all-stage failure and
  exception propagation across all supported remote providers.
- Post-deploy smoke: **31 passed / 0 stop / 0 instrument**. An unforced X-stage
  production failure preserved real Z and CS output, marked X unavailable, and
  withheld aggregate confidence, directly exercising per-stage degradation.
- [GitHub Release v0.5.58](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.58)
  resolves to the exact production merge.
- The public release evidence does **not** contain a serving revision
  identifier. No Cloud Run revision is inferred from the merge or build ID.

---

## v0.5.57 - Post-Release Truth and Reliability Repair (August 6, 2026)

This bounded release resolves known defects discovered after v0.5.56 reached
production. Production deployment is bound to merge commit
`6faadef55fefe0a2347d54450f3cf29e7c56b85a` (PR #322), Cloud Build
`ca5742a7-9d55-43a7-9f8d-b7e8b19502c7`, live 2026-08-06T11:27:35Z.

### What changed

- **Registry publishability:** shortens the MCP Registry description from 148
  to 88 characters and adds a hard `<=100` regression contract.
- **Discovery truth:** replaces the stale server-card resource name `Genesis
  Master Prompt v4.2` with the version-independent live-production methodology
  identity.
- **Deletion-request reliability:** Firestore read/write exceptions and
  unexpected handler failures now return the same structured, non-enumerating
  `processed=false` HTTP 503 response. A failed persistence operation is never
  reported as successful and backend details/UUIDs are not returned.
- **Bounded opt-in history:** the shared instance-local full-result history is
  capped at the 20 newest entries, pruned before each read/write, atomically
  written, and cleared by instance replacement. Tool responses report actual
  write success rather than echoing the caller's request flag.
- **Policy single source:** removes the unused duplicate Privacy and Terms HTML
  bodies; browser and JSON policy surfaces continue to render the canonical
  policy modules.
- **Terms v2.4 / Privacy v2.5 candidate:** discloses the enforced 20-entry cap
  and preserves the explicit warning that no fixed time-based retention is
  guaranteed.
- **Release record repair:** publishes the previously missing v0.5.55 and
  v0.5.56 GitHub Releases at their exact merge commits; v0.5.56 is latest.
- **Version surfaces:** runtime `0.5.57`; MCP Registry package `3.34.0`.

### Verification so far

- Focused registration, public-truth, integrity, dashboard, and retention lane:
  **223 passed**
- Complete Python collection: **1176 passed, 14 skipped, 0 failed**
- Full Python server Bandit scan: **0 findings**
- Syntax/data parse: **113 Python files + `server.json`**
- Registry description: **88 characters**
- `git diff --check`: clean

### Deployment verification

- Merge parents are exactly the reviewed base `40a489245702d2db23b2d1f6fd8eb124e33c0f15`
  and the reviewed head `9a5d818ade9637f5a33fc89aa55c07fdba897400`; nothing
  unreviewed was included.
- Live `/health`: `0.5.57`, healthy, Firestore connected, 13/8/5 tools,
  runtime failover disabled.
- Post-deploy smoke across public truth, legal surfaces, anonymous containment,
  and one real end-to-end validation: **25 passed / 0 stop / 0 instrument**, with
  all three Trinity stages reporting real inference.
- Independent review evidence: 16 of the new regression tests fail against the
  parent commit, confirming the contracts detect the repaired behaviour.

---

## v0.5.56 - Core Integrity and Custom-Template Containment (August 6, 2026)

This bounded follow-up closes integrity gaps found after v0.5.55 reached
production. It does not re-enable coordination. Production deployment is bound
to merge commit `40a489245702d2db23b2d1f6fd8eb124e33c0f15` (PR #315).

### What changed

- **Symmetric agent quality gate:** X, Z, and CS must report explicit `real`
  inference before Trinity or standalone consult responses can publish stage
  scores, recommendations, reasoning, or a veto state; aggregate score and
  confidence additionally require all three real stages. Every partial,
  fallback, mock, unknown, or unavailable stage is withheld for human review.
- **No degraded-state propagation:** schema-generated reasoning from an
  incomplete stage is no longer passed into downstream agents or persisted as
  genuine history.
- **Z evidence integrity:** jurisdiction, compliance timeline, scoring
  breakdown, and applicable-framework evidence remain nullable for wire
  compatibility, but missing/null values explicitly downgrade quality. Required
  fields repaired from missing or null input are reported in schema diagnostics.
- **Groq completion guard:** `finish_reason=length` is rejected before JSON
  parsing, preventing token-ceiling truncation from appearing complete.
- **Custom-template containment:** `register_custom_template` and
  `import_template_from_url` fail closed for every caller. Public template reads
  expose built-ins only. The dormant importer is restricted to HTTPS GitHub
  Gist/raw hosts with public-address DNS validation, no redirects, TLS 1.2+, a
  15-second timeout, a 256 KiB streaming limit, and UTF-8 decoding.
- **Single availability contract:** runtime health, discovery, server card,
  setup, registration, policies, README, and registry metadata now agree on
  **13 defined / 8 active / 5 temporarily unavailable**.
- **Notice and log containment:** stale ambient notices claiming all 13 tools
  are available are suppressed, and provider diagnostics no longer log raw
  model response content.
- **Policy surfaces:** Terms v2.3 and Privacy v2.4 disclose the current
  containment and custom-content handling. Counsel sufficiency review remains
  a parallel human/legal lane and is not claimed closed.
- **Version surfaces:** runtime `0.5.56`; MCP Registry package `3.33.0`.

### Verification

- Focused integrity/containment/reporting lane: **75 passed**
- Full unit lane: **1055 passed, 3 skipped**
- Registration and policy lane: **79 passed**
- Integration lane: **7 passed, 11 environment-gated skips**
- Full Python server Bandit scan: **0 findings**
- `git diff --check`: clean
- Post-deploy production smoke: **24 pass / 0 stop / 0 instrument**, including
  a complete real-inference X-Z-CS chain

Production v0.5.56 and its GitHub Release were verified on August 6, 2026.

---

## v0.5.55 - Integrated Security and Public-Truth Repair (July 31, 2026)

This release consolidates the bounded, independently reviewed parts
of PRs #309, #310, and #312 on top of the post-containment `main` line, plus the
S114 bounded repair for Groq 8K TPM admission. PR #311 is not merged as
submitted: exact-head review showed its `//3` estimator rejects the measured
orchestrated CS prompt shape it claimed to fix.

### What changed

- **Discovery containment parity (#309, repaired):** MCP config, server card,
  and root `server.json` now describe all three coordination tools as
  temporarily unavailable. The CI oracle binds the exact multiset of
  `(surface, tool)` occurrences, so missing entries, duplicates, absent
  descriptions, unmarked descriptions, and a stale registry manifest all fail.
- **Anthropic thinking-model repair (#310, completed):** Claude 5 responses
  select answer text without exposing thinking blocks, receive an explicit
  thinking allowance, and fail loudly on both documented truncation reasons:
  `max_tokens` and `model_context_window_exceeded`.
- **Containment denial integrity (#312):** coordination denials no longer
  inherit an ambient marketing notice that contradicts the denial itself.
- **Groq TPM admission repair (S114-S116; PR #311 not taken as-is):**
  `GroqProvider.generate()` retains bounded input-aware preflight, then treats
  only the live-observed structured HTTP 413 `rate_limit_exceeded` response as
  provider measurement. It derives the true prompt cost and retries exactly
  once with a provider-informed completion budget. HTTP 429, generic 413,
  malformed responses, missing limits, and below-floor budgets re-raise without
  this retry. Unknown/BYOK models receive no invented universal clamp, and the
  retired Groq Scout model has been removed from the advertised inventory.
  Regression coverage pins the measured Z/CS shapes, CJK correction path,
  one-call/one-retry boundaries, and explicit 429 no-retry behavior.
- **Current availability contract:** `/health`, MCP config, `/setup`, the root
  page, server card, `/mcp/test`, and registry metadata now agree on **13
  defined / 10 active / 3 temporarily unavailable**.
- **Registration truth repair:** removed obsolete 3/6-month free-access and
  checkout marketing. Legacy response fields remain present but serialize as
  `null`; the API and UI state that registration is free and is not a
  time-limited access entitlement.
- **Policy representation alignment:** HTML and JSON policy endpoints now
  report Terms v2.2 and Privacy v2.3 with the same effective date and current
  availability/entitlement facts. Human publication approval remains a deploy
  gate.
- **Version surfaces:** runtime `0.5.55`; MCP Registry package `3.32.0`.

### Verification

- Release-focused lane: **96 passed**
- Full unit lane: **1014 passed, 3 skipped**
- Registration lane: **79 passed**
- Integration lane: **7 passed, 11 environment-gated skips**
- Provider-source Bandit scan: **0 findings**
- `git diff --check`: clean

Production v0.5.55 was independently re-verified through `/health` on August 1,
2026 before the v0.5.56 candidate was prepared.

---

## v0.5.54 - Honest Fallback Semantics (July 24, 2026)

T's Session 88 review (D-88-1) narrowed the WP-A exit: the route/version projection passed, but discovery still described **construction-time provider selection as "smart fallback"** — wording that reads as request-time failover, behavior the runtime does not execute (runtime failover is WP-B, designed but unbuilt). The label must describe the execution.

### What changed
- **`get_public_contract()` now names the semantics**: routing entries carry `construction_fallback` (renamed from the ambiguous `fallback_provider`), plus top-level `runtime_failover_enabled: false` and a one-line `fallback_semantics` statement. WP-B flips the flag ONLY after deploy + failure-injection evidence.
- **`/health`** serves `runtime_failover_enabled: false` + `fallback_semantics`; `features.smart_fallback` → honest pair `construction_fallback: true` / `runtime_failover: false`.
- **MCP config Z/CS tool descriptions were still v0.3-era** ("Claude if BYOK, else Gemini FREE") — now GENERATED from the truth contract (`hosted: <model> via <provider>`); hosted-option copy no longer says "developer-provided Gemini key" (multi-provider free tier); features block carries the honest pair.
- **`/setup` + startup banner** drop the "smart fallback" suffix; hosted routing display says "construction fallback".
- **Cerebras copy account-qualified** (T criterion 6): the blanket "FREE — 1M tokens/day" guarantee replaced with "free tier available; limits vary by account" across MCP config, provider docstrings, and the BYOK guide.
- **BYOK guide currency sweep**: the guide's model tables had missed v0.5.51/v0.5.53 (still listed `gemini-2.5-flash`, `mistral-medium-3`) — corrected to `gemini-3.5-flash-lite` / `mistral-medium-3.5`.
- **NEW `test_v0554_honest_fallback.py` (13 tests)**: required-current AND forbidden-stale assertions across /health, /setup, MCP config (rendered) + source backstop — T's exit criteria 1-7 as permanent CI.
- Version surfaces: both constants, 12 version tests, `server.json` (registry `3.31.0`).

### Verification
- 772 unit + 79 registration + 7 integration tests green (13 new), coverage 74.64%
- Content: copy/semantics + one JSON field rename on /health; hosted routing itself UNCHANGED (X/Z/CS untouched)

**PR:** #303. T S88 review completed in the owner-controlled audit record.

---

## v0.5.53 - Mistral Currency + Ollama Contract (July 23, 2026)

Two lanes from Alton's model-diversity direction (S78): the **EU-sovereignty BYOK lane** (Mistral) and a health check on the **keyless local open-source path** (Ollama).

### What changed
- **Mistral BYOK default `mistral-medium-3` → `mistral-medium-3.5`** (live-verified on a real key 2026-07-22: chat probe OK; 25k TPM / 50 RPM observed — more headroom than Groq's 8k). `mistral-medium-3` retained for continuity. Jurisdictional diversity (US frontier + EU sovereign + open weights) is a genuine Layer-2 model-diversity axis. Thanks to the v0.5.51 truth contract, the menu change propagates to /health, /setup, and the server card with zero copy edits.
- **Ollama SDK boundary tested for the first time** (the provider shipped in v0.4.x with zero boundary tests — the same gap class Gemini had before resilience batch 2). 10 mocked-httpx contract tests: keyless construction, request shape (`num_predict`, `stream:false`, schema-guidance injection), token-field mapping, fence-strip/prose-extraction, error propagation.
- **FINDING F-RES-3 (pinned, routed):** Ollama's parse-failure path returns `_inference_quality: "real"` while shipping `{"raw_response", "parse_error"}` content — unlike Gemini/Groq, which mark the same situation `"fallback"`. Downstream quality gates would not fire on an Ollama parse failure. Candidate fix routed to the parse-ladder lane (with F-RES-2); behavior pinned so any change is conscious.
- Version surfaces: both constants, 12 version tests, `server.json` (registry `3.30.0`).

### Verification
- 760 unit + 79 registration tests green (12 new), coverage 73.99%
- Mistral: PRE-verified via direct live API probes (models list + chat completions on `mistral-medium-3.5` and `mistral-medium-3`); hosted free-tier routing UNCHANGED (X/Z/CS untouched)

**PR:** #302.

---

## v0.5.52 - Discovery Truth Repair (July 22, 2026)

T's Session 87 verification (WP-A, P0) found the v0.5.51 truth contract only **partially projected**: `/setup` still claimed "Gemini 1.5 Flash" powered the X seat, described hosted Z/CS as "Claude (if BYOK) or Gemini", carried a `X (Gemini) -> Z (Claude/Gemini)` flow, stamped the free coordination tools "Pioneer tier", and miscounted the tool composition; the startup banner told the v0.3-era routing story; and `/mcp/test` actively told users to "Upgrade to Pioneer for coordination tools" — a false paywall claim (everything is free since v0.5.28).

### What changed
- **`/setup` trinity descriptions, flow, and banner now project from `get_public_contract()`** — same anti-drift mechanism as v0.5.51, extended to the surfaces it missed.
- **`/mcp/test` message corrected**: "All 13 tools (Trinity + templates + coordination) are free for everyone."
- **All "Pioneer tier" stamps removed** from tool descriptions (MCP config + server card + setup); tool composition corrected to "4 Trinity + 6 template + 3 coordination".
- **NEW `test_v0552_discovery_truth.py`**: renders the ACTUAL handlers and scans source + payloads for the named stale-claim shapes — T's audit findings become permanent CI. The source-scan caught 6 further "Pioneer tier" stamps my manual sweep missed, pre-merge.
- Version surfaces: both constants, 11 version tests, `server.json` (registry `3.29.0`).

### Verification
- 748 unit + 79 registration tests green, coverage 73.43%
- WP-A exit: cross-surface agreement tests prove `/health`, `/setup`, MCP config, and root serve one truth; live GET evidence recorded post-deploy

**PR:** #301.

---

## v0.5.51 - Public Truth Contract + Gemini Currency (July 22, 2026)

Implements the P0 from T's Session 85 **Live Publication Truth Audit** (D-85-2): every endpoint returned 200 while the discovery surfaces (`/setup`, MCP config, `/health`, landing data) *disagreed with each other* about models, routing, and versions — one surface still claimed "Gemini 2.0 Flash," another denied that per-agent routing exists. "Availability is not currency."

### What changed
- **NEW `verifimind_mcp/contract.py` — the canonical truth object.** `get_public_contract()` generates version + per-agent free-tier routing + BYOK provider menus from the live runtime constants. Surfaces now PROJECT from it instead of hand-maintaining copy: `/health` gains `free_tier_routing`, the root feature list and server-card copy are generated, and the false "per-agent selection is not supported" claim is corrected. A new anti-drift test suite asserts surface↔contract agreement, so the next migration that misses a surface fails CI instead of shipping a contradiction.
- **Gemini currency (Alton + live-verified 2026-07-22):** free-tier X default `gemini-2.5-flash` → **`gemini-3.5-flash-lite`** (GA; Google's documented migration target; "structured JSON parsing" strength = the X-seat workload; direct responder — no thinking-token burn). BYOK menu adds **`gemini-3.6-flash`** (GA frontier) and retains `gemini-3.5-flash` (thinking model — budget output accordingly), `gemini-2.5-flash`, `gemini-3.1-pro-preview`. All IDs live-verified via ListModels + generateContent on the free-tier key.
- **Coordination template MACP v2.5 (#77, T-approved):** handoff records now stamp `MACP v2.5 "Loop Engineering"` (was v2.2 "Identity" — the acknowledged Gate #6 lag, now retired).
- Version surfaces: both `SERVER_VERSION` constants, 10 version tests, `server.json` (registry `3.28.0`).

### Verification
- 742 unit + 79 registration tests green (14 new contract tests), coverage 73.43%
- **PRE-deploy live smoke through the production XAgent path** on `gemini-3.5-flash-lite`: schema-valid, 7 genuine reasoning steps, no synthetic fills. (An ad-hoc prompt without the Genesis structure DID produce mis-keyed steps — evidence the prompt architecture, not luck, carries the contract.)

**PR:** #300.

---

## v0.5.50 - Honest Registration Degradation (July 20, 2026)

Resolution of **F-RES-1**, the headline finding of the Foundation Inspection resilience pass (Hub #81): with Firestore unavailable, `POST /early-adopters/register` returned a full success response — "Your UUID is your access key — save it" — for a UUID that was **never persisted** and would never resolve at `/whoami`, the status endpoint, or the dashboard. The degradation was disclosed only to the server log, never to the user. Decision by Alton (option a: disclose, keep availability); the behavior change consciously updates the pinned F-RES-1 contract test.

### What changed
- **`RegistrationResponse.persisted`** (new field, default `True`): the Firestore-unavailable branch now returns `persisted: false`, an explicit *"your registration was NOT saved — no data was stored, please try again"* message, and no benefit promises. The endpoint stays available (no 5xx) — honest degradation, not hard failure.
- **`/register` page**: the form JS branches on `persisted === false` and shows the retry error state instead of the success screen — a 200 with an unsaved record can no longer masquerade as a completed registration.
- **`/health` gains `firestore`** (`connected` | `unconfigured` | `error`): persistence degradation is now *observable*. The structural lesson — prior health checks never covered the storage dependency, so a silent-orphan window could not be seen from outside.
- Version surfaces: both `SERVER_VERSION` constants, 9 version-assertion tests, `server.json` (registry `3.27.0`).

### Forensics (verify-before-invite discipline)
Before acting on the finding, the funnel was live-probed end-to-end (register → persist → resolve → cleanup: healthy today) and GCP logs swept for the degradation signature — zero occurrences within the 30-day log-retention window; earlier eras are unqueryable by retention, which is exactly why `/health` now carries the signal permanently. A public re-registration invitation for anyone whose UUID does not resolve follows separately.

713 unit tests pass (3 skipped), coverage 71.98%. **PR:** #295.

---

## v0.5.49 - Groq Migration + CIDR Layer (July 16, 2026)

Deadline-driven model migration (Groq decommissions `llama-3.3-70b-versatile` on **August 16, 2026**) bundled with the first CIDR-range blocklist layer and MCP protocol-version reporting. The free-tier stack becomes the "frontier + open-source" hybrid T+L designed (D-65-6/7/8): Gemini 2.5 Flash (frontier) + GPT-OSS 120B (open-source) as the two free pillars. 637 unit tests pass (3 skipped); every new model ID live-verified against the Groq API before listing.

### What changed
- **Groq default → `openai/gpt-oss-120b`** (D-65-6). Live verification caught that the migration plan's bare `gpt-oss-120b` **returns 404** — Groq namespaces the ID. Aspirational-name class error prevented for the third release running (v0.5.47 caught `gemini-3.1-pro`; the verify-before-listing rule pays again).
- **Groq fast option → `qwen/qwen3.6-27b`** (D-65-7) replacing deprecated `llama-3.1-8b-instant`; `meta-llama/llama-4-scout-17b-16e-instruct` retained. First Qwen model in production BYOK ("models as features").
- **Reasoning-model output handling:** `<think>…</think>` blocks now stripped in the shared JSON-extraction path (`strip_markdown_code_fences`) — Qwen3.x prefixes answers with thinking tags that would otherwise break structured parsing for every provider path.
- **`/health` now reports `protocol_version`** (MCP SDK `LATEST_PROTOCOL_VERSION`; AY/AZ ask from the MCP 2026-07-28 RC assessment) so clients can check compatibility pre-connect.
- **Scanner #27 + CIDR layer (PR #281, merged 2026-07-16):** `45.148.10.194` (CONFIG_SECRET_SCANNER — 959 GET/72h, 949×404, zero leak) is the **4th** confirmed-malicious IP from `45.148.10.0/24`, meeting the pre-agreed threshold (v0.5.48 watch-item). NEW `BLOCKED_CIDRS` layer blocks the whole /24 (`CONFIG_SECRET_SCANNER_NET`) — exact-match wins first, CIDR fallback catches unlisted successors; malformed-XFF-safe; IP-version-matched. Sentinel 30-day sweep: 7 IPs from this /24, zero benign traffic ever. T (CTO) formally approved both decisions separately.
- **BYOK_GUIDE table refresh:** correction-propagation sweep aligned all provider rows to `PROVIDER_CONFIGS` (OpenAI `gpt-5.5`, Mistral `mistral-medium-3`, Cerebras `llama-3.3-70b` — v0.5.47 currency had missed the guide).
- **TPM-admission clamp (post-deploy smoke catch, fix-forward same hour):** Groq's on_demand admission rejects any request whose input + `max_tokens` reservation exceeds the model's TPM limit — and both new models sit at **8,000 TPM** (llama-3.3 was 12,000, which silently absorbed the v0.5.46 `8192` reservation; limits live-read from `x-ratelimit-limit-tokens`). The first post-deploy Trinity smoke 413'd (`Requested 8106 > 8000`). Completion reservation now clamped to `4096` for the two 8k-TPM models — observed Z/CS outputs run ~1k tokens, so ~4× headroom, zero quality impact. Post-fix smoke: real/real/real.
- **Deps:** uvicorn 0.51.0 (#277), fastmcp 3.4.4 (#278); `mcp` stays pinned 1.28.1.

### Watch-items
- Cerebras `llama-3.3-70b` default: unverifiable without a key (no CEREBRAS_API_KEY held); Groq's llama-3.3 sunset may foreshadow Cerebras — monitor.
- Groq deprecated IDs remain live upstream until Aug 16; users pinning them explicitly get provider-side errors after that date.

### Why
Migrating 31 days before the decommission cliff, not after it. The hybrid free-tier stack structurally embodies the model-heterogeneity thesis (the infrastructure IS the methodology), at zero burn-rate. The CIDR layer ends per-IP whack-a-mole against a subnet with zero benign history — forecast (70%): the next `45.148.10.x` scanner is silently 403'd with no deploy.

**PRs:** #277, #278, #281, this release PR.

---

## v0.5.48 - Scanner Cluster Block (June 28, 2026)

Security-hygiene batch: three config/secret/RCE scanners blocked at the application layer (`BLOCKED_IPS` 23 → 26), one rotation-proof UA block added, two crawler UAs flagged for monitoring. Zero sensitive-path 200s confirmed across all three IPs. AY+AZ flagged the cluster in Report 099; Sentinel independently re-verified against live GCP logs (30-day window) before recommending action. No functional change; 613 unit tests pass (3 skipped), full suite gated in CI.

### What changed
- **Probe #24 — `45.148.10.62` (CONFIG_SECRET_SCANNER):** weekly cron scanner (four rounds Jun 5/10/17/27 ~16:00 UTC, ~30 req/session, rotating browser UAs). Probed `.git/config`, `.env` tree (18+ variants), `wp-config.php`, `phpinfo.php`, `aws.config.js`. 80×404 (67%), 36×429 (30%), 4×200 on root `/` only — zero leak. Same `45.148.10.0/24` as probe #23 (`45.148.10.15`, blocked 2026-06-18).
- **Probe #25 — `45.148.10.67` (CONFIG_SECRET_SCANNER, `TLM-Audit-Scanner/1.0`):** extreme-velocity single burst 2026-06-27 02:43:36–53 UTC (~59 req/s, 17 s, 1,000+ req). Self-identifying UA static on 100% of requests. Multi-technology credential dictionary: Stripe (`stripe-credentials.json`, `stripe-keys.json`, `stripe.env`), Terraform (`.tfvars`, `.tfstate(.backup)`), AWS Lambda (`var/task/amplify.yml`, `docker-compose.yml`, `serverless.yaml`, `next.config.*`), WordPress (`wp-config.php*`, `wp-json/gravitysmtp`, `wp-content/mysql.sql`), `.env` tree (v1/v2/v3/staging/src/srv/shop), Webmin CGI. 635×302 (HTTP→HTTPS), 364×429 (36%), 4×200 (`/`, `/register`, `/?phpinfo=1`, `/?pp=env` — all public-safe). Zero sensitive 200s. Same /24 as #23/#24.
- **Probe #26 — `93.123.109.103` (CONFIG_RCE_SCANNER, new class):** single 6-minute burst 2026-06-24 04:41–47 UTC, 180 req @ ~0.5 req/s. Primary UA Firefox/47.0 (2016-era, static); secondary Chrome/Win10 + empty UA at overlapping timestamps (proxy cluster / multi-tool). Dictionary includes `.aws/credentials` (highest-value target), `swagger.json`, `backend/config/default.yml`, `storage/logs/laravel.log`, `apis/controllers/users.js`, `admin/controllers/merchant.js`. **Escalation:** embedded Node.js `child_process.execSync` RCE probe in a query param (`?param=test?cmd=<base64: echo VULN_TEST>`) targeting JS injection (SSTI/eval). Server is Python/FastAPI — probe returned root-page HTML, zero execution, zero leak. 108×404 (60%), 64×429 (36%), 5×200 (root + ignored query params), 3×302. New signature class `CONFIG_RCE_SCANNER`.
- **UA block — `TLM-Audit-Scanner`:** substring added to `BLOCKED_UA_PATTERNS`; rotation-proof coverage for probe #25 and any successor IPs in the /24.
- **Crawler UAs `agent-tools.cloud-crawler/0.1` + `mcp-rugpull-research/1.0`:** MONITOR only — originate via Cloudflare edge `172.68.23.137`, 57 live hits all 307/redirect, no config/credential probing. No UA block at this volume; re-evaluate if >20/7d or behavior shifts to credential paths.

### /24 watch-item
Three IPs now blocked in `45.148.10.0/24` (#23 + #24 + #25) within 10 days — likely a coordinated campaign or shared rented scan infra. Per Alton 2026-06-28: **remarked as a watch-item, no CIDR `/24` block now** — revisit the CIDR decision (route to T) only if a **4th** IP from this /24 appears within ~30 days.

### Why
All three scanners were already fully deflected by existing defense layers (zero sensitive-path 200s), but L1 IP blocks convert their residual handler-reach to instant 403s at zero processing cost and eliminate recurring log noise. The RCE-probe dimension on `93.123.109.103` raises urgency above hygiene-only. No engagement-metric impact (scanner hits already scrubbed from Report 099). AY+AZ forensics + Sentinel verification 2026-06-28; Alton-approved.

**PR:** _pending_

---

## v0.5.47 - Model Currency (June 23, 2026)

Keeps the BYOK frontier-model menu current and migrates the Gemini integration to the supported SDK. All model IDs were live-verified against each provider before listing (no aspirational names). The default free-tier path (Gemini 2.5 Flash + Groq) is unchanged — cost and stability preserved. 699 tests pass; pre-deploy live Trinity smoke green on both the default and a frontier BYOK config.

### What changed
- **Gemini SDK migration** — `GeminiProvider` moved from the deprecated `google-generativeai` to the current `google-genai` client SDK, required to serve Gemini 3.x. `gemini-3.1-pro-preview` and `gemini-3.5-flash` added as BYOK/frontier options (live-verified end-to-end). The default stays `gemini-2.5-flash` (free-tier, fast, stable).
- **OpenAI → GPT-5.5** — BYOK default updated to `gpt-5.5`; added a gpt-5.x request-contract fix (`max_completion_tokens` instead of `max_tokens`; default-temperature only). gpt-4.x behavior unchanged.
- **Mistral → Medium 3** — BYOK default updated to `mistral-medium-3`.
- **Probe #23** — config/secret scanner `45.148.10.15` added to the IP blocklist (CI/CD + cloud-config + credential enumeration sweep; zero leak).

### Why
Verification quality scales with model quality — keeping the curated BYOK menu current is a user value-add ("models as features"). The Gemini SDK migration was a hard prerequisite for Gemini 3.x (the old SDK 404s on `gemini-3.1-pro-preview`). Live-verifying every ID first caught that `gemini-3.1-pro` is not a real id (the listable id is `gemini-3.1-pro-preview`). Qwen deferred to v0.5.48 (pending an API key). R-S51 (XV-verified) + T+L S45/S46/S51.

**PR:** _pending_

---

## v0.5.46 - BYOK Robustness (June 19, 2026)

Production-hardening bundle surfaced by dogfooding our own M2 P3 evaluation — every fix serves real BYOK users *and* unblocked the clean 100/100 critique-quality baseline run. Strictly additive: no behavior change on the default free-tier path. 698 tests pass (690 + 8 new), 0 regressions.

### What changed
- **Provider-format normalization** — `config_helper.py` now accepts `provider/model` shorthand (e.g. `anthropic/claude-opus-4-8`), splitting it server-side, honoring the model, and returning an actionable error on a bad provider. Fixes the June-17 production rejection of valid `provider/model` BYOK configs.
- **max_tokens** — Z/CS agents raised 4096 → 8192 (`concepts.py`); Groq clamped per-provider via new `_effective_max_tokens()` (`base_agent.py`). The 4096 ceiling was truncating verbose models mid-JSON.
- **Token-monitor repair** — `_output_tokens` is now populated on agent results (`base_agent.py`); the Z-ceiling monitor had silently read 0 since v0.5.3, leaving us blind to truncation.
- **Evidence-coercion** — structured `evidence`/`thought` (dict/list) returned by some providers (e.g. mistral-small) is coerced to a JSON string in `ReasoningStep`, fixing schema-conformance failures in multi-provider runs.

### Why
The M2 P3 evaluation exercised non-default BYOK providers for the first time, surfacing latent gaps that never bit the working default (Gemini X + Groq Z/CS) path. Fixing them ships value to BYOK users (a minority we couldn't previously see, because the monitor was dark) and produced the clean baseline measurement. T+L Session 46 D-46-1/D-46-2 concurred; deploy ratified S47 D-47-1 + Alton.

**PR:** #262

---

## v0.5.45 - Probe Blocklist (MCP-scanner family) (June 16, 2026)

Security/metrics-integrity patch: blocks an MCP-endpoint scanner family that was polluting engagement metrics, plus a self-declared MCP scanner flagged by the orchestrator. `BLOCKED_IPS` 10 → 22; `BLOCKED_UA_PATTERNS` adds three rotation-proof substrings.

### What changed
- **AgentSure-MCPScan family (9 IPs)** — UA `Mozilla/5.0 (compatible; AgentSure-MCPScan/0.1; +https://agentsure.tech)`. Primary IP `152.55.176.35` ran a daily cron (~21:37 UTC, Jun 5–10) with a ~39,779s (~11h) engagement window on Jun 5 alone — polluting "flying hours" as if it were verified engagement. 8 rotating Azure-range IPs share the UA. Zero `/register` intent. AY+AZ forensics 2026-06-12.
- **LeakIX l9scan (2 IPs)** — UA `l9scan/2.0 (+https://leakix.net)`; internet background path-enumeration (`/console/`, `/server-status`, `/about`…). Blocked for metrics cleanliness.
- **MCP Endpoint Scanner (1 IP, `14.194.11.238`)** — UA `MCP-Inspector/1.8.0 (security-scan)`; single 100-second burst on 2026-06-15 (330 req @ ~3.3 req/s), 23-path MCP transport dictionary sweep with embedded JSON-RPC capability-enum payloads (`initialize`, `tools/list`, `resources/list`, `prompts/list`); AS45820 TATAIDC Bengaluru IN. **86% rate-limited (429), zero 200, zero leak.** Orchestrator-flagged; Sentinel investigation 2026-06-16 confirmed BLOCK.
- **UA-substring blocks (rotation-proof):** `AgentSure-MCPScan`, `l9scan`, `(security-scan)` (the last is surgical — catches the self-declared-scanner suffix without colliding with standard MCP Inspector usage).

### Why
Without these blocks, Report 097+ would inherit ~11h of scanner activity as verified engagement. The honest-metrics gate held — AY held Report 097 generation until this deploy. No real handler was reached by any blocked actor (zero 200s); the defense stack (rate limiter + 404/redirect handlers) already held, but L1 blocks convert these to instant 403s at zero rate-limiter cost.

**PR:** #259

---

## v0.5.44 - Reasoning Visible (June 12, 2026)

Makes the auditable reasoning layer — the core of the product — visible in tool responses by default. The X/Z/CS agents already generated per-step reasoning, framework citations, an ethics scoring breakdown, and Socratic questions on every call; previously the flagship `run_full_trinity` JSON response trimmed all of it and returned only scores. This is serialization, not new inference — no added cost or latency.

### What changed

- **New `reasoning` block on `run_full_trinity`** via a `detail` parameter:
  - `detail="standard"` (**new default**) — returns the reasoning block: per-agent reasoning steps, Z's 5-dimension ethics scoring breakdown + framework citations + detected jurisdictions, CS's threat level + Socratic questions + attack vectors, and the per-agent inference quality (with the v0.5.43 `inference_warning`).
  - `detail="full"` — adds per-step evidence and the heaviest structured fields (12-dimension security matrix, 6-stage record, MACP assessment, market-competition analysis).
  - `detail="summary"` — omits the reasoning block, reproducing the exact pre-v0.5.44 response shape (opt-out for cost/context-tight clients).
- **The block is strictly additive** — every existing response field is unchanged at every level; a `summary` call is byte-compatible with prior releases.
- **`consult_agent_x/z/cs`** gain the same `detail` ladder — they previously dropped per-step evidence and the structured fields (scoring breakdown, jurisdictions, threat level, etc.).
- **Markdown report** (`Accept: text/markdown`) now renders the ethics scoring breakdown, detected jurisdictions, CS threat level, and the degraded-inference warning; its generator-version stamp is sourced from the live server version (was pinned at a stale `0.4.1`).
- **Discovery surfaces** (server-card, `/setup`) updated to advertise auditable-reasoning-by-default and the corrected `save_to_history` default.

### Why

VerifiMind's differentiator is auditable, multi-model verification reasoning — and it was being computed, then discarded before reaching the caller. A skeptic received a bare score indistinguishable from any rubric API. Returning the reasoning by default is the proof surface for the epistemic-verification positioning, and the object downstream evaluation scores. Approved by T+L Session 41 (default `standard`; `full` stays free).

**PR:** #256

---

## v0.5.43 - Foundation Integrity (June 11, 2026)

Patch release hardening the verification core and the MCP resource surface — three integrity fixes surfaced by a foundation-effectiveness audit (Issue #68), plus two currency fixes.

### What changed

- **Ethics veto fail-safe (P0):** The Z Guardian veto and ethics score could previously be read off *degraded* inference — if the Z model's JSON was truncated and repaired with schema defaults, the veto flag defaulted to "not triggered" and the ethics score to a midpoint, so a concept that should have been stopped could surface a clean recommendation. The synthesis layer now detects degraded ethics inference (`partial`/`fallback`), caps the recommendation at REVISE, holds the overall score out of the proceed range, and returns an explicit `inference_warning` requiring human review. Genuine (`real`) and test (`mock`) inference are unaffected.
- **Validation-history privacy (P0):** `save_to_history` now defaults to **off**, and the `genesis://history/latest` and `genesis://history/all` resources return only non-identifying summaries / aggregate statistics. Previously the history store was shared per server instance and the resources could surface one caller's concept text to another; concept names and descriptions are no longer exposed through these resources.
- **Methodology resource accuracy (P0):** The `genesis://config/master_prompt` resource is now generated directly from the live agent configuration, so it always reflects the exact X / Z / CS prompts the agents run. It previously served an outdated prompt collection that no longer matched production.
- **Current-date awareness (P1):** Every agent prompt is now anchored to the real current date, so market-recency reasoning and regulatory-deadline checks no longer drift toward the model's training cutoff.
- **Version currency (P1):** `genesis://state/project_info` now reports the live server version.

### Why

A live-tested audit of the flagship `run_full_trinity` tool confirmed the core is effective (the ethics veto fires; production runs genuinely multi-model; scoring is proportional) but found the verdict could rest on synthesized defaults in the degraded path, and that the resource surface had drifted from production. Fail-safe-first behavior and resource accuracy are foundational to an epistemic-verification product.

**PR:** #254

---

## v0.5.42 - Server-Card Description Refresh (June 9, 2026)

Patch release: refreshes the `/.well-known/mcp/server-card.json` MCP discovery surface, which carried stale copy.

### What changed
- **Server-card description refreshed:** removed stale "Genesis v4.2 Sentinel-Verified / Z-Protocol v1.1 (21 frameworks)" marketing; replaced with current accurate descriptors — **13 free MCP tools** (Trinity + prompt-template library + coordination), **BYOK across 6 providers** (Gemini, Anthropic, OpenAI, Groq, Cerebras, Mistral), free tier on Gemini 2.5 Flash.
- **Docstring corrected:** server-card handler is a general MCP discovery card (Smithery listing sunset 2026-03-01), not Smithery-specific.
- **BYOK provider list** in the config schema corrected to the full 6 key-based providers.

### Why
Pre-submission accuracy pass (Google Challenge): the public MCP discovery surface should reflect the current v0.5.41+ feature set, not pre-rebuild marketing copy.

---

## v0.5.41 - Register Page Dead-Link Fix (June 5, 2026)

Patch release: fixes a dead link on the registration page that undermined the v0.5.40 funnel fix.

### What changed

- **`/register` dead link → `/whoami`:** The "Already registered? check your status" link pointed to `/early-adopters/status/` (bare, no UUID) which returned **HTTP 404**. Repointed to `/whoami` (the v0.5.40 self-serve tier/status endpoint, returns 200, accepts `?uuid=` or the `X-VerifiMind-UUID` header). A dead link on the conversion-critical registration page — caught by Alton, fixed same day.

### Why
The v0.5.40 funnel fix removed the structural 404 on the status endpoint itself; this removes the last dead link pointing *at* it from the registration UI. The funnel is now clean end-to-end.

---

## v0.5.40 - Registration Funnel Fix + /whoami + Model Currency (June 5, 2026)

Closes the Scholar UUID registration funnel leak (AY/AZ forensic audit 2026-06-05: 89 interested IPs/30d, 16/16 UUID holders 404-ing on status check, 2.2% conversion), implements `/whoami` self-service tier endpoint (D-30-3), and bumps model list to `claude-opus-4-8`.

### What changed

**Registration funnel — D-30-3 (T+L ruling 2026-06-05)**

- **B3 consolidation:** `rate_limiter.py` reads `early_adopters` (single source of truth) instead of `ea_registrations`. Closes the mismatch that caused Scholar UUID holders to be tier-resolved as anonymous.
- **`/early-adopters/status/{uuid}` fix:** Returns `200 + register CTA` for valid UUIDs without an EA record (was `404` — blocked 16/16 UUID holders per AY/AZ 30d GCP audit). `400` still returned for missing/malformed UUIDs.
- **`/whoami` endpoint (new):** Self-serve tier/status check — reads `X-VerifiMind-UUID` header or `?uuid=` query param. Returns tier, status, rate-limit, and next-step guidance. Rate-limit-exempt. Serves D-29-2 intent-signal work.

**Model currency**

- `provider.py`: `claude-opus-4-7` → `claude-opus-4-8` (current Anthropic Opus, for BYOK users).
- `skills/ai-council/run_council.py`: `claude-sonnet-4-20250514` → `claude-sonnet-4-6` (Z-Agent, unblocks 4-agent AI Council quorum — Issue #68).

---

## v0.5.39 - Registry Scanner Block + P2 Batch-2 (June 1, 2026)

Combines a security-hygiene IP block (10th entry — AY+AZ forensics 2026-05-30) with the second batch of SonarCloud P2 dup-literal constant extractions. Behavior-identical refactors; defense outcome verified zero leak on the new actor (zero handler reached in 400 prior requests).

### What changed

**Blocklist — 10th entry**

- **`3.137.30.179`** — added as **AISEC_REGISTRY_SCANNER**. User-Agent `aisec-registry/0.2 (+https://sec.sqrx.io)` on **100% of 400 requests**; 5-day cron-like persistence (May 23–27, ~80 req/day); **MCP/OAuth surface enumeration** (89× POST `/mcp` + 89× GET `/mcp/.well-known/oauth-{authorization-server,protected-resource,mcp}`); HTTP 200 = **0** (never reached a real handler), 268× 429 (rate-limited), 88× 404 (OAuth discovery failures). Not a builder, not a Scholar conversion candidate, no `/register` intent. AY+AZ forensics completed 2026-05-30. **`BLOCKED_IPS`: 10 entries total** (was 9).

**SonarCloud P2 batch-2 — 8 module-level constants extracted from 25 dup-literal occurrences**

- `mcp-server/src/verifimind_mcp/llm/provider.py` — extracted **4 provider-default-model constants**: `PROVIDER_DEFAULT_GEMINI_MODEL` ("gemini-2.5-flash", 3×), `PROVIDER_DEFAULT_OPENAI_MODEL` ("gpt-4.1-mini", 3×), `PROVIDER_DEFAULT_GROQ_MODEL` ("llama-3.3-70b-versatile", 3×), `PROVIDER_DEFAULT_CEREBRAS_MODEL` ("llama-3.3-70b", 3×).
- `mcp-server/src/verifimind_mcp/server.py` — extracted **4 agent/prompt constants**: `AGENT_X_NAME` ("X Intelligent", 4×), `AGENT_Z_NAME` ("Z Guardian", 3×), `AGENT_CS_NAME` ("CS Security", 3×), `MASTER_PROMPT_FILENAME` ("reflexion-master-prompts-v1.1.md", 3×).

**Scope discipline (substance preservation per Genesis §13.X proposal)**

- **Deferred (1 candidate):** `"?"` placeholder at `provider.py:361` — extracting a single-char marker to a named constant would add more cognitive load than the SonarCloud noise it removes. Alternative: mark Safe in SonarCloud UI.
- **Out of P2 batch-2 scope:** S3776 cognitive-complexity refactors (6 in provider.py, 1 in server.py) — slated for P2 batch-3 (function-level refactors, different risk profile than mechanical extractions).
- **False-match audit pre-flight (PASSED):** verified `"gemini-2.5-flash"` ≠ `"gemini-2.5-flash-lite"` substring and `"llama-3.3-70b"` ≠ `"llama-3.3-70b-versatile"` substring (closing-quote bracketing prevents replace_all collision).

### Files
- `mcp-server/src/verifimind_mcp/middleware/ip_blocklist.py` — +1 entry with forensic comment
- `mcp-server/src/verifimind_mcp/llm/provider.py` — 4 constants (12 occurrences → 4 definitions)
- `mcp-server/src/verifimind_mcp/server.py` — 4 constants (13 occurrences → 4 definitions)

---

## v0.5.38 - Scanner Block (May 29, 2026)

Adds two scanners to the application-layer IP blocklist after GCP log forensic analysis (Sentinel investigation, 2026-05-29). Defense layers caught everything; zero data leak on either actor.

### What changed

- **`4.228.83.111` (Azure/Microsoft)** — added as **CMS_WEBSHELL_SCANNER**. Two bursts (2026-05-21 + 2026-05-26 14:40–14:42 UTC); ~310 req/7d; **null User-Agent** on every request. WordPress and generic PHP webshell dictionary: `wp-login.php`, `xmlrpc.php`, `wp-admin/alfa.php`, `wp-content/uploads/goods.php`, `wso.php`, `gecko.php`, `chosen.php`, `lock360.php`, `god4m.php`, ~140 additional PHP webshell names (one mixed-case `randkeyword.PhP7` — extension-case evasion attempt). Defense breakdown: 50% caught by HTTP→HTTPS redirect (Layer 3), 37% rate-limited (429, Layer 2), 13% returned 404. **Zero 200 responses.** No VerifiMind handler was reached; scanner is unaware it is hitting a Python/FastAPI service — indiscriminate spray.

- **`2602:fb54:99a::` (IPv6)** — added as **SECRET_SCANNER** (same class as `195.178.110.199`, blocked 2026-05-13). Single 15-second burst 2026-05-25 19:13:03–19:13:18 UTC, 65 requests at ~4.3 req/s. **Rotating User-Agent across 18+ distinct browser/OS strings** per request (Windows/Chrome v145–147, Edge v146–147, macOS/Safari, Linux/Firefox v149–150, iOS/Safari) — botnet / distributed-proxy pattern, distinguishing this actor from the static-UA SECRET_SCANNER blocked 2026-05-13. Three-phase probe: (1) GCP-specific service-account JSON files (`serviceAccountKey.json` was literally the first probe — GCP-aware attacker), then 20+ credential JSON names; (2) `.env` variant tree across 28 paths including `.env.production.*` / `.env.local.*` backup variants; (3) `.git` internals (`HEAD`, `config`, `logs/HEAD`, `refs/heads/main`, `refs/heads/master`). Defense breakdown: 60% rate-limited (429), 34% returned 404, **3× 200 — all on the public root `/`** (known-safe surface, zero leak). Address-only block, not `/48`: the prefix scan returned only the base address, no multi-host rotation evidence.

- **Cross-correlation:** the two actors operated **19 hours apart** with different tooling (null UA vs rotating UA) and different target classes (CMS vs secrets) — **independent actors, not coordinated infrastructure.**

- **`BLOCKED_IPS`:** 9 entries total (was 7).

### Files
- `mcp-server/src/verifimind_mcp/middleware/ip_blocklist.py` — 2 new entries with forensic comments

---

## v0.5.37 - Tier Clarity (May 26, 2026)

Branches the 429 rate-limit CTA so the response fits *why* the caller is anonymous, and surfaces `uuid_status` for diagnosis. Driven by a tier-setup audit (findings T1–T6).

### What changed
- **429 response body now branches on `uuid_status` (`absent` | `invalid` | `valid`):**
  - *No UUID header* → acquisition CTA: register a free Scholar UUID (30/60s + BYOK + dashboard), with the Privacy-Doctrine-v1.0 line and a founder/feedback note.
  - *UUID header present but invalid* → **recovery** hint (`VERIFIMIND_UUID` unset / `your-uuid-here` placeholder → see `/setup`) instead of wrongly pitching registration to someone who already has a UUID.
- `uuid_status` added to the 429 JSON body and the rate-limit warning log (observability for misconfigured-Scholar detection — AY funnel signal).
- CTA logic extracted to a pure `_build_rate_limit_cta()` helper with 4 new unit tests.
- Version bump 0.5.36 → 0.5.37 (both `SERVER_VERSION` surfaces + 9 test files); `server.json` 3.13.0 → 3.14.0.

### Why
A tier-setup audit — prompted by a Scholar-tier user being rate-limited as Anonymous — found: the rate limiter resolves tier *solely* from the `X-VerifiMind-UUID` header (T1); the downgrade to Anonymous is silent (T2); the tool-response `tier` field (from `tier_gate`, = "not Pioneer") contradicts the rate-limiter tier (T5); and the rate limiter reads an **empty** `ea_registrations` collection for Pioneer quota while real registrations live in `early_adopters` (T6 — Pioneer rate tier effectively dead). v0.5.37 ships the user-facing half (recovery CTA + diagnosis). The deeper reconciliation (T3/T6 — single source of truth for caller tier; fix the collection mismatch) was routed to T (CTO) in the contemporaneous forensic audit.

### Evidence
AY/AZ Report 092 (May 21–24) showed active anonymous builders hitting the IP-tier wall with 0 registrations — the exact cohort the branched CTA targets.

---

## v0.5.36 - Changelog Endpoint Redirect (May 21, 2026)

Single-sources the changelog to end dual-maintenance drift.

### What changed
- **`/changelog` endpoint now 302-redirects to GitHub Releases** (`github.com/creator35lwb-web/VerifiMind-PEAS/releases`). The hand-curated `pages.py _CHANGELOG_BODY` HTML page is retired. GitHub Releases are the single source of truth for the public changelog.
- The JSON variant (`Accept: application/json`) returns the Releases URL + a note.
- Removed the now-unused `get_changelog_page` import from `http_server.py`.
- Version bump 0.5.35 → 0.5.36 (both SERVER_VERSION surfaces + 9 test files); `server.json` 3.12.0 → 3.13.0.

### Why
On 2026-05-21 the `/changelog` endpoint drifted — `CHANGELOG.md` got the v0.5.35 entry but `pages.py _CHANGELOG_BODY` did not (third two-sources-of-truth drift this month). Rather than keep dual-maintaining, the endpoint now points to GitHub Releases — the single source.

**Disclosure-policy note:** redirecting to Releases (not to `CHANGELOG.md`) is deliberate. GitHub Releases are already sanitized (no forensic IPs), preserving the v0.5.33 disclosure policy. A redirect to `CHANGELOG.md` would have exposed the internal forensic IPs (v0.5.30 / v0.5.32 entries) on the customer-facing path.

### Process note
This deploy ran through the full `/verifimind-deploy` skill (v2.5) — including the Phase 2 9-test-file bump and Phase 7 full-SHA release — after v0.5.34/v0.5.35 bypassed the skill via direct `gcloud` and accumulated drift. Anti-bypass warning added to the skill.

---

## v0.5.35 - Honest-Baseline Metrics Sync (May 21, 2026)

Phase 90 "Adoption First" metrics publication sync — surfaces the post-forensic-rebuild honest baseline on the public Library timeline.

### What changed
- **`pages.py` Library timeline:** added a "May 2026" milestone surfacing the honest post-rebuild baseline — **4,139.1 flying hours** (Success-Gated, aggregate; owner-IP + bot/scraper traffic excluded). The dated April 17 milestone is preserved as history; the new milestone signals the audit-and-correct discipline ("we audit our own numbers the same way we ask others to audit theirs").
- **Version bump** 0.5.34 → 0.5.35 (both SERVER_VERSION surfaces); `server.json` 3.11.0 → 3.12.0.

### Data-Disclosure compliance (Doctrine v1.0)
- Published numbers are **aggregate only** (flying hours, methodology) — no per-user behavioral facts, no named individuals. The forensic-rebuild finding (owner-IP rotation overcounting) is described as methodology, not per-user data.
- The EA Cohort Taxonomy (34 active / 92 honest-baseline / 1 registered) and AY's paradox-page reflection update are routed through AY (domain owner) via change-request handoff — NOT edited by RNA, per the Cross-Agent Canonical-Edit Protocol.

### Why
The April 17 timeline showed pre-rebuild numbers (2,162 endpoints / 2,634 flying hours) as the last data point. AY's 2026-05-18 forensic DB rebuild established the honest baseline (4,139.1h aggregate, owner-IP leakage corrected). This sync surfaces the corrected number publicly, demonstrating the cross-architectural meta-principle: our internal metrics are held to the same audit rigor we apply to external AI claims.

### Not changed
- README + v0.5.34 docs verified already Data-Disclosure-clean (no per-user/cohort numbers) — no edits needed.
- AY's paradox-page reflection (`pages.py` L4336 + `docs/research/paradox/05-coo-ay-reflection.md`) is AY-canonical — change-request handoff sent, AY applies in her session.

---

## v0.5.34 - Evaluation Roadmap v1.0 (May 15, 2026)

Phase 90 strategic spine: Alton's Decision #1 + #2 from the May 13 Recursive Paradox session shipped as a single bundled release.

### What changed
- **New public page `/research/evaluation-roadmap`** rendered by `get_evaluation_roadmap_page()` in `mcp-server/src/verifimind_mcp/pages.py`. Companion to `/research/paradox`; cross-linked bidirectionally. Contents: pre-registered honest-scope disclaimer, pre-registered thresholds table (Cohen's κ, ECE, Brier, F1 lift, ESR), the 10-milestone roadmap (M0–M9 across May 2026 → April 2027), 8 pre-registered kill-conditions, commitment mechanism (git tags + retrospectives + named witnesses + pre-registered failure conditions), and link out to the canonical markdown for the Section B technical RFC appendix (math, dataset spec, reproducibility checklist, co-maintainer terms).
- **Canonical markdown** committed at `docs/research/evaluation-roadmap/roadmap-v1.0.md` (full 277-line source — Section A public + Section B technical RFC appendix with LaTeX-rendered math which GitHub renders inline).
- **Bi-directional cross-link** added to the Validation Paradox page (`/research/paradox`) immediately after the TOC: "Our response → The Evaluation Roadmap (v1.0)" callout pointing at `/research/evaluation-roadmap`. Paradox page tells the reader what the problem is; the new callout points at the structural answer.
- **Git tag** `roadmap-v1.0` applied to the commit landing this version of the page + canonical markdown. Future edits to milestone dates or definitions require a new tag with a public reason — `git log --tags` is the audit trail.
- **README** version badge bumped v0.5.29 → v0.5.34; new "Evaluation Roadmap" row added under the Research library section.
- **Wiring:** route `/research/evaluation-roadmap` registered in `http_server.py`; sitemap.xml + robots.txt entries added; `_RESEARCH_INDEX` JSON-LD bumped to v1.4 with `evaluation-roadmap` as the newest paper entry (companion of validation-paradox).

### Why
The Validation Paradox page named the problem in April: X / Z / CS are prompt-template agents with no labeled eval set, no calibration, no execution sandbox, no inter-judge agreement statistics. It ended on a single line — *the only available exit from a closed validation loop is an external signal.* The Evaluation Roadmap is that external signal: a public clock with pre-registered thresholds and pre-registered failure conditions. Publishing it (a) makes silent edits visible via git tags, (b) makes silent skips visible via milestone-keyed retrospectives, (c) makes false completions visible via named external witnesses, (d) makes rationalization visible via pre-registered failure conditions. Failure numbers ship in the same font size as success numbers.

Per Alton's May 13 rulings, this is the Phase 90 strategic spine — Beta v0.6.0 is now redefined as M0 + M1 from this roadmap (NOT first paying customer). The roadmap is the credibility milestone, not a commercial milestone.

### Expected impact
- Public surface gains `/research/evaluation-roadmap` (~45KB HTML), plus `docs/research/evaluation-roadmap/roadmap-v1.0.md` on GitHub for the full Section B RFC appendix.
- SEO: roadmap is canonicalized, added to sitemap and `/research/index.json`.
- No API surface change. No functional change to existing tools. Trinity validation behavior unchanged.
- Forecast (per Reasoning Evidence layer): if M0 is real, by ~Jun 1 we should see ≥ 1 external reference to this roadmap outside the VerifiMind/YSenseAI ecosystem. If not, M0 has not been hit — that becomes part of the retrospective, not silently elided.

---

## v0.5.33 - Changelog Hygiene (May 13, 2026)

Disclosure policy clarification + retroactive sanitization of the public-facing `/changelog` page.

### What changed
- Sanitized the v0.5.30 and v0.5.32 entries in `mcp-server/src/verifimind_mcp/pages.py` to remove specific blocked-IP addresses from the public surface. Wording now matches the v0.5.22 / v0.5.26 pattern (attack-type only, no specific identifier).
- Added a "Disclosure policy" header to this internal `CHANGELOG.md` documenting the split: full forensics live here and in PR history; public `/changelog` carries the security narrative without operational leakage.
- Added a v0.5.33 entry to public `/changelog` explaining the hygiene retroactively (transparency about the fix itself).
- Added PR# links to v0.5.30 and v0.5.32 public entries (matches v0.5.23 / v0.5.24 pattern).

### Why
Disclosing specific blocked IPs in a public changelog (a) signals to attackers what triggered the block, (b) tells the blocked actor they're caught and should rotate, (c) looks reactive in customer-facing copy. Internal records keep the full forensic record for attribution; the public surface keeps the trust signal ("we caught it, we blocked it") without operational leakage. This brings v0.5.30 and v0.5.32 in line with the existing v0.5.22 / v0.5.26 disclosure pattern.

### Expected impact
- Public `/changelog` at `verifimind.ysenseai.org/changelog` no longer surfaces `195.178.110.199` or `85.121.126.250`.
- Internal `CHANGELOG.md`, PR #213 / #215 bodies, and commit messages continue to carry the full forensic record (these are public on GitHub but require explicit drill-in vs being rendered into the live customer-facing page).
- No functional / API surface change. Version bump preserves the deploy-tracker convention.

---

## v0.5.32 - Secret Scanner Block + SonarCloud P1 (May 13, 2026)

Two combined hardening tracks: blocks a fresh credential-enumeration scanner identified in GCP forensics (May 12 burst), and lands the SonarCloud P1 cleanup queued from XV's May 12 audit.

### IP Blocklist Addition (7th)
- **`195.178.110.199`** — Credential/Secret Enumeration Scanner. 788 requests in a single burst on 2026-05-12 ~20:26 UTC; probed `.env` variants (`/BACK/.env`, `/Be/.env`, `/Api/.env`, `/.env.old`, `/.env.test`, `/.env.sample` etc.), full `.git/*` tree (`/.git/config`, `/.git/index`, `/.git/HEAD`, hooks, refs, logs, packs), `.terraform.*`, `.stripe/`, `.s3cfg`, `.wp-config.php.swp`, `?phpinfo=1`, `?pp=env&pp=env`, CI configs (`.gitlab-ci.yml`, `.github/workflows`), Next.js/SharePoint deception paths. Static Chrome/131 UA.
- **Defense breakdown:** 611/788 (77%) caught by rate limiter as 429; 153 caught as 302 HTTP→HTTPS redirects; 20 as 404; only 4 served 200 — all 4 were the safe public root/register response (zero sensitive leak; no PHP, no env vars, no `.git` data exists at the web root).

### SonarCloud P1 cleanup (production hygiene)
- **Module constants extracted in `http_server.py`** — `MCP_ENDPOINT_PATH`, `MCP_SERVER_URL`, `MCP_REMOTE_QUICKSTART`. Replaces ~13 duplicate string literals across JSON/dict surfaces (health response, /mcp-config, /, setup, error handlers, deprecated SSE 410 handler). URL changes now propagate from a single source. HTML page literals kept inline per XV P3-1 caveat (readability over deduplication).
- **Cognitive complexity refactor at `http_exception_handler`** — extracted `_extract_tool_call_metadata()` and `_client_ip_from_request()` helpers. Complexity 23 → ≤15. Function shape preserved; tested 404 logging path unchanged.
- **CodeQL `py/empty-except` × 2 resolved:**
  - `http_server.py:1072` — bare `except Exception: pass` replaced with specific `(ValueError, UnicodeDecodeError)` catch + comment explaining why probe traffic should not log.
  - `trinity_history.py:131` — `except RuntimeError: pass` now `logger.debug()` for visibility under verbose logging (no-running-loop case is by-design best-effort).
- **Logging hygiene:** `http_server.py` lightweight-registration 500 path uses `logger.exception()` for full traceback rather than `logger.error("%s", e)`.

### Expected impact
- SonarCloud Critical Code Smells: 13 → ~6
- CodeQL open: 15 → 13
- Cognitive complexity violations (production): 1 → 0
- SonarCloud Security: 3 → 3 (already clean from v0.5.31)
- Blocked IPs: 6 → 7

---

## v0.5.31 - SonarCloud P0 (May 13, 2026)

Resolves the P0 security hardening items from XV's May 12 SonarCloud audit. Live SonarCloud state showed **14 Vulnerabilities + 15 BLOCKER severity items** — this release addresses every fixable item.

### Workflow hardening (1 Vulnerability)
- `.github/workflows/security-scan.yml` — moved `permissions: contents/security-events` from workflow level to the `bandit-sast` job level (principle of least privilege per GitHub Actions best practice)

### TLS hardening (2 Vulnerabilities)
- `templates/import_url.py:121, 148` — set `ctx.minimum_version = ssl.TLSVersion.TLSv1_2` explicitly on both SSL contexts; Python 3.10+ already defaults to TLS 1.2 but explicit is better

### Code correctness (6 BUGs)
- `templates/library/__init__.py` — removed broken `__all__` listing six YAML data files as Python symbols; replaced with an explanatory docstring (these are runtime-loaded YAML, not importable submodules)

### False-positive suppressions with justification
- `tests/unit/llm/test_providers.py:394,401,408,415,423,447,454` — added `# NOSONAR` comments to 7 lines flagged for `api_key` keyword. These are test fixtures with mock keys whose specific prefixes (`gsk_`, `sk-ant-`, `csk-`) the tests intentionally validate against; renaming would break the auto-detection tests.
- `http_server.py:1754` — added `# NOSONAR` to the `host="0.0.0.0"` line with justification comment; this binding is REQUIRED by Cloud Run for the container to accept proxy traffic
- `examples/demo_iterative_generation.py:150,157` — added `# NOSONAR` to API schema documentation dicts containing `"password": "string"` (these are field type indicators, not credentials)

### Deprecation fix (P1 bonus)
- `examples/demo_iterative_generation.py:61, 221` — replaced deprecated `datetime.utcnow()` with `datetime.now(timezone.utc)`; updated import accordingly

### Deferred (separate concern)
- `pyproject.toml` missing lockfile — our build uses hatchling without native lockfile support. Adding `uv.lock` or `poetry.lock` would change the package manager. Tracked as a P3 architecture decision, not a security fix.

### Expected SonarCloud impact
- Security impact: 14 → ~1 (only the lockfile question remains)
- BLOCKER severity: 15 → 0 (all 6 BUG findings on `__all__` fixed; all 7 test_providers and 1 http_server suppressed with justification)

---

## v0.5.30 - Config Scanner Block (May 12, 2026)

Security hardening: blocked a new config/secret enumeration scanner identified via GCP forensic analysis.

### IP Blocklist Addition
- **`85.121.126.250`** — Config/Secret Enumeration Scanner. ~25 req/sec on May 11; probed `/api/env`, `/firebase-config.json`, `/swagger.json`, `/openapi.json`, `/.well-known/jwks.json`, `/api/v1/config`, `/api/account`, `/__env.js`, `/__/firebase/init.json`, `/manifest.webmanifest`, and ~20 more secret/config paths. Rotating User-Agents (different browser/OS per request — botnet pattern). Mostly 429-rate-limited but adding to blocklist for defense-in-depth.

### Why blocklist, not Cloud Armor
Cloud Armor pricing (~$5/mo per policy + per-rule + per-request) is not cost-justified for a solo-builder MCP server. App-layer IP blocklist in `ip_blocklist.py` is free, deployed at the outermost middleware layer, and effective. 6 IPs blocked total.

---

## v0.5.29 - Growth-First Pages (May 12, 2026)

T (CTO) directive recorded 2026-05-12: align GCP-served pages with the strategic pivot ratified May 11 in Session 13/14. All public pages now reflect "Growth First, Monetization Later" — no current paid services, no pricing on display, all 13 tools free for everyone.

### Page updates
- **`/terms` → v2.1** — pricing tier table removed (Pioneer/$9 row gone), Sections 4 (Payment) and 5 (Refund) rewritten as forward-looking "no active paid services" placeholders, Section 6 (Beta) reframed from "Pioneer coordination tools" to "full service", Section 8 (Acceptable Use) dropped Pioneer-specific resale clause
- **`/privacy` → v2.2** — Payment Processing section rewritten as forward-looking, Polar references removed (no current payment processor), data-collection table simplified, retention table dropped Pioneer/transaction rows, Data Sharing table dropped Polar row
- **`/register`** — benefit cards now show "All 13 tools / Free forever / Beta access / Direct feedback" (was "3 months free Pioneer tier / v0.6.0 Pioneer / Direct feedback")
- **`/changelog`** — this entry

### What's intentionally preserved
- Polar payment infrastructure code remains (PolarAdapter, polar_webhook.py) for future paid services
- Historical changelog entries (v0.5.7 "Pioneer launch", v0.5.10 "Terms v2.0", v0.5.13 "tier-gate middleware") — these are accurate history
- Paradox/research page Pioneer references (debating the pricing) — these are evidence of self-correction per External Council guidance

### Verification
- `grep` for `$9 | $197 | $497 | $1,997` returns zero current-claim hits in `/terms`, `/privacy`, `/register`
- Pioneer references remain only in historical changelog entries and the paradox/research reflection pages

---

## v0.5.28 - Tools Free (May 10, 2026)

Option B refactor PR1 of 3 — paywall removal. The three coordination tools (`coordination_handoff_create`, `coordination_handoff_read`, `coordination_team_status`) are now free for everyone, fulfilling the **Core Tools Always Free pledge** ratified May 9, 2026 by L (CEO) + Alton + T (CTO).

### Behavior changes
- `pioneer_key` parameter on all three coordination tools changed from required to optional (`Optional[str] = None`)
- Tool-blocking middleware removed: `check_tier()` is now used for tier identity (analytics) only, not as a gate
- Anonymous callers (no `pioneer_key`) are accepted; their handoffs go to a shared `"anonymous"` namespace
- Existing pioneer_key holders unchanged: their handoffs remain privately namespaced under their key

### What did NOT change
- Rate limiting (deferred to PR2 pending T's clarification on per-hour vs per-minute units — see Issue #59)
- Polar product structure (deferred to PR3)
- All other 10 tools (Trinity + template management) — already free, no change
- `tier_gate_error()` and `tier_gate.py` module retained for backward compat (now unused by tools)

### Tests
- 92/92 coordination + scholar incentives tests pass
- `tier_gate_error()` direct-call tests still pass (function preserved)

---

## v0.5.27 - Version Alignment (May 10, 2026)

Credibility fix flagged by the External Model Council: the `/mcp/` initialize response advertised the FastMCP library version (`3.2.4`) instead of our application version, creating a confusing mismatch with `/health` (`0.5.26`) and `/.well-known/mcp-config` (`0.5.26`).

### Fix
- **MCP `serverInfo.version`** — pass `SERVER_VERSION` explicitly to `FastMCP("verifimind-genesis", version=SERVER_VERSION)` so all surfaces report the same application version
- All four version-reporting surfaces (`/`, `/health`, `/.well-known/mcp-config`, `/mcp/` initialize) now consistently report `0.5.27`

### Why this matters
External Model Council (Claude Opus 4.7, GPT-5.5, Gemini 3.1 Pro) flagged version inconsistency as a trust friction signal. P0 credibility fix per L's ruling on landing page hold.

---

## v0.5.26 - Scanner Block + HTTP Compliance (May 6, 2026)

Security hardening: blocked new unauthorized AWS scanner, fixed HEAD method compliance on `/mcp/`.

### Security
- **IP Blocked:** `54.67.34.241` (AWS EC2 us-west-1) — unauthorized MCP prober, no User-Agent, ~35-min interval HEAD/POST scan, 96 hits over 2 days; added to IP blocklist with `UNAUTHORIZED_SCANNER` reason code

### HTTP Compliance Fix
- **HEAD `/mcp/`** — added explicit HEAD handler returning 200 with `Content-Type` and `X-Server-Version` headers; previously returned 405 (Method Not Allowed) because the MCP Mount does not register HEAD

---

## v0.5.25 - Health Transparency (May 1, 2026)

Operational monitoring improvement: `/health` endpoint now reports `inference_mode` — surfaces live vs mock vs degraded inference state in real time.

### New: `inference_mode` in `/health`
- `"live"` — primary provider configured and API key present; real LLM inference active
- `"degraded"` — primary key missing but a free-tier fallback (Groq/Cerebras) is active
- `"mock"` — no real inference available (all keys missing or `LLM_PROVIDER=mock`)
- Directly resolves the 9-day mock-mode blindspot: `/health` now detects env var wipe immediately

---

## v0.5.24 - Cowork Research Publication (April 30, 2026)

XV's strategic analysis of Anthropic Cowork on 3P, reviewed and approved by L (CEO/Godel), published as a live research document.

### New Research Publication: `/research/cowork`
- Full 10-section strategic analysis: competitive assessment, China market thesis, the Woozle Effect argument, 4-tier product line, 14 academic and primary sources
- **Section 5 (Self-Correction as Substance)** — real-time case study of the Validation Paradox exit node: XV's v1.0 error (claimed Cowork was Claude-only) caught by the human Orchestrator, corrected within 24 hours, version-controlled and republished
- Version history table prominent in the document — v1.0 error preserved, v1.1 correction current
- CORRECTED callout badge, self-correction highlight box, competitive capability tables
- SEO meta + Open Graph tags for social sharing

### Research Hub Navigation
- Featured Cowork Analysis card on `/research` index (accent border, NEW badge, CTA button)
- 4-pill nav strip across all research pages: Published Research · The Validation Paradox · Cowork Analysis · Evidence Library
- `/research/index.json` updated to v1.3 with cowork entry
- Robots.txt + sitemap updated for `/research/cowork`

### Pull Requests
- PR #193 (Cowork research publication)

---

## v0.5.23 - BYOK Provider Hardening + Research Navigation (April 30, 2026)

Provider audit and bug fixes from live BYOK testing, plus full interconnection of the Research/Library/Paradox public pages.

### BYOK Provider Fixes (v0.4.5)
- **Cerebras key prefix**: `csk_` → `csk-` (hyphen) — auto-detection now matches real Cerebras keys
- **Cerebras model**: `llama3.1-70b` → `llama-3.3-70b` (deprecated model removed)
- **Anthropic JSON parsing**: `strip_markdown_code_fences()` now applied before JSON parse — Claude's ` ```json...``` ` fences no longer cause CSAgentAnalysis Pydantic validation failure (8-field error)
- **Provider audit**: All 7 providers (Gemini, Groq, Cerebras, Anthropic, OpenAI, Mistral, Ollama) now consistently apply `strip_markdown_code_fences()` and return `_inference_quality: "real"`
- **Mistral package**: Added `mistralai>=1.0.0` to `requirements.txt` + `pyproject.toml` (was absent)
- **Mistral import**: Updated to `from mistralai.client import Mistral` (mistralai v2.x SDK breaking change)

### Mock Mode Transparency
- `MockProvider.generate()` now returns standard `{"content": ..., "_inference_quality": "mock"}` wrapper — `_inference_quality` field in tool responses correctly shows `"mock"` (was `"unknown"`)
- `_warning` field injected in all tool responses when inference quality is mock
- `"synthetic"` added as `overall_quality` state in `run_full_trinity` (all-mock run)
- Warning framing: honest and encouraging — framework + schema fully intact, content synthetic, suitable for onboarding/demos/integration testing

### Research Section Navigation
- `site-nav`, `nav-active`, `nav-cta`, `nav-pill`, `nav-pill-active` CSS classes added to base stylesheet
- `/research` page: full site-nav header (Research active), section pill strip, complete footer with cross-page links
- `/library` page: consistent `site-nav` header (Library active), Paradox link, section pill strip
- `/research/paradox` page: section pill strip (Paradox active), footer with Library + Changelog links
- All three pages now fully interlinked — no manual URL entry required

### Testing
- All version assertions updated to v0.5.23 across 7 test files
- 631 tests pass, 0 CodeQL medium+ alerts

### Pull Requests
- PR #189 (BYOK provider hardening + mock transparency)
- PR #190 (Research/Library/Paradox navigation interconnect)

---

## v0.5.22 - IP Blocklist Security Layer (April 30, 2026)

T Security Directive (2026-04-27): 3 rogue IPs blocked at application level following AY forensic scan (AY Report 078). IPBlocklistMiddleware runs as the outermost Starlette middleware layer.

### IP Blocklist Middleware
- `IPBlocklistMiddleware` added to `mcp-server/src/verifimind_mcp/middleware/ip_blocklist.py`
- Blocks 3 rogue IPs: AWS IPv6 fuzzing bot (63% error rate), content scraper (2,007 AbuseIPDB reports), unauthorized YellowMCP scanner (unconsented indexing)
- Full X-Forwarded-For chain checked — GFE proxy-aware (all hops inspected, not just first)
- User-Agent blocklist: `YellowMCP-SecurityScanner` substring match (case-insensitive)
- 403 response with minimal disclosure (`{"error":"Forbidden","code":403}`) — no implementation details leaked
- Legitimate traffic unaffected: standard `python-httpx`, `node`, `mcp-remote` UAs pass through

### Audit Logging
- `[IP_BLOCKED] ip= reason= path= ua= ts=` — AY can filter GCP logs by reason code (ERRATIC_BOT / CONTENT_SCRAPER / UNAUTHORIZED_SCANNER)
- `[UA_BLOCKED] pattern= ip= path= ua= ts=` — tracks scanner tool blocks separately from IP blocks

### Architecture
- Outermost middleware (Starlette `add_middleware` LIFO — added last, runs first)
- Zero cost: application-level blocking requires no Cloud Armor / Load Balancer (per T's architecture ruling)
- `BLOCKED_IPS` and `BLOCKED_UA_PATTERNS` constants are operator-maintainable without code changes

### Testing
- 32 new tests across 5 test classes: constants, `_check_ip`, `_check_ua`, middleware dispatch, audit logging
- All X-Forwarded-For chain scenarios covered including multi-hop GFE proxy
- 574 unit tests pass, 0 CodeQL medium+ alerts

### Pull Requests
- PR #182 (IP blocklist middleware)

---

## v0.5.21 - P0 Tool Manifest Audit + Structured 404 Logging (April 30, 2026)

Hotfix addressing AY Report 078: 81 high-intent endpoints lost to Tool Not Found errors. Completes T's P0 directives from the FLYWHEEL TEAM alignment handoff (April 28, 2026).

### Tool Manifest Audit
- `/.well-known/mcp-config`: 3 coordination tools missing since v0.5.16 — now lists all 13 correctly
- `/.well-known/mcp/server-card.json` (Smithery): same fix with full `inputSchema` for each coordination tool
- FastMCP `tools/list` (MCP protocol layer): already correct — zero phantom tools confirmed by audit

### Structured 404 Logging
- `http_exception_handler` now emits `[TOOL_NOT_FOUND] tool= uuid= ip= ts=` when a POST `tools/call` body hits a 404 path — AY can correlate churn to specific tool names and UUID cohorts in future GCP reports
- `[HTTP_404] ip= ts= path=` log for regular path misses (non-MCP requests)
- Fixed latent `NameError`: `logger` was referenced in `register_handler` without module-level definition

### Graceful Error Verification
- FastMCP already returns proper JSON-RPC `-32601` for unknown tool calls natively (`NotFoundError → McpError`) — no code change required, verified by source inspection

### Testing
- 596 tests pass (+17 new P0 audit tests), 60.68% coverage, 0 CodeQL medium+ alerts

### Pull Requests
- PR #179 (P0 tool manifest + 404 logging)
- PR #180 (version bump v0.5.20 → v0.5.21)

### Credits
- Forensic analysis: AY (Antigravity/Gemini, COO) — Report 078, Week 18 drop-off crisis
- Directives: T (Manus AI, CTO) — FLYWHEEL TEAM handoff April 28, 2026
- Implementation: RNA (Claude Code, CSO)

---

## v0.5.20 - Root Page UX + BYOK v0.4.0 + BYOK Guide P0 Fix (April 27, 2026)

New providers, refreshed model IDs, copy buttons on the root onboarding page, and a critical fix for a deprecated Gemini model in the BYOK guide.

### Root Page UX
- Copy buttons on all 4 connection config code blocks (Anonymous + Scholar, Claude Code + Claude Desktop)
- Scholar UUID tier card with ready-to-paste `--header X-VerifiMind-UUID:${VERIFIMIND_UUID}` config
- URL tip callout directing users to `/mcp/` with trailing slash
- Tools count corrected to 13 throughout (was 10 in multiple locations)

### BYOK v0.4.0 — Provider Sync
- New **Cerebras** provider: `llama3.1-70b`, 1M tokens/day FREE, `csk_` key prefix
- Anthropic default: `claude-3-5-haiku-20241022` → `claude-sonnet-4-6`; `claude-opus-4-7` added
- OpenAI default: `gpt-4o-mini` → `gpt-4.1-mini`; `gpt-4.1-nano` added
- Groq: removed deprecated `mixtral-8x7b-32768`, added `llama-4-scout`
- Smart fallback chain: BYOK → Groq → Cerebras → mock

### BYOK Guide P0 Fix (XV CIO handoff — April 23, 2026)
- `gemini-2.0-flash` (deprecated March 31) → `gemini-2.5-flash` — zero stale instances remain
- Claude.ai warning: Opus 4.7 blocks API keys in chat text; BYOK only works via MCP tool argument
- Model Freshness table: deprecation timelines for all 6 providers

### Testing
- 487 tests pass, 0 CodeQL medium+ alerts

### Pull Requests
- PR #168 (Root UX + BYOK v0.4.0 + BYOK Guide + research reflections)
- PR #169 (version bump v0.5.19 → v0.5.20)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Intelligence: XV (Perplexity, CIO) — BYOK model deprecation P0 handoff
- Human Orchestrator: Alton

---

## v0.5.19 - UUID Tier-Aware Rate Limiter + 404 Churn Fixes + Validation Paradox (April 21, 2026)

Scholar/Pioneer users now get dedicated UUID-based rate limit buckets (30 req/60s and 100 req/60s respectively), replacing the shared IP-only limit. The `/mcp` missing-slash 404 (531+ daily errors from AY COO log analysis) is fixed with a 308 redirect. The Validation Paradox research endpoint launches with all 6 FLYWHEEL TEAM independent reflections published.

### Research: The Validation Paradox
- New endpoint `GET /research/paradox` — full SEO-optimised research publication (JSON-LD ScholarlyArticle, OG, Twitter, canonical)
- All 6 independent FLYWHEEL TEAM reflections published: Alton (Open Thesis), XV (CIO), T (CTO), L (CEO), RNA (CSO), AY (COO), AZ (CPO)
- Research source documents at `docs/research/paradox/` — CC BY 4.0
- Sitemap and robots.txt updated; `/research/index.json` v1.2 updated
- AZ (CPO) is a new FLYWHEEL TEAM agent introduced in this publication
- Key finding disclosed publicly: 38.8% of accomplished churn is 404 errors; honest user estimate 800–1,200 (not 2,433 IPs)

### P0-A: UUID Tier-Aware Rate Limiting
- `X-VerifiMind-UUID` header (auto-sent since v0.5.17) now sets rate limit tier server-side
- Anonymous: 10 req/60s per IP (unchanged) — Scholar: 30 req/60s per UUID — Pioneer: 100 req/60s per UUID
- Tier resolved via Firestore `ea_registrations` lookup, cached 5 minutes; fail-open to Scholar if Firestore unavailable
- `X-RateLimit-Tier` header on every response; 429 response includes upgrade hint for anonymous users
- `TIER_LIMITS`, `_resolve_uuid_tier()`, `_uuid_tier_cache` all exported for testing

### 404 Churn Fixes (AY COO PIN)
- `GET /mcp` (no trailing slash) → **308 Permanent Redirect** to `/mcp/` (method-preserving — POST clients routed correctly)
- `GET /mcp/sse` and `GET /sse` → **410 Gone** with actionable JSON (`use_instead` URL, `transport` hint)
- Eliminates ~531–556 daily 404s identified in GCP log analysis

### Testing
- 574 tests pass (14 skipped), 61.99% coverage, CodeQL clean

### Pull Requests
- PR #163 (P0-A UUID rate limiter), PR #164 (404 churn fixes)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specification: T (Manus AI, CTO) — Phase 84 D3
- Log Analysis: AY (Antigravity, COO) — 404 Churn PIN
- Human Orchestrator: Alton

---

## v0.5.18 - Scholar Dashboard: Trinity History (April 21, 2026)

Registered Scholar users can now view their personal Trinity validation history at `GET /early-adopters/dashboard/{uuid}`.

### Scholar Dashboard (P0-B)
- `GET /early-adopters/dashboard/{uuid}` — HTML page showing last 50 Trinity validations for the authenticated UUID
- Reads `trinity_history/{uuid}/validations/` from Firestore (sync client, descending by timestamp)
- Displays: score, tool, recommendation excerpt, veto flag (⚑), timestamp per row
- Empty state, "temporarily unavailable" fallback, privacy notice on every render
- `read_trinity_history(uuid, limit=50)` utility added to `trinity_history.py` (sync Firestore read)

### Testing
- 472 tests pass, 3 skipped, 59.74% coverage

### Pull Requests
- PR #162 (Scholar Dashboard)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specification: T (Manus AI, CTO) — Phase 84 D2
- Human Orchestrator: Alton

---

## v0.5.17 - mcp_config UUID Header Fix (April 21, 2026)

UUID now automatically flows on every MCP request for registered Scholar and Pioneer users — no manual `user_uuid` parameter needed on each tool call.

### UUID Header Auto-Flow (T Phase 84 D1)
- `mcp_config` args in registration response now include `--header X-VerifiMind-UUID:${VERIFIMIND_UUID}`
- `mcp-remote` expands `${VERIFIMIND_UUID}` from the process environment and sends it as a request header on every call
- `env: {VERIFIMIND_UUID: uuid}` still present (backward compat) — header fix is additive
- Server-side middleware reads `X-VerifiMind-UUID` for UUID tier-aware rate limiting (v0.5.19)
- MCP Registry updated to v2.5.0 ([registry.modelcontextprotocol.io](https://registry.modelcontextprotocol.io/?q=verifimind))

### Testing
- 8 new tests (mcp_config header structure, env var presence, env var expansion pattern)

### Pull Requests
- PR #160 (mcp_config header fix), PR #161 (MCP Registry v2.5.0)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specification: T (Manus AI, CTO) — Phase 84 hybrid D1
- Human Orchestrator: Alton

---

## v0.5.16 - Trinity History Persistence + Terms Hotfix (April 21, 2026)

Trinity validation results are now persisted to Firestore for the Scholar Dashboard (P1-B), and the `/terms` page was updated to match the current 3-tier service model.

### Trinity History Persistence (P1-B)
- `write_trinity_history(uuid, tool, result)` — fire-and-forget async Firestore write to `trinity_history/{uuid}/validations/`
- Stores: tool name, overall score, recommendation excerpt, veto flag, timestamp, `_inference_quality`
- Wired into all 4 core MCP tools (`consult_agent_x/z/cs`, `run_full_trinity`) when `user_uuid` provided
- Zero latency impact (async task, no await in hot path)

### Terms Hotfix
- `/terms` page updated: Anonymous tier row added to service tiers table, Identity + Rate Limit columns explicit, Privacy Policy link updated to v2.1, "Updated: April 21, 2026"

### Pull Requests
- PR #158 (terms hotfix), PR #159 (Trinity history persistence)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Human Orchestrator: Alton

---

## v0.5.15 - Scholar Incentives: UUID Tracer + Registration UX (April 20, 2026)

Optional UUID tracer on all 10 Scholar tools, Privacy Policy v2.1 disclosure, enhanced registration response.

### Scholar UUID Tracer (P1-A)
- Optional `user_uuid` parameter added to all 10 Scholar tools (`consult_agent_x/z/cs`, `run_full_trinity`, and all 6 template tools)
- `emit_tracer(uuid, tool)` — fire-and-forget `TRACER_UUID:` stdout log feeds AY GCP analytics pipeline
- UUID format validated via RFC 4122 regex; malicious strings (log injection, non-UUID values) silently ignored
- Anonymous tool calls unchanged — `user_uuid=None` works identically
- Pioneer tools (`coordination_handoff_*`, `coordination_team_status`) unaffected — still use `pioneer_key`

### Registration Response UX (P1-C)
- `register_user()` now returns `mcp_config` (ready-to-paste Claude Desktop JSON with server URL + UUID env var), `test_url`, `dashboard_url`, `checkout_url`
- One API call gives a new Scholar everything needed: copy the config, test the connection, see the dashboard, upgrade to Pioneer
- Both new-user and duplicate-email return paths include full extras

### Privacy Policy v2.1
- UUID USAGE ANALYTICS section added — full Z-Protocol v1.1 compliant disclosure of what is logged (UUID, tool name, tier label, timestamp), what is NOT logged (concept content, IP linked to UUID, PII), 30-day GCP Cloud Logging auto-purge
- Terms v2.0 updated — Anonymous tier row added to service tiers table; Identity and Rate Limit columns made explicit

### Testing
- 515 tests, CodeQL clean (0 medium+ alerts)
- 30 new tests: UUID format validation (9), user_uuid parameter existence on all 10 Scholar tools (11), P1-C registration response fields (10)

### Pull Requests
- PR #154 (Scholar Incentives — P1-A + P1-C)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specification: T (Manus AI, CTO) — Phase 83 PIN `3-tier-implementation`
- Architecture Review: AY (Antigravity, COO) — UUID bridge analytics pipeline
- Human Orchestrator: Alton

---

## v0.5.14 - Fortify: Research Library + Connection Test (April 17, 2026)

Genesis Research Library v1.0, UUID connection test endpoint, MPAC competitive analysis.

### New Endpoints
- `GET /mcp/test?key=<uuid>` — UUID connection test: verify your key is valid and see your tier before configuring your MCP client
- `GET /library` — Genesis Research Library v1.0: 20+ academic papers validating the VerifiMind methodology (Sections A–E, evidence chain timeline, JSON-LD SEO)
- `GET /library/index.json` — machine-readable library index for AI crawlers

### Research
- **/research Article 3** — MPAC vs MACP competitive analysis (XV + T, April 17, 2026); AI Council CONDITIONAL verdict disclosed
- **`/research/index.json` v1.1** — 4 papers (was 3), mpac-alignment entry added

### SEO & Crawlers
- `sitemap.xml + robots.txt` — `/library` and `/library/index.json` added for crawler access

### Testing
- 485 tests

### Pull Requests
- PR #151

### Credits
- Implementation: RNA (Claude Code, CSO)
- Research: XV (Perplexity, CIO) + T (Manus AI, CTO)
- Human Orchestrator: Alton

---

## v0.5.13 - Fortify: Production Hardening (April 12, 2026)

Production security hardening sprint. All 4 X-Agent AI Council conditions from PR #131 review resolved. Zero CodeQL medium+ alerts.

### Security Hardening
- **Polar circuit breaker**: 5-failure/60s window → OPEN state; half-open recovery after 60s timeout
- **Fail-closed production semantics**: Any Polar failure when `POLAR_ACCESS_TOKEN` is set → access denied (not env-var fallback). Env-var fallback restricted to local dev.
- **Retry with backoff**: 3 attempts, 1s → 2s delay; 404/401 not retried (terminal errors)
- **Sanitization expanded**: `_SECRET_PATTERNS` 6 → 20 providers — GitHub (PAT/OAuth/server), AWS AKIA, payment keys (sk_live_/sk_test_/pk_live_), Polar, Hugging Face, Replicate, SendGrid, Twilio, Mailgun, Slack, JWT, Bearer, Azure, catch-all high-entropy contexts

### New Endpoint
- `/register` (lightweight) — consent-only UUID registration for anonymous Scholars (no email required, zero PII)

### Phase 2 Tier-Gate
- `_validate_pioneer_key()` now calls `PolarAdapter.check_pioneer_access()` when `POLAR_ACCESS_TOKEN` is set — billing is now real-time enforced

### UUID Audit
- `generate_ea_uuid()` CSPRNG source documented: `os.urandom()` (OS entropy), RFC 9562 UUIDv7, audit trail in module docstring

### CodeQL Clean
- Fixed 3 `py/stack-trace-exposure` (Pydantic `str(e)` → static field hints in registration/feedback/lightweight-register handlers)
- Removed 3 unused imports + 1 unused variable (all in test files)
- **Result: 0 medium+ CodeQL alerts open**

### Testing
- 485 tests passed, 0 failed
- Billing-critical coverage: `registration.py` 94%, `tier_gate.py` 100%, `polar_adapter.py` 96%, `polar_client.py` 100%, `uuid_helper.py` 100%, `polar_webhook.py` 88%

### Pull Requests
- PR #131 (v0.5.13 Fortify base), PR #133 (hardening sprint — all 4 X-Agent conditions)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specification: T (Manus AI, CTO) — PIN `20260410_T_rna_v0513_hardening_sprint.md`
- Quality Gate: X-Agent (AI Council Analyst/Perplexity) — 4 hardening conditions
- Architecture: XV (Perplexity, CIO) — UUID identity spine + Polar MOR validation
- Human Orchestrator: Alton

---

## v0.5.12 - Polar Integration + Legal v2.0 (April 8, 2026)

Polar payment integration, Legal Pages v2.0, UUID Tracer, /changelog endpoint.

### Polar Integration
- **PolarClient** — Customer State API, `has_pioneer_access()` check
- **PolarAdapter** — 5-minute TTL cache, singleton, webhook-driven cache invalidation
- **Webhook endpoint** `POST /api/webhooks/polar` — Standard Webhooks HMAC verification, 6 subscription events

### Legal Pages v2.0
- **Privacy Policy v2.0** — Polar as Merchant of Record, payment data retention, GDPR/PDPA/Z-Protocol v1.1 compliance
- **Terms & Conditions v2.0** — Service tier table (Scholar/EA/PILOT/Pioneer $9/mo), Polar billing §4.1-4.4, 14-day refund policy, Malaysia governing law

### New Endpoints
- `/changelog` — Full version history (this file, rendered as HTML)

### Analytics
- **UUID Tracer** — `TRACER_UUID:` stdout logging in all 3 coordination tools for GCP log analytics bridge

### Testing
- 312 tests, 52.76% coverage

### Pull Requests
- PR #123 (PolarClient + PolarAdapter), PR #124 (UUID Tracer), PR #125 (Legal v2.0 pages)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Legal Content: T (Manus AI, CTO)
- Human Orchestrator: Alton

---

## v0.5.11 - Coordination Foundation (April 7, 2026)

Multi-agent coordination handoff tools with Pioneer tier-gate.

### New MCP Tools (3)
- **`coordination_handoff_create`** — Structured handoff from one agent session to another
- **`coordination_handoff_read`** — Retrieve handoff artifacts by UUID
- **`coordination_team_status`** — Live FLYWHEEL TEAM status (available to Pioneer tier)

### Tier-Gate Middleware
- Scholar (free) vs Pioneer (paid) access control via `check_tier()`
- Phase 1: `PIONEER_ACCESS_KEYS` env var validation (Phase 2 Polar wiring in v0.5.13)

### Testing
- 308 tests

### Pull Requests
- PR #122

### Credits
- Implementation: RNA (Claude Code, CSO)
- Architecture: T (Manus AI, CTO)
- Human Orchestrator: Alton

---

## v0.5.10 - Trinity Verified (April 5, 2026)

End-to-end Trinity validation verified with real multi-model inference. Timeout + token fixes.

### Fixes
- 600-second timeout for long-running Trinity validation sessions
- Z Guardian `max_tokens` enforcement (8,192 ceiling)
- Prior reasoning compression — resolves Z Agent token overflow

### BYOK Update
- Anthropic Claude 4 family added: `claude-opus-4-6`, `claude-sonnet-4-6`

### Registration
- Two-tier PILOT/EA registration with invite codes

### Testing
- 290 tests

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specifications: T (Manus AI, CTO)
- Human Orchestrator: Alton

---

## v0.5.9 - BYOK Model Refresh (April 4, 2026)

Claude 4 family support added to BYOK provider.

### BYOK
- `claude-opus-4-6` and `claude-sonnet-4-6` added to Anthropic provider
- Model list updated across all agents

### Credits
- Implementation: RNA (Claude Code, CSO)

---

## v0.5.8 - Trinity Restored + Z Guardian Hardened (April 3, 2026)

Z Guardian reliability hardened. Trinity pipeline restored to full operation.

### Z Guardian
- Hardened `max_tokens` guardrail — prevents mid-JSON truncation
- Token ceiling monitor active on all agent calls

### Trinity
- Full X-Z-CS pipeline verified end-to-end
- Prompt structure aligned with Genesis v4.2 citation architecture

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specifications: T (Manus AI, CTO)

---

## v0.5.7 - Two-Tier Pioneer + SYSTEM_NOTICE (March 29, 2026)

Invite-code access tiers and server-side context injection.

### Access Tiers
- Two-tier system: PILOT (invite-only) + EA (Early Adopter)
- PILOT detection at registration endpoint

### SYSTEM_NOTICE
- Server-side context injection for all tool calls
- Enables version and policy notices without client-side changes

### Credits
- Implementation: RNA (Claude Code, CSO)
- Strategy: T (Manus AI, CTO)

---

## v0.5.6 - Gateway (March 23, 2026)

Early Adopter Registration Gateway deployed. Privacy Policy v1.0 + T&C v1.0. Z-Protocol consent-first design. PR #99.

### Early Adopter Registration
- **Registration Gateway** live at `verifimind.ysenseai.org/register` with consent-first Z-Protocol design
- **Privacy Policy v1.0** and **Terms of Service v1.0** — T-reviewed, Z-Protocol compliant
- **Opt-Out System** with UUID-based data deletion at `/optout`
- **Firestore** as EA data store (native to GCP, free tier covers EA volume)

### Phase 55 Metrics (Report 062 — W12 Fully Closed)

| Metric | Value | Change from v0.5.5 |
|--------|-------|--------------------|
| Verified Engagement Hours | 2,250+ | +150 from 2,100+ |
| Value Confirmation Rate | 96.0% | +32.3pp from 63.7% |
| Total Users | 1,480+ | +280 from 1,200+ |
| Test Count | 290 | +82 from 208 |
| GCP Revision | 00282-qm4 | New deployment |

### DFSC 2026
- Campaign live on Mystartr: [rewards.mystartr.com/projects/verifimind](https://rewards.mystartr.com/projects/verifimind)
- Pitch deck v3.3 submitted (14 slides)

### Landing Page (verifimind.io)
- Updated hero banner with v0.5.6 branding and Phase 55 metrics
- EA Registration CTA section with direct link to registration
- Mystartr campaign section with all 4 reward tiers
- Service Analytics Dashboard updated through W12

### Wiki
- **Early Adopter Program** page created by RNA (CSO) with API docs, curl examples, and Z-Protocol compliance details

### Credits
- EA Gateway Implementation: RNA (Claude Code, CSO)
- Landing Page & Documentation: T (Manus AI, CTO)
- Metrics Validation: AY (Antigravity, COO)
- Human Orchestrator: Alton (L)

---

## v0.5.5 - Trinity Quality Baseline (March 13, 2026)

Critical schema regression fix for `run_full_trinity`. Quality baseline for v0.6.0. PR #89.

### Bug Fixes
- **Critical:** Fixed `founder_summary` field assigned as post-construction Python attribute on Pydantic `BaseModel` — Pydantic rejects at runtime. Declared as proper `Optional[dict]` field in `TrinitySynthesis`.
- Individual agent calls (`consult_agent_x/z/cs`) were unaffected throughout.

### Testing
- 208/208 tests passing
- 3 regression tests added to guard against schema-class bugs

### Credits
- Implementation: RNA (Claude Code, CSO)
- Diagnosis: T (Manus AI, CTO)

---

## v0.5.4 - X Agent v4.3 + Token Monitor (March 12, 2026)

X Agent creator-centric rewrite, founder_summary layer, research_prompts bridge, Token Ceiling Monitor. PRs #83–88.

### X Agent v4.3 — Creator-Centric
- Removed VerifiMind self-referential bias from X Agent analysis
- Creator-centric evaluation: focuses on the concept being analyzed, not VerifiMind itself
- `founder_summary` plain-language layer for non-technical stakeholders

### New MCP Tools
- **`research_prompts`** — Generates optimized prompts for Perplexity/Grok research bridge
- **Token Ceiling Monitor** — Tracks token usage against 8,192 ceiling per agent

### Testing
- 208/208 tests passing
- 54.3% coverage

### Credits
- Implementation: RNA (Claude Code, CSO)
- Specifications: T (Manus AI, CTO)

---

## v0.5.3 - Phase 47 Ground Truth (March 15, 2026)

Forensic deduplication audit. Engagement metrics corrected to verified Ground Truth baseline.

### Data Integrity
- **Phase 47 Ground Truth Reset:** COO AY's forensic audit identified 37.4% duplicate session inflation
- **Engagement Hours:** Corrected from ~4,000 to **2,100+** (forensic deduplication)
- **Value Confirmation Rate:** Corrected from 84.5% to **63.7%** (100% unique `insertId` baseline)
- **Users:** Corrected to **1,200+** (bot sessions deduplicated, actual user count increased)
- **Ingestion Registry:** Implemented `ingestion_registry.json` safeguard to prevent future duplication

### Transparency
- Full correction documented in README with Phase 47 Forensic Audit section
- "We believe honest self-correction builds stronger credibility than inflated numbers."

### Credits
- Forensic Audit: AY (Antigravity, COO)
- Documentation: T (Manus AI, CTO)
- Human Orchestrator: Alton (L)

---

## v0.5.2 - Sentinel-Verified (March 9, 2026)

Genesis v4.2 citation enforcement. Release gate PASSED (11/11 blind tests). PRs #77–78.

### Genesis v4.2 "Sentinel-Verified" — Forced Citation Architecture

T's C-S-P methodology (Compression, Selection, Precision) applied to all 3 agents:

**Z Guardian v4.2:**
- `frameworks_cited[]` per reasoning step — compressed codes (e.g., `"GDPR"`, `"EU-AI-Act"`, `"SG-MGF"`), max 5 per step
- `scoring_breakdown` — per-dimension scores with framework attribution (5 dimensions × score + weight + frameworks)
- `applicable_frameworks` — full framework names organized by tier, output once at end (not repeated per step)
- `total_frameworks_evaluated` — count of unique frameworks across all applicable tiers
- **Token efficiency:** Z Agent ~7,500 → ~4,450 tokens (45.8% headroom below 8,192 ceiling)

**CS Security v1.1 Sentinel-Verified:**
- `stage` field per reasoning step (6-stage pipeline now explicit in output)
- `standards_cited[]` per reasoning step
- `stages_completed[]` — all 6 stages reported in every response
- `dimensions_evaluated` — all 12 dimensions (6 traditional + 6 agentic) with findings
- `macp_security_assessment` — 6 MACP v2.0 security properties evaluated
- `standards_referenced` — all standards actually cited in the analysis

**X Agent v4.2:**
- `competitive_analysis` object — explicit positioning vs LangChain, CrewAI, AutoGen, OpenAI Swarm + `unique_moat`

### Pydantic Schema (reasoning.py)
8 new Optional fields — all backward-compatible, zero regressions:
- `XAgentAnalysis.competitive_analysis`
- `ZAgentAnalysis.scoring_breakdown`, `applicable_frameworks`, `total_frameworks_evaluated`
- `CSAgentAnalysis.stages_completed`, `dimensions_evaluated`, `macp_security_assessment`, `standards_referenced`

### Release Gate
- Blind Test #3 PASSED — L (GODEL), March 9, 2026
- 11 Trinity runs across 8 concepts — zero misclassifications
- Citation strategy confirmed: compressed codes are token-efficiency anchors
- CTO sign-off: Issue #34 closed

### MCP Registry
- `server.json` v2.2.0 — 10 tools listed, updated keywords and description
- Registry: `io.github.creator35lwb-web/verifimind-genesis`

### Testing
- 198/198 tests passing (unchanged from v0.5.1)

### Credits
- Implementation: RNA (Claude Code, CSO)
- Citation mitigation strategy: T (Manus AI, CTO) — C-S-P methodology
- Blind testing: L (GODEL)
- Sign-off: T (Manus AI, CTO)

---

## v0.5.1 - Sentinel (March 7, 2026)

Sentinel architecture deployed. Z-Protocol v1.1 + CS Security v1.1. PRs #71–75.

### Z-Protocol v1.1 "Sentinel" — 21 Frameworks, 4-Tier Jurisdictional

Upgraded from 12 flat frameworks to 21 frameworks in a 4-tier jurisdictional architecture:

| Tier | Jurisdiction | Frameworks |
|------|-------------|-----------|
| Tier 1 | International (always applied) | NIST AI RMF, NIST Agent Standards, UNESCO, OECD, ISO/IEC 42001, Berkeley CLTC |
| Tier 2 | EU/EEA | EU AI Act (Digital Omnibus), Article 50 watermarking, GDPR, EU Cybersecurity Act |
| Tier 3 | US | CCPA, CA TFAIA, CA SB 942, TX RAIGA, Colorado AI Act |
| Tier 4 | ASEAN | Malaysia PDPA 2025, Singapore Agentic AI MGF, Vietnam AI Law 134/2025 |

**New 6th red line veto trigger:** Undisclosed AI-generated content in regulated contexts

### CS Security Agent v1.1 "Sentinel" — 6-Stage, 12-Dimension

Upgraded from 4-stage/6-dimension to 6-stage/12-dimension:

**2 new stages:**
- Stage 2: Agentic Threat Analysis (OWASP Top 10 for Agentic AI Applications)
- Stage 5: Reasoning-Layer Audit (tool poisoning, tool shadowing, rugpull detection)

**6 new agentic dimensions:**
Agent Identity Verification, Reasoning Integrity, Tool Call Validation, Memory/State Integrity, Cross-Agent Trust, Human Override Effectiveness

**MACP v2.0 security properties assessed per run:**
Git audit trail, Human-gated execution, Platform isolation, Credential separation, Artifact integrity, Transport security

### Socratic Questions
- Minimum 5 (up from 3)
- 4 categories: Adversarial Thinking, Scale Testing, Failure Mode, Human Override

### Testing
- 198/198 tests passing

### Credits
- Specifications: T (Manus AI, CTO)
- Implementation: RNA (Claude Code, CSO)
- Validation: L (GODEL)

---

## v0.5.0 - Foundation (March 1, 2026)

The architectural hardening release. Z-Protocol Approved (9.2/10). PR #60.

### SessionContext Tracing
- 8-character `_session_id` correlation token per Trinity run
- Ephemeral, never stored — debugging only
- Enables per-run tracing across all agents

### Error Handling v2
- `build_error_response()` — structured, consistent errors across all 10 tools
- Error responses include tool name, error type, and actionable guidance

### Health Endpoint v2
- `health_version: 2` with richer diagnostics
- Session tracking status and BYOK availability
- Provider health checks

### Smithery Removal
- Fully self-hosted on GCP Cloud Run
- Zero external dependencies
- MIGRATION.md added for Smithery users

### BYOK Hardening
- Retry logic for provider calls
- Graceful degradation for invalid keys
- Provider health checks integrated into health endpoint

### Documentation
- `docs/BYOK_GUIDE.md` — comprehensive BYOK usage guide
- `docs/SECURITY_SPEC.md` — Z-Protocol security specification
- `MIGRATION.md` — Smithery → direct connection migration guide

### Testing
- 205 automated tests (up from 175)
- 55.1% coverage (up from 53.6%)
- All 10 acceptance criteria met

### Credits
- Implementation: CTO RNA (Claude Code)
- Strategy & Public Materials: CSO R (Manus AI)
- Metrics Validation: COO AY (Antigravity)
- Human Orchestrator: L

---

## v0.4.5 - BYOK Live (February 28, 2026)

Per-tool-call BYOK with ephemeral provider factory. PR #55.

### New Features
- Per-tool-call BYOK: `api_key` and `llm_provider` parameters on every tool
- Ephemeral provider factory — keys never stored
- Auto-detect key format (gsk_ → Groq, sk-ant- → Anthropic, sk- → OpenAI)
- 7+ provider support: Gemini, OpenAI, Anthropic, Groq, Mistral, Ollama, xAI

### Testing
- Triple-validated: Manus AI 6/6, Claude Code 6/6, CI 175 tests

### Credits
- Implementation: CTO RNA (Claude Code)
- Validation: CSO R (Manus AI)

---

## v0.4.4 - Version Bump + Favicon Fix (February 27, 2026)

### Bug Fixes
- Version bump alignment across all endpoints
- Favicon 48x48 with base64 Content-Security-Policy fix

### Credits
- Implementation: CTO RNA (Claude Code)

---

## v0.4.3 - Multi-Model Trinity + Y-Agent (February 26, 2026)

### New Features
- Y-Agent (Innovator) added to the council
- Multi-model trinity: Y (Innovator) + X (Analyst) + Z (Guardian) + CS (Validator)
- 4-agent architecture established

### Credits
- Implementation: CTO RNA (Claude Code)
- Architecture: CSO R (Manus AI)

---

## v0.4.0 - Unified Prompt Templates (January 30, 2026)

### New MCP Tools (6 new tools, 10 total)

| Tool | Purpose | Parameters |
|------|---------|------------|
| `list_prompt_templates` | List/filter templates | agent_id, category, tags |
| `get_prompt_template` | Get template by ID | template_id, include_content |
| `export_prompt_template` | Export to MD/JSON | template_id, format |
| `register_custom_template` | Create custom template | name, agent_id, content, ... |
| `import_template_from_url` | Import from URL/Gist | url, validate |
| `get_template_statistics` | Registry statistics | - |

### Template Library (6 libraries, 18+ templates)

| Library | Agent | Genesis Phase | Templates |
|---------|-------|---------------|-----------|
| `startup_validation` | X | Phase 1 | 3 |
| `market_research` | X | Phase 1 | 3 |
| `ethics_review` | Z | Phase 2 | 3 |
| `security_audit` | CS | Phase 3 | 3 |
| `technical_review` | CS | Phase 3 | 3 |
| `trinity_synthesis` | ALL | Phase 4 | 3 |

### Template Features
- **Prompt Export** - Download as Markdown/JSON with full documentation
- **Custom Variables** - User-defined placeholders with validation
- **Version Control** - Template versioning and changelog
- **Import from URL** - GitHub Gist and raw file support
- **Provider Compatibility** - Multi-LLM awareness matrix
- **Genesis Methodology Tags** - Phase alignment (phase-1 to phase-4)

### Files Added
- `templates/models.py` - PromptTemplate, TemplateVariable models
- `templates/registry.py` - TemplateRegistry singleton
- `templates/export.py` - Markdown/JSON export utilities
- `templates/import_url.py` - URL/Gist import functionality
- `templates/library/*.yaml` - 6 template library files

### Files Modified
- `server.py` - Added 6 new MCP tools, version 0.4.0
- `http_server.py` - Updated tool count to 10, version 0.4.0

### Credits
- Implementation: Claude Code
- Architecture Review: Manus AI (CTO)

---

## v0.3.5 - Input Sanitization + Security Hardening (January 30, 2026)

### Security Enhancements

#### Input Sanitization Module
Comprehensive input sanitization for all MCP tools to protect against:

| Attack Type | Protection | Status |
|------------|------------|--------|
| Prompt Injection | Pattern detection + logging | Active |
| XSS Attacks | HTML entity escaping | Active |
| Null Byte Injection | Control character removal | Active |
| Input Length Abuse | Field truncation | Active |

**Sanitization Functions:**
- `sanitize_concept_name()` - Concept name sanitization (max 200 chars)
- `sanitize_description()` - Description sanitization (max 10,000 chars)
- `sanitize_category()` - Category sanitization (max 100 chars)
- `sanitize_context()` - Context sanitization (max 5,000 chars)
- `sanitize_concept_input()` - Full concept input sanitization
- `detect_prompt_injection()` - Pattern-based injection detection
- `is_safe_input()` - Quick safety check

**Prompt Injection Detection Patterns:**
- "ignore previous/all instructions"
- "disregard all previous prompts"
- "you are now a..."
- System prompt markers ([INST], <|im_start|>, etc.)
- Role hijacking attempts

### Integration
All four MCP tools now sanitize inputs:
- `consult_agent_x` - Sanitized
- `consult_agent_z` - Sanitized
- `consult_agent_cs` - Sanitized
- `run_full_trinity` - Sanitized

### Files Modified
- `mcp-server/src/verifimind_mcp/server.py` - Added sanitization to all tools
- `mcp-server/src/verifimind_mcp/utils/sanitization.py` - Fixed pattern for "disregard all previous"
- `mcp-server/http_server.py` - Updated version to v0.3.5

### Files Created
- `mcp-server/requirements.txt` - For CI/CD compatibility

### Testing
- 29/29 sanitization unit tests passing
- Server imports successfully
- All existing functionality preserved

### Credits
- Implementation: Claude Code
- Task: internal Issue #3

---

## v0.3.2 - Gemini 2.5 Model Update (January 29, 2026)

### Bug Fixes
- **Critical**: Fixed Gemini 1.5-flash model retirement
  - Changed default model from `gemini-1.5-flash` to `gemini-2.5-flash`
  - Updated `GeminiProvider` class default in `provider.py`
  - Updated `PROVIDER_CONFIGS` models list

### Technical Details
- **Root Cause**: Google retired `gemini-1.5-flash` model in 2026
- **Error**: `404 models/gemini-1.5-flash is not found`
- **Resolution**: Default to `gemini-2.5-flash` (stable, FREE tier)

### Deployment
- Deployed to GCP Cloud Run: `verifimind.ysenseai.org`
- All v0.3.1 protection features remain active

### Credits
- Implementation: Claude Code

---

## v0.3.1 - Smart Fallback + Rate Limiting + Per-Agent Providers (January 29, 2026)

### New Features

#### Rate Limiting (EDoS Protection)
Protects against Economic Denial of Sustainability attacks:

| Limit | Value | Purpose |
|-------|-------|---------|
| Per IP | 10 req/min | Prevent single-user abuse |
| Global | 100 req/min/instance | Prevent auto-scale cost attacks |
| Burst | 2x limit | Allow short bursts |

**Environment Variables:**
```bash
RATE_LIMIT_PER_IP=10      # requests per minute per IP
RATE_LIMIT_GLOBAL=100     # requests per minute per instance
RATE_LIMIT_BURST=2.0      # burst multiplier
RATE_LIMIT_WINDOW=60      # window in seconds
```

#### Smart Fallback Per-Agent Provider System
Intelligent provider selection optimized for each agent's specialty:

| Agent | Default (FREE) | Recommended (BYOK) | Specialty |
|-------|----------------|-------------------|-----------|
| **X Agent** | Gemini | Gemini | Innovation, creativity |
| **Z Agent** | Gemini | Anthropic Claude | Ethical reasoning |
| **CS Agent** | Gemini | Anthropic Claude | Code/security analysis |

**Strategy:**
- **Default**: All agents use Gemini (FREE tier) - no cost to maintainer
- **Smart Upgrade**: If `ANTHROPIC_API_KEY` is set, Z and CS agents automatically use Claude
- **Per-Agent Override**: `X_AGENT_PROVIDER`, `Z_AGENT_PROVIDER`, `CS_AGENT_PROVIDER` env vars

#### New Helper Functions
- `get_agent_provider(agent_id, ctx)` - Get optimized provider for specific agent
- `get_trinity_providers(ctx)` - Get all three agent providers at once
- `get_provider_status()` - Diagnostic function showing current configuration

### Bug Fixes
- **Critical**: Fixed deprecated Gemini model causing 404 errors
  - Changed default model from `gemini-2.0-flash-exp` to `gemini-1.5-flash`
  - Updated `GeminiProvider` class default in `provider.py`
  - Updated `PROVIDER_CONFIGS` models list

### Technical Details
- **Root Cause**: Google deprecated `gemini-2.0-flash-exp` model
- **Error**: `404 models/gemini-2.0-flash-exp is not found for API version v1beta`
- **Resolution**: Default to `gemini-1.5-flash` (stable, FREE tier)

### Environment Variables
```bash
# Default: All agents use Gemini FREE tier
GEMINI_API_KEY=your-key

# Optional: Z and CS automatically upgrade to Claude if set
ANTHROPIC_API_KEY=your-key

# Optional: Per-agent overrides
X_AGENT_PROVIDER=gemini
Z_AGENT_PROVIDER=anthropic
CS_AGENT_PROVIDER=anthropic
```

### Files Modified
- `mcp-server/src/verifimind_mcp/llm/provider.py` - Updated default Gemini model
- `mcp-server/src/verifimind_mcp/config_helper.py` - Added smart fallback functions
- `mcp-server/src/verifimind_mcp/server.py` - Updated all tools to use per-agent providers
- `mcp-server/src/verifimind_mcp/middleware/rate_limiter.py` - NEW: Rate limiting middleware
- `mcp-server/src/verifimind_mcp/middleware/__init__.py` - NEW: Middleware module
- `mcp-server/http_server.py` - Integrated rate limiting, updated version
- `.env.example` - Added rate limiting variables
- `CHANGELOG.md` - This update
- `SERVER_STATUS.md` - Updated status

### Benefits
- **Sustainable**: Public server uses FREE Gemini tier (no cost to maintainer)
- **Accessible**: Works out-of-box for everyone
- **Optimized**: Right model for each agent when BYOK configured
- **Flexible**: Full customization via environment variables

### Credits
- Implementation: Claude Code
- Architecture: Alton Lee Wei Bin (CTO Team YSenseAI)

---

## v0.3.0 - BYOK Multi-Provider Support (January 28, 2026)

### BYOK (Bring Your Own Key) Enhancement

This release implements full multi-provider BYOK support, enabling users to connect their own LLM API keys for multiple providers, making the system sustainable without increasing maintainer costs.

### New Features
- **Multi-Provider Support**: Added support for 7 LLM providers:
  - Gemini (FREE tier available)
  - Groq (FREE tier available)
  - OpenAI
  - Anthropic
  - Mistral (NEW)
  - Ollama (local, FREE) (NEW)
  - Mock (testing)

- **Automatic Fallback**: New `LLM_FALLBACK_PROVIDER` environment variable enables automatic fallback if primary provider fails

- **Provider Configuration**: New `PROVIDER_CONFIGS` dictionary with metadata about each provider including:
  - Default models
  - Available models
  - Free tier availability
  - Rate limits

- **Validation Utilities**: New helper functions:
  - `get_provider_with_fallback()` - Factory with automatic fallback
  - `validate_provider_config()` - Validate provider setup
  - `list_providers()` - List all available providers
  - `list_free_tier_providers()` - List free tier options

### Files Modified
- `mcp-server/src/verifimind_mcp/llm/provider.py` - Added Mistral and Ollama providers, fallback support
- `mcp-server/src/verifimind_mcp/llm/__init__.py` - Updated exports
- `mcp-server/src/verifimind_mcp/config_helper.py` - Multi-provider support
- `mcp-server/src/verifimind_mcp/server.py` - Added Groq/Mistral config fields
- `.env.example` - Updated with BYOK v0.3.0 configuration
- `MCP_SETUP_GUIDE.md` - Updated BYOK documentation
- `CHANGELOG.md` - This update

### Environment Variables
```bash
# Primary provider
LLM_PROVIDER=gemini

# Fallback provider
LLM_FALLBACK_PROVIDER=mock

# Optional overrides
LLM_MODEL=gemini-1.5-flash
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=4096
```

### Breaking Changes
- None. Backward compatible with v0.2.x environment variables.

### Credits
- Implementation: Claude Code
- Specifications: Manus AI (T), CTO - Team YSenseAI

---

## v0.2.5 - Documentation & Encoding Fixes (January 2026)

### Documentation
- Improved BYOK documentation
- Fixed encoding issues in documentation files

---

## v1.0.2 - IP Update (November 19, 2025)

### Security
- Added **Genesis Prompt Engineering Methodology** to the defensive publication to establish prior art for the multi-model validation process.

---

## Phase 2 Track 1 - Complete (November 19, 2025)

### Code Enhancements
- [x] Code cleanup and organization
- [x] Comprehensive error handling with custom exception hierarchy
- [x] Testing infrastructure with 18 async tests
- [x] Structured logging framework
- [x] Professional CLI with argparse

### Documentation Cleanup
- [x] Consolidated vision, architecture, and roadmap documentation
- [x] Archived historical summary files
- [x] Added Concept Scrutinizer methodology specification
- [x] Created clear documentation hierarchy

### Project Organization
- [x] Moved demo scripts to `examples/`
- [x] Moved test files to `tests/`
- [x] Moved utility scripts to `scripts/`
- [x] Created `archive/` for historical files
- [x] Created `docs/methodology/` for foundational docs

### Canonical Documentation
- `docs/VISION.md` - Consolidated from 3 vision documents
- `docs/ARCHITECTURE.md` - Consolidated from 2 architecture documents
- `docs/ROADMAP.md` - Consolidated from 2 roadmap documents

---

## Phase 1 - Complete (November 15, 2025)

### Initial Setup
- [x] Initial codebase sync to GitHub
- [x] Project structure setup
- [x] Configuration files and setup documentation

### Core Implementation
- [x] LLM provider abstraction (OpenAI, Anthropic)
- [x] X-Z-CS agent framework
- [x] Iterative code generation engine
- [x] Agent orchestration system

---

## Phase 2 Track 2 - In Progress

### Genesis Methodology Formalization
- [ ] Genesis Methodology white paper
- [ ] RefleXion C1 case study documentation
- [ ] API documentation

---

**Document Version**: 3.0
**Last Updated**: March 23, 2026

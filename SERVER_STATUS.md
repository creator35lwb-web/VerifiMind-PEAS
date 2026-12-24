# VerifiMind-PEAS Server Status

**Last updated:** December 24, 2026

**Evidence cutoff:** PR #436 deployment (revision `00532-28h`) verified December 24,
2026, 11:55–12:05 UTC (19:55–20:05 in Malaysia): binding check, live pages against the
merged code, and smoke oracle. Earlier: PR #433 deployment (revision `00531-rgm`)
verified December 22, 2026, 17:53–18:06 UTC (01:53–02:06 on December 23 in Malaysia): binding check, live
pages against the merged code, and smoke oracle. Earlier: v0.5.73 deployment
(revision `00530-hl8`) verified December 18, 2026: two independent binding checks,
client checks on both addresses and smoke oracles (01:44–01:55 UTC, 09:44–09:55 in
Malaysia); Release v0.5.73 and Registry 3.50.0 verified December 18, 2026 by 02:20
UTC. Earlier: v0.5.72 deployment
(revision `00529-csx`) verified December 17, 2026: the CTO's binding check and
smoke oracle (the oracle at 09:15–09:25 UTC, 17:15–17:25 in Malaysia), then an
independent binding re-check at about 18:15 UTC; Release v0.5.72 and Registry
3.49.0 verified December 18, 2026 by 01:08 UTC; v0.5.71 deployment (revision `00528-8t6`) verified December 11, 2026: the
CTO's public checks from 12:22 UTC, then the binding check and smoke oracle at
23:32–23:42 UTC (07:32–07:42 on December 12 in Malaysia); Release v0.5.71 and
Registry 3.48.0 verified December 12, 2026 by 00:16 UTC; v0.5.70
deployment (revision `00527-6md`) verified December 4, 2026, 09:20–09:53 UTC
(17:20–17:53 in Malaysia); Release v0.5.70 and Registry 3.47.0 verified by 10:10
UTC; v0.5.69 deployment (revision `00526-krk`) verified
December 1, 2026, 18:16–18:59 UTC (December 2 in Malaysia); PR #406 deployment
(revision `00525-6sr`) verified read-only December 1, 2026, 08:21–08:28 UTC; v0.5.68
deployment verified November 5, 2026, 09:14–09:35 UTC
(17:14–17:35 in Malaysia, the operator's timezone); Release and Registry verified
November 6, 2026, 04:49–04:59 UTC, and re-read November 9; ambient notice
refreshed November 9, 2026 at 15:15 UTC and verified by 15:21 UTC (23:21 in
Malaysia). The v0.5.67 deployments of
October 27 and November 1, 2026 (`00519-4c2` through `00522-hnp`) are summarized
below; v0.5.66 was verified October 18, 2026, and earlier revisions are listed
in the deployments table.

**Status authority:** this dated operational snapshot; release history lives in
[`CHANGELOG.md`](CHANGELOG.md) and [GitHub Releases](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases).

## Current production snapshot

| Surface | Verified state |
|---|---|
| Application | **v0.5.73** — HTTPS redirect fix: `/mcp` without the final slash now answers `308` with the relative path `/mcp/` (query string kept), so a client stays on HTTPS and keeps its POST and body. From v0.5.19 until this release the redirect named `http://`, built from the plain-HTTP hop behind Cloud Run's TLS front end: the MCP Python SDK refused it, and Node followed it and ended with `405`. `/health` advertises `/mcp/`, and the configuration generator, `scripts/setup-mcp.sh` and the Registry workflow summary name `/mcp/`. Clients that never follow redirects still need the final slash. No authentication, hosted routing, model, prompt, rate-limit or dependency change: the pinned set is v0.5.71's (Authlib 1.9.11 / joserfc 1.7.7 / pydantic 2.14.4 on FastMCP 4.2.8 / MCP SDK 2.3.0 / Starlette 1.8.0 / FastAPI 0.165.1 / uvicorn 0.54.0 / cryptography 50.0.2), and v0.5.72's BYOK model catalogue, v0.5.70's provider data-use notice (see Policies) and v0.5.69's first-use changes (hosted CS `reasoning_effort: low`, plain retry guidance, the revision name in every tool response and in `/health`) are unchanged. Authlib advisory GHSA-2c3j-qwxw-7hg9 names 1.9.11 in both its affected range and its patched field; it concerns Authlib as an OAuth client, the v0.5.71 CTO review identified no use of that flow on the inspected hosted path, and OAuth stays dark. Protocol era `2026-07-28` advertised and served |
| Public merge | [`eb2a583f900591a104929a17937c85ff37c492b9`](https://github.com/creator35lwb-web/VerifiMind-PEAS/commit/eb2a583f900591a104929a17937c85ff37c492b9) (PR #429) |
| Merged head | `0a5c2a797f1cecd6a737c43291a455285adc7e76` (the CTO-reviewed head; the merge tree `84aac159ad0e` equals the head's tree) |
| Merge base | `b9da54250729e870c8ac227779690d0a8fd876db` |
| Cloud Build | `92e71a95-36d1-42be-b2bb-1a0222cd82e1` — **SUCCESS**, started 3 s after the merge, `COMMIT_SHA` bound to the merge; image `sha256:9e962394de7b9843f6a2d0d92edbce622e7d4c0b68fd7d470638efb4c8a4a489`, the digest the release revision `00530-hl8` runs. The serving revision has its own build, below |
| Serving revision | **`verifimind-mcp-server-00532-28h`** at 100% traffic, Ready (December 24, 2026, 07:55 UTC). It carries [PR #436](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/436), which withdraws the April 2026 Cowork analysis, under the same version 0.5.73. Merge `382b8572ed5ab239225eef0ac996eda9d521d914` (the merge tree equals the head `5ad6c62e`) → Cloud Build `fa97d231-af86-4227-a845-8efdac061c49` → image `sha256:a8420653f87cced22ea83f6ce48c2795924d3f023fd8646002800d167be97e35`. Environment variables (names, values and secret references), resources, scale, concurrency, timeout, service account, ports and probes are identical to `00531-rgm`; only the image differs. `/health` reports version 0.5.73 and this revision name |
| Previous revision | `verifimind-mcp-server-00531-rgm` — PR #433, the corrected research pages (image `sha256:a2d890a68519e5d88fda38dfdc5b667c8b3c96dfaf00a3d3c7685b7aacd48a3b`), retained as the rollback target for #436; rolling back to it would bring back the withdrawn Cowork analysis. `verifimind-mcp-server-00530-hl8` — the v0.5.73 release revision (image `sha256:9e962394de7b9843f6a2d0d92edbce622e7d4c0b68fd7d470638efb4c8a4a489`), retained; `verifimind-mcp-server-00529-csx` — v0.5.72 (image `sha256:980c0b7bf41d3a174c437217098dd28932eb8e04c785403019d793af65cb9d3d`), retained as the rollback target for v0.5.73; rolling back to it would bring back the `http://` redirect. `verifimind-mcp-server-00528-8t6` — v0.5.71 (image `sha256:9a55a1bf6dea3c1d19030e84c2c7df0d4eaa8ca0cab4c11bb9f34d16ab5a0224`), retained; `verifimind-mcp-server-00527-6md` — v0.5.70 (image `sha256:f206b1f55bb2f0a0d6e6b19b21d72391e9afa8e408dfe06ba399f71f09c3bbf6`), retained; `verifimind-mcp-server-00526-krk` — v0.5.69 (image `sha256:a1f6f1dd0155fe37c6d448dc09aad4a8e540e45b87c87e25259b87999e307851`), retained; `verifimind-mcp-server-00525-6sr` — v0.5.68 with PR #406 (image `sha256:cdfc58c14a07f1626265c1ecf27744a92a71a30b876bcca0fc92355b2bedc316`), retained; `verifimind-mcp-server-00524-wvn` — configuration-only notice refresh on the v0.5.68 release image, retained; `verifimind-mcp-server-00523-pwq` — the v0.5.68 release revision, retained; `verifimind-mcp-server-00522-hnp` — v0.5.67 with #396 (image `sha256:1e5c9ce7ab80cac4e9d3e0dcb2df1f58a03f586525c574b9f4e8ccf64d99d63b`), retained |
| MCP Registry package | **3.50.0** — published by the [v0.5.73 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.73) on December 18, 2026 at 02:18 UTC (10:18 in Malaysia) through the registry workflow (run 50208355675); the tag resolves to the deployed merge `eb2a583f` itself; API-verified live and marked latest, and its record matches the tagged `server.json` in name, title, description, version, repository and remotes. The previous package, 3.49.0, was published by the [v0.5.72 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.72) and is no longer marked latest; 3.48.0 was published by the [v0.5.71 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.71); 3.47.0 was published by the [v0.5.70 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.70); 3.46.0 was published by the [v0.5.69 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.69); 3.45.0 was published by the [v0.5.68 GitHub Release](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.68), which also covers v0.5.67, whose 3.44.0 manifest was never published |
| Tool inventory | **13 defined / 8 active / 5 temporarily unavailable** |
| MCP transport | Streamable HTTP, **stateless** (no session header); protocol `2026-07-28` advertised and served sessionless; the handshake eras up to `2025-11-25` remain supported on the same mount |
| Firestore | Connected during verified post-deploy health checks |
| Runtime failover | `runtime_failover_enabled: false` |
| Hosted X | Gemini `gemini-3.5-flash-lite` |
| Hosted Z | Groq `openai/gpt-oss-120b` |
| Hosted CS | Groq `openai/gpt-oss-120b`, `reasoning_effort: low` (since v0.5.69) |
| BYOK model catalogue | `current` on `/health`. Gemini, OpenAI, Anthropic, Mistral and Cerebras re-verified December 17, 2026; Groq stays at November 4, 2026, because the evaluation key was rejected, so Groq's 90-day window is the first to lapse, on February 3, 2027, unless it is re-verified before then. Mistral's default, `mistral-medium-3.5`, retires on April 30, 2027 and needs a tested replacement before then |
| Account service | Registration and UUID-linked account features are **temporarily unavailable during security maintenance** (since September 17, 2026) |
| Ambient MCP notice | Delivered as `_system_notice` on every tool response since `verifimind-mcp-server-00524-wvn`: *"VerifiMind is live (MCP 2026-07-28): 8 active tools, 5 temporarily unavailable, all free. Registration for the four execution tools starts on a date announced at https://verifimind.ysenseai.org/terms at least 14 days in advance, not before. Account features remain in maintenance."* The text names no version, since every response also carries `_server_version`, so later deployments, which carry the configuration forward, cannot leave an old version in it. Its tool counts and protocol era are current; a change to either needs another refresh. The previous value still announced v0.5.66 |
| OAuth 2.1 authorization server | Deployed **dark**: credential issuance off, MCP enforcement off. The two discovery documents are served; the OAuth endpoints answer `503` |
| Policies | Terms v2.7 / Privacy v2.8, published and effective December 4, 2026. Section 7 of the Privacy Policy describes the hosted providers' data use and states that BYOK applies stage by stage (see Application). The registration requirement for the four execution tools takes effect on a date announced on the policy pages at least 14 days in advance, and not before (no date has been announced) |

## Release verification

### v0.5.73 (December 18, 2026)

- [Public PR #429](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/429) was merged by the
  maintainer on 2026-12-18 at 01:40:50 UTC (09:40 in Malaysia). The merge tree
  `84aac159ad0e` is identical to the reviewed head's tree.
- Review: the CTO reviewed head `0a5c2a79`. The CTO's own commit on that head
  made `/health` advertise `/mcp/`, corrected the Registry workflow summary,
  added tests for `HEAD`, the request body and repeated query keys, and narrowed
  the security wording. Nine of nine hosted checks passed on the head, and eight
  of eight on the merge.
- Build: Cloud Build `92e71a95-36d1-42be-b2bb-1a0222cd82e1` started 3 s after the
  merge from the exact merge source (`COMMIT_SHA` bound) and succeeded at
  01:43:13 UTC; image
  `sha256:9e962394de7b9843f6a2d0d92edbce622e7d4c0b68fd7d470638efb4c8a4a489`.
  Revision `00530-hl8` ran that digest at 100% traffic, Ready at 01:43:09 UTC,
  until `00531-rgm` replaced it on December 22.
- Configuration: `00530-hl8` carries the same 11 environment-variable names and
  values, secret references, resources, scale, concurrency, timeout, service
  account, ports and probes as `00529-csx`, compared without printing values.
  The CTO and a second reviewer ran the comparison separately with identical
  results.
- The address without the final slash: `POST`, `GET` and `HEAD` on `/mcp` answer
  `308` with `Location: /mcp/`, and a query string is kept. The MCP Python SDK
  2.3.0 (FastMCP 4.2.8) listed the same 13 tools at both addresses; on v0.5.72 it
  refused the redirect. Node's `fetch` received HTTP 200 at both; on v0.5.72 it
  received `405` without the slash.
- Security impact, as the changelog states: clients that followed the old
  redirect could resend request headers and body over unencrypted HTTP. The
  retained logs (November 17 to December 17, 2026) cannot rule out exposure of
  request contents, because a request can fail before any tool runs. Earlier
  logs were unavailable.
- Public checks: `/health` reports 0.5.73, this revision, `/mcp/` as the MCP
  endpoint and the BYOK model catalogue `current` with no issues. The sign-in
  routes answer `503` while authentication is dark.
- Versioned smoke oracle, keyless legs: **45 pass / 0 stop / 0 instrument**
  against production. The v0.5.70 oracle was reused unchanged. The known-positive
  ran first: told to expect 0.5.72, it stopped on all four of its version checks,
  and also met our own rate limit, because two team members ran checks at once
  from one address. Team traffic from about 01:44 to 01:55 UTC is excluded from
  usage counts.
- Trinity: no post-deploy Trinity run was made for v0.5.73, because the release
  changes only the `/mcp` redirect and the advertised address; the four v0.5.69
  runs below remain the most recent post-deploy observations.
- Release and Registry: the maintainer published [GitHub Release v0.5.73](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.73)
  on December 18, 2026 at 02:18:44 UTC. Its tag resolves to the deployed merge
  `eb2a583f` itself, and the release event caused no build. The registry
  workflow (run 50208355675) ran from that commit and succeeded; Registry
  3.50.0 is active and marked latest (published 02:18:54 UTC), and 3.49.0 is no
  longer marked latest.

### v0.5.72 (December 17–18, 2026)

- [Public PR #421](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/421) was merged by the
  maintainer on 2026-12-17 at 09:07:29 UTC (17:07 in Malaysia). The merge tree
  `a70e5152aabf` is identical to the reviewed head's tree.
- Review: the CTO accepted the revised catalogue at head `4d8b2ea2` before the
  merge. An earlier refresh had renewed the dates from model listings alone; the
  providers' lifecycle notices showed five listed names retiring or redirected,
  and the revision drops them. Nine of nine hosted checks passed on the head, and
  eight of eight on the merge.
- Build: Cloud Build `21a0772d-8623-4fad-adea-25437d092573` started 4 s after the
  merge from the exact merge source (`COMMIT_SHA` bound) and succeeded at
  09:10:02 UTC; image
  `sha256:980c0b7bf41d3a174c437217098dd28932eb8e04c785403019d793af65cb9d3d`.
  The serving revision `00529-csx` runs that digest at 100% traffic.
- Configuration: `00529-csx` carries the same 11 environment-variable names and
  values, secret references, resources, scale, concurrency, timeout, service
  account, ports and probes as `00528-8t6`, compared without printing values; the
  same comparison, run on `00524-wvn` and `00523-pwq`, detects their different
  image and environment. An independent re-run at about 18:15 UTC gave identical
  output.
- Public checks: `/oauth/authorize` answers `503` while authentication is dark.
  `/health` reports 0.5.72, this revision and the BYOK model catalogue `current`
  with no issues (re-read December 18, 2026).
- Versioned smoke oracle, keyless legs (09:15–09:25 UTC): **45 pass / 0 stop /
  0 instrument** against production. The v0.5.70 oracle was reused unchanged,
  because this release changes no contract it checks. The known-positive ran
  first: told to expect 0.5.71, it stopped on exactly its four version checks.
- Trinity: no post-deploy Trinity run was made for v0.5.72, because the release
  changes only the BYOK model catalogue; the four v0.5.69 runs below remain the
  most recent post-deploy observations.
- Release and Registry: the maintainer published [GitHub Release v0.5.72](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.72)
  on December 18, 2026 at 01:06:25 UTC. Its tag resolves to the deployed merge
  `84e9d6d3` itself, and the release event caused no build. The registry
  workflow (run 50198286857) ran from that commit and succeeded; Registry
  3.49.0 is active and marked latest (published 01:06:40 UTC), and 3.48.0 is no
  longer marked latest.

### v0.5.71 (December 11–12, 2026)

- [Public PR #419](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/419) was merged by the
  maintainer on 2026-12-11 at 12:17:44 UTC (20:17 in Malaysia). The merge tree
  `be5c577d1b5f` is identical to the reviewed head's tree.
- Review: the CTO cleared head `cf0f6a07` before the merge. The review read the
  ten published Authlib advisories whose ranges include the old pin 1.9.4 (nine
  exclude 1.9.11; for the tenth, GHSA-2c3j-qwxw-7hg9, see the Application row)
  and checked the installed 1.9.11 client and parameter modules against the
  verified PyPI wheel. Nine of nine hosted checks passed on the head, and 14 of 14
  on the merge.
- Build: Cloud Build `1724e66f-3a66-4df9-8d64-061c1d6d26b8` started 4 s after the
  merge from the exact merge source (`COMMIT_SHA` bound) and succeeded; image
  `sha256:9a55a1bf6dea3c1d19030e84c2c7df0d4eaa8ca0cab4c11bb9f34d16ab5a0224`.
  The serving revision `00528-8t6` runs that digest at 100% traffic.
- Configuration: `00528-8t6` carries the same 11 environment-variable names and
  values, secret references, resources, scale, concurrency, timeout, service
  account, ports and probes as `00527-6md`, compared in-process without printing
  values (23:32 UTC); the same comparison flags the known notice change between
  `00524-wvn` and `00523-pwq`.
- Public checks: from 12:22 UTC the CTO ran 18 read-only checks against
  production, all passing, including `/oauth/authorize` answering `503` while
  authentication is dark. `/health` reports 0.5.71 and this revision (re-read
  December 12).
- Versioned smoke oracle, keyless legs (23:38–23:42 UTC): **45 pass / 0 stop /
  0 instrument** against production. The v0.5.70 oracle was reused unchanged,
  because this release changes no contract it checks. The known-positive ran
  first (23:33–23:38 UTC): told to expect 0.5.70, it stopped on exactly its four
  version checks. Its protocol legs pass in both eras after the MCP SDK move.
- Trinity: no post-deploy Trinity run was made for v0.5.71, because the release
  changes pinned dependencies only; the four v0.5.69 runs below remain the most
  recent post-deploy observations.
- Release and Registry: the maintainer published [GitHub Release v0.5.71](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.71)
  on December 12, 2026 at 00:01:51 UTC. Its tag resolves to the deployed merge
  `f6e60d83` itself, and the release event caused no build. The registry
  workflow (run 48902638595) ran from that commit and succeeded; Registry
  3.48.0 is active and marked latest (published 00:02:02 UTC), and 3.47.0 is no
  longer marked latest.

### v0.5.70 (December 4, 2026)

- [Public PR #412](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/412) was merged by the
  maintainer on 2026-12-04 at 05:44:41 UTC (13:44 in Malaysia). The merge tree
  `efb349bd9220` is identical to the reviewed head's tree.
- Review: the CTO reviewed the earlier head `968c6abd` and returned it for one
  bilingual correction: its advice to use BYOK or self-host promised more than a
  key for one Trinity stage delivers, because the other stages stay on the hosted
  defaults. The corrected head `3f1137f7` says in English and Malay that BYOK
  applies stage by stage, with tests that bind the wording to the per-stage
  provider resolution in `run_full_trinity`. The CTO cleared it before the merge
  (126 focused offline tests; nine of nine hosted checks passed).
- Build: Cloud Build `e5ba5302-2f9d-4dc8-97c5-b964daf19935` started 5 s after the
  merge from the exact merge source (`COMMIT_SHA` bound) and succeeded; image
  `sha256:f206b1f55bb2f0a0d6e6b19b21d72391e9afa8e408dfe06ba399f71f09c3bbf6`.
  The serving revision `00527-6md` runs that digest at 100% traffic.
- Configuration: `00527-6md` carries the same 11 environment-variable names and
  values, secret references, resources, scale, concurrency, timeout, service
  account, ports and probes as `00526-krk`, compared in-process without printing
  values; the same comparison flags the known notice change between `00524-wvn`
  and `00523-pwq`.
- Served policy text: the live `/privacy` and `/terms` pages, in HTML and in
  JSON, are byte-identical to the pages rendered from the merged tree (read at
  09:20 and again at 09:40 UTC). The Privacy Policy carries the per-stage BYOK
  wording in English and Malay and none of the superseded advice; renders of the
  v0.5.69 and `968c6abd` texts fail the same checks.
- Versioned smoke oracle, keyless legs (09:48–09:53 UTC): **45 pass / 0 stop /
  0 instrument** against production. Its policy-text checks were re-pinned to the
  new texts first: the previous checks looked for version strings that the new
  pages still carry in their version history, so they could no longer tell the
  releases apart. The re-pinned checks anchor on each page's version and date
  line and were seen to stop on the v0.5.69 and `968c6abd` texts. The
  known-positive ran first against production: told to expect 0.5.69, it
  stopped on exactly its four version checks.
- Trinity: no post-deploy Trinity run was made for v0.5.70, because the release
  changes policy text only; the four v0.5.69 runs below remain the most recent
  observations.
- Release and Registry: the maintainer published [GitHub Release v0.5.70](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.70)
  on December 4, 2026 at 10:04:17 UTC. Its tag resolves to the deployed merge
  `def3db58` itself, and the release event caused no build. The registry
  workflow (run 47312431399) ran from that commit and succeeded; Registry
  3.47.0 is active and marked latest (published 10:04:27 UTC), and 3.46.0 is no
  longer marked latest.

### v0.5.69 (December 1, 2026)

- [Public PR #409](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/409) was merged by the
  maintainer on 2026-12-01 at 18:13:56 UTC (02:13 on December 2 in Malaysia). The
  merge tree `471c8eed135e` is identical to the reviewed head's tree.
- Review: the CTO reviewed the first head `a1ba2814` and held it for two
  corrections: Z's Colorado guidance (SB 26-189, signed May 14, 2026, repeals and
  re-enacts the SB 24-205 provisions; developer documentation duties from January 1,
  2027) and the recovery and release wording (no claim that a retry often
  succeeds; four observed completions, not an eliminated failure mode). Both were
  corrected in `12799594`, each with a regression test that fails on the earlier
  head, and the CTO cleared that head before the merge (offline replay of the
  affected modules: 114 passed, no provider calls). Nine of nine hosted checks
  passed on the merged head.
- Build: Cloud Build `05790e2d-8923-43ca-b3d0-c4efe44952ab` started 6 s after the
  merge from the exact merge source (`COMMIT_SHA` bound) and succeeded; image
  `sha256:a1f6f1dd0155fe37c6d448dc09aad4a8e540e45b87c87e25259b87999e307851`.
  The serving revision `00526-krk` runs that digest at 100% traffic.
- Configuration: `00526-krk` carries the same 11 environment-variable names and
  values, secret references, resources, scale, concurrency and timeout as
  `00525-6sr`, compared in-process without printing values.
- Versioned smoke oracle, keyless legs (18:54–18:59 UTC): **38 pass / 0 stop /
  0 instrument** against production. The oracle was re-pinned for one contract
  change, the `_server_revision` field, whose value it checks is a service
  revision name; the previous oracle had stopped on exactly that field. Its
  known-positive ran first against production: told to expect 0.5.68, it stopped
  on exactly its four version checks. Containment, dark OAuth, the unavailable-
  tool denial contracts, the protocol eras and the reflection scan all passed.
- **Trinity, as observed: four anonymous runs** (18:20–18:31 UTC), one per input
  size (about 130, 250, 600 and 1,500 characters): three full (X real, Z real,
  CS real) and one partial on the largest input (X real,
  Z unavailable after a Groq rate limit, CS real). CS finished without truncation in all four, with
  13–64 hidden-reasoning tokens and 1,250–1,839 tokens of completion room left;
  the 123-character input that failed on v0.5.68 completed in full. Four runs
  are four observations; a run is not a reliability figure. The partial run's
  limit type is not known. Other callers were running long requests at the same
  time (per-minute contention), but Groq also lists a 200,000 tokens-per-day
  limit for this model across the organization, and our own pre- and post-deploy
  test runs that day (12 hosted Trinity runs, roughly 160,000–180,000 Groq
  tokens, estimated) had used much of it. The server log records only the error
  class, so it cannot tell the two apart.
- The GitHub Actions update #392 (`.github/` only) merged afterwards and caused
  no build.
- Release and Registry: the maintainer published [GitHub Release v0.5.69](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.69)
  on December 1, 2026 at 19:13:24 UTC. Its tag resolves to the deployed merge
  `bc700a58` itself, and the release event caused no build. The registry
  workflow (run 46723839008) ran from that commit and succeeded; Registry
  3.46.0 is active and marked latest (published 19:13:35 UTC), and 3.45.0 is no
  longer marked latest.

### v0.5.68 (November 5–9, 2026)

- [Public PR #399](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/399) was merged by the
  maintainer on 2026-11-05 at 09:14:01 UTC (17:14 in Malaysia). The merge tree
  `8ed95ee71b2b` is identical to the reviewed head's tree, the tree every
  hosted check at the exact head exercised.
- Review: the CTO's bounded exact-head review passed at `7059cde7`
  (independent credential-free replay: unit 1,704 passed / 2 skipped,
  registration 84, docs contract 315, security CI passed, plus 22 loopback
  transport checks and 7 transport tests). It found no blocking code issue and
  one nonblocking documentation correction, applied to the PR description
  before the merge and to `CHANGELOG.md` with this snapshot: the advisory count
  is a dated reading of three sources (17 records), not a complete inventory,
  and one pydantic advisory concerns a schema on the request path.
- Build: Cloud Build `5401b7a8-cb46-4b22-8074-38933b0e9ce8` started 7 s after
  the merge from the exact merge source (`COMMIT_SHA` bound), on Python
  3.12.12; its log lists the installed pins (authlib 1.9.4, joserfc 1.7.7,
  pydantic 2.14.2, pydantic-core 2.50.2, fastmcp 4.1.2, fastmcp-slim 4.1.2,
  mcp 2.2.0, mcp-types 2.2.0, starlette 1.8.0, fastapi 0.143.3, uvicorn 0.54.0,
  cryptography 50.0.2, httpx2 2.16.0). Image
  `sha256:44174c353bcfed93064d745a747058d40b4cdc051399d192c805b5ce32d44340`. It
  is the only build since the #396 build of November 1.
- Configuration: `00523-pwq` carries the same 11 environment-variable names,
  scale (at most 3 instances), concurrency (10) and timeout (600 s) as
  `00522-hnp`. **No authentication gate variable and no `FASTMCP_*` variable
  is set**, so credential issuance and MCP enforcement both sit at their code
  default, which is off.
- Hosted checks on the merge commit: 12 of 12 succeeded, including image
  dependency parity and the dependency audit, which had failed on `main` since
  late October while the old Authlib and joserfc pins were in place. GitHub
  closed all 18 Dependabot alerts at 09:15 UTC (nine advisories, each in both
  manifests); none is open.
- Versioned smoke oracle (09:19–09:29 UTC): **46 pass / 0 stop / 0 instrument**
  against production. Its known-positive ran first, also against production:
  told to expect 0.5.67, the same oracle stopped on exactly its four version
  checks. `/health` reports 0.5.68 with `protocol_version 2026-07-28`, Firestore
  connected, inference live and the catalogue current; the server card agrees;
  the eight contained account routes answer the maintenance `503`; OAuth
  discovery is served and the five endpoints are dark; the unavailable-tool
  denials, the protocol eras, the typed BYOK failure contract (invalid key →
  `BYOK_AUTH_FAILED` per stage, decision surface withheld) and a reflection
  scan over 42 response bodies all passed.
- **Trinity, as observed: one anonymous run — X real, Z real, CS real,
  outcome full,** 39.5 s; Z used 3,116 of its 4,096-token completion
  reservation and CS 3,578 of 3,757; no stage error and no failover attempt.
  One run is not a reliability figure; see the known limitation below.
- Advisories, read at 09:19 UTC in the upstream repositories, GitHub's advisory
  database and OSV: no record names Authlib 1.9.4, joserfc 1.7.7 or pydantic
  2.14.2, and OSV has no record for any of the 12 exact pins checked.
- A later Authlib record, read November 9, 2026, 15:26–15:31 UTC: the Authlib
  repository published GHSA-f7j6-p4qx-gq99 (high) on November 5 at 16:18 UTC,
  seven hours after this deployment. In Authlib 1.3.1 through 1.9.4, which
  includes the served 1.9.4, `authlib.jose` accepts an OpenSSH public key with
  a tab separator, or an OpenSSH certificate, as an HMAC secret; 1.9.5 fixes
  it. GitHub's advisory database and OSV did not list it yet. The application
  source imports no `authlib.jose` module; importing the production entry
  point with the served pins loads Authlib's OAuth 2.0 modules but nothing under
  `authlib.jose` (imports at request time were not measured); and the OAuth
  layer is deployed dark. This is a bounded reading, not proof that no path
  exists.
- Release and Registry: the maintainer published [GitHub Release v0.5.68](https://github.com/creator35lwb-web/VerifiMind-PEAS/releases/tag/v0.5.68)
  on November 6, 2026 at 04:49:08 UTC. Its tag `v0.5.68` resolves to the
  deployed merge `35ea615d` itself, and the release event caused no build. The
  registry workflow (run 42164731701) ran from that commit and succeeded;
  Registry 3.45.0 is active and marked latest (published 04:49:18 UTC), and
  its record matches the tagged `server.json` in name, title, description,
  version, repository, remotes and publisher metadata. 3.43.0 is no longer
  marked latest, and no 3.44.0 entry exists. Re-read on November 9: 3.45.0 is
  still active and marked latest, and the same seven fields still match.
- Ambient notice: on the maintainer's GO, the `SYSTEM_NOTICE` value that still
  announced v0.5.66 was replaced on November 9, 2026 at 15:15 UTC by the
  configuration-only revision `verifimind-mcp-server-00524-wvn`, on the same
  image digest as `00523-pwq`. The service references its image by the merge's
  tag, which was checked to resolve to that digest first. Environment-variable
  names and values, secret references, resources, scale, concurrency and
  timeout are identical; only `SYSTEM_NOTICE` differs. The new value drops the
  version number and changes nothing else. It was checked against the deployed
  sanitizer and availability check before it was applied; its delivery was
  verified in live tool responses, and the oracle, run afterwards without
  inference (15:17–15:21 UTC), returned 38 pass / 0 stop / 0 instrument. The
  previous value is recorded for rollback.

### v0.5.67 (October 27 to November 1, 2026)

This snapshot was not converted for v0.5.67; its record is in
[`CHANGELOG.md`](CHANGELOG.md). PR #385 (FastMCP 4.1.1 / Starlette 1.8.0 /
FastAPI 0.143.3 as one tested set) and PR #368 (completion diagnostics) merged
about a minute apart on October 27, followed the same day by #393 (FastMCP
4.1.2) and on November 1 by #396 (diagnostics containment). Each runtime merge
built and deployed once (`00519-4c2` to `00522-hnp` in the table below). The
versioned oracle passed 48/0/0, 46/0/0 and 48/0/0 after the #368, #393 and #396
deployments, each after a known-positive, and the three anonymous Trinity runs
were partial (CS rate-limited), full, and partial (CS truncated at its
completion reservation). No GitHub Release or Registry publication was made for
v0.5.67; the v0.5.68 Release covers both versions.

## Deployments since the previous snapshot (August 26, 2026)

| Date (UTC) | Serving revision | Source | Change |
|---|---|---|---|
| 2026-09-01 | `00504-c8d` | configuration only, same image | One malformed, unused secret-backed variable removed. No code, routing or version change |
| 2026-09-17 | `00505-cvt` | [PR #354](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/354) → `3727662a` | Maintenance mode for legacy account features: registration and UUID-linked account routes answer a fixed maintenance response |
| 2026-09-17 | `00506-7n8` | [PR #355](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/355) → `32881961` | Test-only change; maintenance behaviour re-verified at runtime |
| 2026-09-20 | `00507-bzj` | [PR #356](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/356) → `4e357fec` | OpenAI BYOK catalogue re-verified live; verification date advanced under the 90-day currency contract |
| 2026-09-21 | `00508-dj8` | [PR #346](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/346) → `07b422f1` | **v0.5.63** — authentication foundation, dark |
| 2026-09-22 | `00509-m7g` | [PR #357](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/357) → `a8e8f541` | uvicorn `0.52.4 → 0.53.0` (both manifests); Cloud Build `c4ff91e5-7d69-4b85-a158-b08a0f4ae6d5`; the image's installed pin confirmed in the build log; v0.5.63 unchanged. Read-back: `/health` 0.5.63, all eight legacy account routes still answer the maintenance `503`, both OAuth discovery documents `200`, all five OAuth endpoints `503` (dark), anonymous MCP `initialize` `200` with no session header, policies unchanged. No Trinity smoke was run for this server-framework change |
| 2026-09-22 | `00510-8h9` | [PR #349](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/349) → `b5baa879` | pydantic `2.13.4 → 2.13.5` (both manifests); Cloud Build `aaa84c2b-6482-4ff0-b44e-3952a0eef5aa`; installed pins confirmed in the build log. The PR had been opened against a 26 August base and was merged without a rebase, so its checks predated v0.5.63; the gap was closed after deploy by running the full unit suite on the exact deployed tree with pydantic 2.13.5 (1,648 passed, 4 skipped, 0 failed). Read-back identical to `00509-m7g`: containment `503` on all eight routes, OAuth dark, anonymous MCP unchanged, `/health` 0.5.63. No Trinity smoke |
| 2026-09-23 | `00511-kf7` | [PR #364](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/364) → `7687325d` | BYOK catalogue currency: Gemini, Mistral and Anthropic model lists re-verified live on September 23 (listing calls only); `mistral-large-latest` retired because it no longer exists at the provider; hosted routing unchanged; Cloud Build `2cfb12fc-5b7e-4cf3-a364-e76b8a4326e2`. Read-back identical to `00510-8h9`; `/health` catalogue `current`. No Trinity smoke |
| 2026-09-23 | `00512-hgk` | configuration only, same image as `00511-kf7` | Ambient service notice refreshed. The previous notice predated the account-feature maintenance and had been suppressed by the server's own consistency check since September 17, so tool responses carried no notice; the new notice states the current tool availability, the announced October 20, 2026 account requirement, and that account features are in maintenance. Delivery confirmed in a live tool response |
| 2026-09-24 | `00513-klm` | [PR #362](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/362) → `2685d4c7` | **v0.5.64** — FastMCP `3.4.7 → 4.0.5` and MCP SDK `1.28.1 → 2.2.0` as one tested set (both manifests); protocol era `2026-07-28` served sessionless; Cloud Build `50896a37-f06e-484a-beb8-6647435f0eb6`; installed pins in the image: fastmcp 4.0.5, mcp 2.2.0, mcp-types 2.2.0, httpx2 2.13.1, starlette 1.6.0, uvicorn 0.53.0, pydantic 2.13.5 (Python 3.12.12). Post-deploy Trinity smoke recorded as observed — see the release verification |
| 2026-09-24 | `00514-dnc` | configuration only, same image as `00513-klm` | Ambient service notice refreshed for v0.5.64 (it carried the advance notice of the October 20 date, since superseded by v0.5.65) |
| 2026-10-15 | `00515-q9f` | [PR #377](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/377) → `ba9b20a6` | **v0.5.65** — Privacy Policy v2.7 / Terms v2.6: the fixed October 20, 2026 registration date is replaced by a standing promise of at least 14 days' notice on the policy pages; policy text and release identity only, no behaviour change; Cloud Build `da4c87ec-d836-452b-a312-6c64178cb389` |
| 2026-10-15 | `00516-48g` | configuration only, same image as `00515-q9f` | Ambient service notice refreshed on the maintainer's GO: the previous value (set for v0.5.64 on September 24) still announced the withdrawn October 20 date on every tool response; the new value states the standing notice promise. Delivery verified on both protocol paths; rollback value captured |
| 2026-10-18 | `00517-l2d` | [PR #382](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/382) → `2903bb8d` | **v0.5.66** — runtime currency: fastmcp `4.0.5 → 4.0.10`, starlette `1.6.0 → 1.7.0`, fastapi `0.141.1 → 0.142.2`, uvicorn[standard] `0.53.0 → 0.54.0`, cryptography `50.0.1 → 50.0.2` as one tested set (both manifests; `mcp` stays 2.2.0); Cloud Build `019112d5-b6b8-4497-a136-3276df9038f9`; installed pins confirmed in the build log; third-party notice re-bound to the cryptography 50.0.2 artifacts |
| 2026-10-18 | `00518-pkp` | configuration only, same image as `00517-l2d` | Ambient service notice refreshed for v0.5.66 (the previous value still announced v0.5.65 on a 0.5.66 server; the single change is the version) |
| 2026-10-27 | `00519-4c2` | [PR #385](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/385) → `1109bb61` | **v0.5.67** — runtime currency II: fastmcp `4.0.10 → 4.1.1`, starlette `1.7.0 → 1.8.0`, fastapi `0.142.2 → 0.143.3` as one tested set (both manifests; `mcp` stays 2.2.0); Cloud Build `8d935f95-cbde-4552-9298-a98e4f890e81`; replaced within minutes by `00520-v5b` |
| 2026-10-27 | `00520-v5b` | [PR #368](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/368) → `798f0c4e` | Completion diagnostics envelope (observability only); Cloud Build `15a851f5-ce4d-45b5-85c8-6da20f7310a9`; oracle 48/0/0, one Trinity run partial (CS rate-limited) |
| 2026-10-27 | `00521-47n` | [PR #393](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/393) → `19120178` | fastmcp `4.1.1 → 4.1.2` (both manifests), fixing two FastMCP advisories; Cloud Build `c1f30520-68e1-4e25-b2c1-93b8a0e60774`; oracle 46/0/0, one Trinity run full |
| 2026-11-01 | `00522-hnp` | [PR #396](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/396) → `a73ed068` | Diagnostics containment (the first #368 hardening item); Cloud Build `1cc6200c-bbc5-4b71-bb1e-87494b38f7d4`; oracle 48/0/0, one Trinity run partial (CS truncated) |
| 2026-11-05 | `00523-pwq` | [PR #399](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/399) → `35ea615d` | **v0.5.68** — security currency: Authlib `1.8.0 → 1.9.4`, joserfc `1.7.5 → 1.7.7`, pydantic `2.13.5 → 2.14.2` as one tested set (both manifests); Cerebras and Groq BYOK catalogues re-verified; Cloud Build `5401b7a8-cb46-4b22-8074-38933b0e9ce8`; oracle 46/0/0, one Trinity run full |
| 2026-11-09 | `00524-wvn` | configuration only, same image as `00523-pwq` | Ambient service notice refreshed on the maintainer's GO: the previous value (set for v0.5.66 on October 18) still announced v0.5.66 on a 0.5.68 server; the new value drops the version number and changes nothing else. Delivery verified in live tool responses; oracle 38/0/0 without inference; rollback value captured |
| 2026-12-01 | `00525-6sr` | [PR #406](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/406) → `1b4b72a9` | Founder summary on incomplete Trinity runs reads "Score unavailable" instead of the internal 4.0 cap; version unchanged (0.5.68); Cloud Build `b16fdf67-a01b-4895-a6fd-ad866f302f3f`; configuration identical to `00524-wvn`. Verified read-only (build, revision, traffic, health); no Trinity run |
| 2026-12-01 | `00526-krk` | [PR #409](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/409) → `bc700a58` | **v0.5.69** — first-use readiness: hosted CS reasoning effort low, plain retry guidance, revision identity, honest tool descriptions, Z prompt corrections; dependencies unchanged; Cloud Build `05790e2d-8923-43ca-b3d0-c4efe44952ab`; configuration identical to `00525-6sr`; oracle 38/0/0 (keyless legs); four Trinity runs, three full and one partial (Z rate-limited) |
| 2026-12-04 | `00527-6md` | [PR #412](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/412) → `def3db58` | **v0.5.70** — provider data-use notice: Privacy Policy v2.8 and Terms v2.7 (Section 7 and its Malay mirror describe the hosted providers' data use; BYOK applies stage by stage); policy text only; dependencies unchanged; Cloud Build `e5ba5302-2f9d-4dc8-97c5-b964daf19935`; configuration identical to `00526-krk`; served policy pages byte-identical to the merged tree; oracle 45/0/0 (keyless legs); no Trinity run |
| 2026-12-11 | `00528-8t6` | [PR #419](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/419) → `f6e60d83` | **v0.5.71** — dependency currency: Authlib `1.9.4 → 1.9.11`, fastmcp `4.1.2 → 4.2.8` with MCP SDK `2.2.0 → 2.3.0`, fastapi `0.143.3 → 0.165.1` and pydantic `2.14.2 → 2.14.4` as one tested set (both manifests), replacing Dependabot PRs #414–#418; Cloud Build `1724e66f-3a66-4df9-8d64-061c1d6d26b8`; configuration identical to `00527-6md`; oracle 45/0/0 (keyless legs); no Trinity run |
| 2026-12-17 | `00529-csx` | [PR #421](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/421) → `84e9d6d3` | **v0.5.72** — BYOK catalogue refresh: five retiring or redirected model names leave the advisory BYOK model list; Gemini, OpenAI, Anthropic, Mistral and Cerebras re-verified; no routing, default-model or dependency change; Cloud Build `21a0772d-8623-4fad-adea-25437d092573`; configuration identical to `00528-8t6`; oracle 45/0/0 (keyless legs); no Trinity run |
| 2026-12-18 | `00530-hl8` | [PR #429](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/429) → `eb2a583f` | **v0.5.73** — HTTPS redirect fix: `/mcp` redirects to the relative path `/mcp/`, so clients without the final slash stay on HTTPS; `/health` advertises `/mcp/`; no authentication, routing, model or dependency change; Cloud Build `92e71a95-36d1-42be-b2bb-1a0222cd82e1`; configuration identical to `00529-csx`; oracle 45/0/0 (keyless legs); no Trinity run |
| 2026-12-22 | `00531-rgm` | [PR #433](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/433) → `b22c89c2` | Research pages corrected: another team's 35.9% result is no longer credited to MACP, and outside papers are no longer presented as proof; version unchanged (0.5.73); Cloud Build `ab6eec03-7883-454e-9d8d-82633036c7d3`; configuration identical to `00530-hl8`; live pages and feeds match the merged code; oracle 45/0/0 (keyless legs); no Trinity run |
| 2026-12-24 | `00532-28h` | [PR #436](https://github.com/creator35lwb-web/VerifiMind-PEAS/pull/436) → `382b8572` | Cowork analysis withdrawn: the April 2026 page listed AI models as confirmed that we had not tested; the original stays readable in an archive; version unchanged (0.5.73); Cloud Build `fa97d231-af86-4227-a845-8efdac061c49`; configuration identical to `00531-rgm`; live pages and feeds match the merged code; oracle 45/0/0 (keyless legs); no Trinity run |

Each build ran from the exact `main` commit shown; `00504-c8d` was a
configuration-only revision on the existing image. The application version
stayed at 0.5.62 until `00508-dj8`, was 0.5.63 from `00508-dj8` through `00512-hgk`, was 0.5.64 from `00513-klm` through `00514-dnc`, was 0.5.65 from `00515-q9f` through `00516-48g`, was 0.5.66 from `00517-l2d` through `00518-pkp` (a configuration-only revision on the same image), was 0.5.67 from `00519-4c2` through `00522-hnp`, was 0.5.68 from `00523-pwq` through `00525-6sr` (`00524-wvn` is a configuration-only revision on the same image; `00525-6sr` carries PR #406 under the same version), was 0.5.69 on `00526-krk`, was 0.5.70 on `00527-6md`, was 0.5.71 on `00528-8t6`, was 0.5.72 on `00529-csx`, and is 0.5.73 from `00530-hl8` on (`00531-rgm` carries PR #433 and `00532-28h` carries PR #436 under the same version). PR #348
(`codeql-action` pins, `.github/` only) merged the same day and correctly
caused no build. Since v0.5.66 the docs-only merges #383, #384, #394, #395, #397, #400, #405, #407,
#408, #410, #411, #413, #420 and #428, the GitHub Actions updates #376 and #392 and the v0.5.68,
v0.5.69, v0.5.70, v0.5.71, v0.5.72 and v0.5.73 Release tags also caused no build.

## Availability

The five temporarily unavailable tools are:

- `coordination_handoff_create`
- `coordination_handoff_read`
- `coordination_team_status`
- `register_custom_template`
- `import_template_from_url`

The three coordination tools return `COORDINATION_TEMPORARILY_DISABLED`; the two
custom-template mutation tools return `CUSTOM_TEMPLATE_TEMPORARILY_DISABLED`.
Built-in template reads and all four validation tools remain available. This is
not a paywall: see the [free-tools pledge](README.md#free-tools-pledge).

Registration and UUID-linked account features — registration, account status,
the personal dashboard, feedback submission and the self-service opt-out — are
temporarily unavailable during security maintenance. The affected routes answer a fixed
`503` that reads and changes no account data; the registration page says so
in plain words. **You do not need an account to use VerifiMind today:** every
active tool works anonymously at the standard rate limit. For an urgent access,
correction or deletion request, use the private channel on the
[opt-out page](https://verifimind.ysenseai.org/optout).

## Announced change: registration for the execution tools

Terms v2.6 and Privacy v2.7 (effective October 15, 2026) replaced the fixed
**October 20, 2026** date that the previous revisions announced, and Terms v2.7
and Privacy v2.8 (December 4, 2026) keep the same promise. The standing
promise is: the four execution tools (`consult_agent_x`, `consult_agent_z`,
`consult_agent_cs`, `run_full_trinity`) will require an authenticated session
tied to a free registered account from a date that will be announced on the
policy pages at least 14 days in advance, and not before. Tool discovery, the
template-read tools and every web page stay open without registration, and the
tools remain free.

As of this snapshot **no date has been announced and nothing enforces that
requirement**: both gates are off, and anonymous execution works. Announcing a
date is itself a policy revision with at least 14 days' notice, and turning
enforcement on is a separate release decision; this file will record both when
they happen.

## Known limitations and follow-up

- **Hosted Trinity runs do not reliably complete in full.** The hosted Z and
  CS stages share one Groq model and therefore one per-minute token admission
  budget. CS receives an effective completion reservation of roughly 3.6–3.9k
  tokens against a configured 8,192, so whether a run finishes depends on how
  long that answer happens to be. When it does not fit, the run is reported as
  degraded or partial, the recommendation is capped and human review is
  required — it is never silently mocked. In our own post-deploy smokes since
  September this has been frequent, not rare: neither v0.5.63 smoke run completed
  in full, and the v0.5.64 pre-merge smoke saw CS fail on Groq on the same tree
  and on the previous framework; the single v0.5.64 post-deploy run completed
  with CS at 86% of its reservation; the single v0.5.66 post-deploy run did
  not complete (CS truncated at a 3,775-token reservation) while the pre-merge
  run on the identical tree did. Of the four post-deploy runs since v0.5.67,
  two completed in full (after #393 and after v0.5.68) and two did not (CS
  rate-limited after #368, CS truncated at a 3,772-token reservation after
  #396). The completion retry added in v0.5.60 covers provider rate-limit
  rejections that state a wait; a truncated or structurally incomplete answer
  is deliberately not retried, because a blind re-run inside the same
  reservation has no provider-guaranteed payoff. A structural fix — separate
  provider lanes for Z and CS, or a shorter CS output contract — has not
  been made and is not part of any release through v0.5.68. v0.5.69 lowers the
  hosted CS stage's hidden reasoning, which is what consumed most of its
  reservation: in four post-deploy runs CS finished every time with 1,250–1,839
  tokens to spare. It does not separate the Z and CS budgets, and on the largest
  of those four inputs Z was rate-limited while other callers were active. Four
  runs are not a reliability figure. v0.5.70 changed policy text only,
  v0.5.71 pinned dependencies only, v0.5.72 the BYOK model list only and v0.5.73
  the `/mcp` redirect only; none of them changes this limitation. BYOK callers can avoid the
  shared budget by routing the two stages to different providers
  (`z_provider` / `cs_provider`).
- The OAuth 2.1 surfaces have not been through an isolated staging run, and in
  production they have so far been exercised only by our own probes. While
  issuance is dark, an MCP client that reads the discovery documents
  proactively will find an authorization server whose endpoints answer `503`.
  Anonymous connection is verified with a Claude Code client; it has not been
  verified with every OAuth-capable client. If yours fails to connect, please
  [open an issue](https://github.com/creator35lwb-web/VerifiMind-PEAS/issues).
- Coordination and custom-template mutation remain contained, not restored.
- The completion-diagnostics envelope added in v0.5.67 (#368) has two open
  hardening items: after a retry it can report an earlier attempt's snapshot
  as the final one, and a received but empty or inconsistent provider
  response can be reported as no response, or with an inconsistent reasoning
  share. The envelope is designed as observability only.
- Runtime cross-provider failover remains disabled. The hosted routing shown
  above is construction-time routing, not request-time failover.
- No "vulnerability clean" claim is made for this release. The dependency audit
  is a strict, fail-closed `pip-audit` of the deployment project and passed on
  the v0.5.68 merge commit. Advisory databases lag the upstream projects: on
  November 5, 2026, eight of the seventeen records that named the old pins
  were still only in the upstream repositories, so a passing audit is a dated
  reading, not an inventory. `mistralai` is still declared as a range
  (`>=1.0.0`), so that package is audited at whatever version resolves on the
  day.
- `safe_diagnostic_value` is a character-bounding helper, not a general secret
  redactor; renaming/documentation remains follow-up work.
- Qualified-counsel review and any retrospective incident-notification decision
  remain parallel human/legal work. Software verification does not close them.

## Public endpoints

- MCP: `https://verifimind.ysenseai.org/mcp/`
- Health: `https://verifimind.ysenseai.org/health`
- Discovery: `https://verifimind.ysenseai.org/.well-known/mcp-config`
- Setup: `https://verifimind.ysenseai.org/setup`
- Register: `https://verifimind.ysenseai.org/register` (maintenance notice)
- Terms: `https://verifimind.ysenseai.org/terms`
- Privacy: `https://verifimind.ysenseai.org/privacy`
- OAuth discovery (dark): `https://verifimind.ysenseai.org/.well-known/oauth-authorization-server`
  and `https://verifimind.ysenseai.org/.well-known/oauth-protected-resource`
- Public statements: `https://github.com/creator35lwb-web/VerifiMind-PEAS/wiki/Public-Statements`

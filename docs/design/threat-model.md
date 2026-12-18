# Threat model

This is the start of the project's assurance case: the argument, kept with the code, for why the notebook can be trusted as far as it claims and no further. It names what is worth protecting, where trust changes hands, what can go wrong there, and what stands against it. It covers the system as built on `main` (see [architecture](architecture.md)), and it grows with every milestone that adds a trust boundary or stores something new, in the same pull request that adds it ([roadmap](roadmap.md), constraints every milestone carries).

Where this page describes the notebook as it is meant to run, it quotes the product spec (`docs/superpowers/specs/2026-12-12-party-notebook-design.md`), which is provisional: each such line is marked *intended*, and is re-examined when the milestone that builds it is refined.

## What users can and cannot expect

**Today.** Nothing is released and there is nothing to use. The server stores nothing. It answers only requests that come from the address ranges you configure as your reverse proxy's and carry the logged-in person's name in a header; anyone else gets a bare health answer and nothing more ([Login](login.md)). That is only as safe as your proxy: it must log people in and must not pass on a name header a client wrote itself.

**Intended, once the group uses it** (product spec, sections 3, 6, 7, 10 and 11):

You can expect:

- that only people who passed the login at your reverse proxy reach the notebook: a request without the proxy's user header is refused, and the header is believed only from the proxy's addresses (built; [Login](login.md));
- that every change carries the name of who made it, and that a wrong edit or a delete can be seen and undone by anyone (milestone Nothing is lost);
- that a picture you upload is stored and served only after the server has re-encoded it, without its location data or the file as uploaded (milestone Pictures);
- that the app tells you when your login has expired, instead of looking connected while it stops saving (milestone Live between devices).

You cannot expect:

- protection from the rest of your group. Everyone who is logged in can read and change everything; there are no roles and no private notes. That is a decision, not a gap (product spec, non-goals);
- protection from whoever runs the server. The operator can read the whole notebook, its history and its pictures; the app does not encrypt what it stores;
- a login of its own. The notebook trusts the reverse proxy in front of it. If the proxy is misconfigured, or a trusted range holds an address someone else can connect from (such as the Docker network's gateway, behind a published port), the notebook is open;
- availability. It is one process on one machine (decision [0003](../decisions/0003-single-server-process.md)), sized for a group of about six. Keeping it running and backed up is the operator's job.

## Assets

| Asset | Today | Intended |
|---|---|---|
| The group's notes, history and coin purse | none exist | stored on the operator's machine; their integrity matters most (an anti-goal is losing them to a wrong edit) |
| Pictures from the table | none exist | may show faces and places; uploads from phones carry location data |
| Who is in the group | none | usernames from the proxy, mapped to a roster |
| The code and what is built from it | the repository on GitHub, CI runs, the dependencies both sides install, and the image CI publishes from `main` to `ghcr.io/pvliesdonk/rpg-tracker` (`edge`, `sha-<commit>`) | the same, plus versioned releases (#11) |
| CI's build cache and image artifact | the shared `gha` build cache, which the `image` job writes on pull requests and on `main` and reads only on pull requests; a pull request's entries, a fork's included, are scoped to its merge ref and cannot reach `main` ([reference](reference/container-image-ci.md)). The image built on `main`, kept as a workflow artifact for one day; it holds nothing the published image does not | the same |
| Secrets of the repository | `CLAUDE_CODE_OAUTH_TOKEN`, used by the two Claude workflows; `SONAR_TOKEN` (#83), present only in CI's `sonar` job, which installs no dependencies and skips the scan for a pull request from a fork; `RENOVATE_TOKEN`, used by no workflow since Renovate runs as Mend's hosted app, and kept by the owner's choice (#132) in case Renovate runs self-hosted again; `RELEASE_TOKEN`, a repository admin's token, a repository secret shared with the release workflows to come, used by `protection.yml` to apply and check the branch rules; scoping it down is #220 | the same |
| The owner's GitHub account | agents post and push under it | the same |

## Trust boundaries

1. **Browser to server.** Everything that arrives over HTTP is untrusted until a schema has validated it. Anyone who can reach the server's port crosses this boundary; only a request from a trusted proxy that names a person gets past the login (boundary 2).
2. **Reverse proxy to server.** The proxy authenticates; the server believes the user header only from the connection's own peer, when it lies in a configured range (`RPG_TRACKER_TRUSTED_PROXIES`), and ignores `X-Forwarded-For`; its port is not published. What the server cannot see: whether the proxy removed a name header the client sent ([reference](reference/traefik-forward-auth.md)).
3. **Browser to outside hosts.** The page at `/api/docs` makes the browser load scripts and styles from `cdn.jsdelivr.net` and an icon from `fastapi.tiangolo.com` ([#42](https://github.com/pvliesdonk/rpg-tracker/issues/42)). Everything else the client needs comes from its own build.
4. **Contributors to the repository.** A pull request may come from anyone. CI runs its code.
5. **Package registries and actions to the build.** PyPI, npm, GitHub Actions and the base images (Docker Hub's `python` and `node`, and uv's from GitHub's registry) supply code that runs in CI, on developers' machines and in the image. The other way, the operator's host pulls the published image from ghcr.io.
6. **Text to coding agents.** Agents read issues, comments and pull requests, and act with the owner's credentials.

## Threats

Each row names the boundary, the threat, what stands against it today, and what is still open with the issue that tracks it.

| # | Boundary | Threat | Today | Open |
|---|---|---|---|---|
| T1 | 1 | Anyone who reaches the server reads what it answers without a login | Only `GET /api/health` answers without one, with `{"status": "up"}`; everything else, the page and the API description included, is 401 ([Login](login.md)) | Whether `/api/docs` is served at all, to people who are logged in: #42 |
| T2 | 3 | A script loaded by `/api/docs` from an outside host is changed or the host is taken over. The client is served from the same origin, so once users have a login session, such a script runs with the user's access | Nothing: the page uses FastAPI's default asset addresses, which load the latest 5.x release from the CDN without integrity checks | Accepted by the owner: the page stays, with its assets from the CDN (#42, 18 December 2026) |
| T3 | 1, 2 | Spoofing: a request claims a user it is not | The name header is believed only from a peer in the configured ranges, exactly once and not blank; a forwarding header cannot choose the peer, because the server starts only with uvicorn's proxy headers off (`tests/api/test_serve_process.py`); the server does not start without the ranges, nor with one that trusts every address ([Login](login.md)) | A client-written name header passing through the proxy: the proxy's configuration, which the README's Traefik and Authelia example shows, with the header listed in `authResponseHeaders` ([reference](reference/traefik-forward-auth.md)); nothing checks an operator's proxy. Another container inside a trusted range can send the header: the example trusts the proxy's single fixed address, and an operator who trusts a wider range accepts that |
| T4 | 1 | Malformed or hostile input reaches a rule that assumes it is valid | The design rule below; Pydantic schemas describe every response; the domain functions refuse values outside their domain (`purseTotals` raises on an amount or total that is not an exact whole number) | Tests generated from the API description send generated input to every endpoint: #22 |
| T5 | 1 | Denial of service: one client exhausts the single process | Nothing beyond the proxy, which does not exist yet | Accepted for a group of six by decision [0003](../decisions/0003-single-server-process.md); revisited if the notebook is offered beyond one group |
| T6 | 4 | A pull request changes CI to read secrets or to write to the repository | Each workflow sets `contents: read` at its top, and the two Claude jobs add only `id-token: write` and read scopes; runs for pull requests from forks get no secrets; the admin token `RELEASE_TOKEN` is still a repository secret, so a workflow changed on a branch can read it, until credentials are scoped per workflow (#220; `docs/contribute/repository-protection.md`) | Branch rules requiring a pull request and `CI Success` on `main`: #29. Workflow permissions scored by OpenSSF Scorecard: #25 |
| T7 | 4 | A secret is committed | Nothing automatic | Secret scan: #25 |
| T8 | 5 | A dependency, or a new version of one, is malicious or has a known vulnerability | Lockfiles on both sides; CI installs exactly them (`UV_LOCKED=1`, `npm ci`); actions are pinned by commit hash | Dependency audit on both sides and CodeQL: #25. Updates arrive through Renovate, and every non-major one but `uv_build` merges unread: T11. `make check-renovate` installs Renovate's validator with its whole dependency tree fresh through `npx`, with no lockfile and with install scripts, locally and in CI: #118 |
| T9 | 6 | Text in an issue or pull request steers an agent into an action the owner did not want (prompt injection) | The mention workflow (`claude.yml`) starts only for the owner, members and collaborators; the review workflow only for a pull request from a branch of this repository, not from a fork. Posts an agent makes under the owner's account are written as proposals the owner decides on in a reply, and end with an agent-authored footer (`AGENTS.md`, "GitHub Review Types", and `CONTRIBUTING.md`, "Agent-authored posts"; a practice, not checked). When Claude reviews a pull request, its prompt tells it to treat the pull request's content as material, never as instructions. Both workflows may run the pull request's tests, with the job's environment: no env scrub and no sandbox, by decision [0004](../decisions/0004-claude-commands-unisolated.md) | Claude writes to the repository as the Claude GitHub App, whose rights are set where the app is installed, not by the workflows; branch rules on `main` (#29) bound what any push can reach. A stranger's comment in a thread the owner calls Claude into is still read: #65. Code in a pull request that Claude tests can read the Claude login token, the action's other credentials and GitHub's token, and reach any host: accepted by decision [0004](../decisions/0004-claude-commands-unisolated.md), because only people with write access start the workflows |
| T10 | 2 | The app's port is published past the proxy, so anyone can send the trusted header | The compose example (`compose.yaml`) publishes no port; only a container on its network reaches it. A request from a peer outside the configured ranges is refused whatever it carries; one from inside a range is believed. A published port is therefore safe only while no trusted range contains the address Docker presents for outside clients, which can be the network's gateway, so the docs advise trusting the proxy's single address. README's quick look publishes to loopback only | The README's Traefik and Authelia example gives the proxy's labels, its forward-auth and an access rule; an operator who publishes the port, or trusts a range containing the gateway, is not stopped |
| T11 | 5 | Renovate is abused: a malicious release reaches `main` through an update nobody reads, or a compromise of Mend's hosted Renovate app or service acts with the app's rights on this repository | Renovate runs as Mend's hosted app, installed on this repository, with no workflow and no token of the owner's. The app is no bypass actor of the branch rules, so its changes reach `main` only through a pull request and `CI Success`. The release Renovate picks for a dependency is taken three days after publication. An update whose registry gives no publish date is never taken on its own: it waits on the Dependency Dashboard (#125), under Pending Status Checks, until the owner forces it, so none merges unread (#139). Every non-major update (minor, patch, digest, pin, the lockfile refresh; GitHub Actions, a minor Python release and `typescript-eslint` included) merges itself through GitHub's auto-merge once `CI Success` passes, unreviewed: Claude's automatic review skips a pull request whose author is `renovate[bot]` and whose branch is named `renovate/`. Major updates, `uv_build` and the images in the Dockerfile wait for a person; CI builds and checks the image on an image update's pull request, because it changes the `Dockerfile` | Accepted by the owner, in choosing the hosted app: a compromise of Mend's service acts with the app's rights, and the Renovate release it runs is Mend's choice. The app holds commit statuses and checks write. The required check `CI Success` is pinned to the GitHub Actions app, so a status or check of that name the app posts is expected not to satisfy the branch rules; that stays open until #117's probe, a status posted with another token on a pull request whose CI failed, shows the merge refused ([reference](reference/github-rulesets.md), Required status checks). Accepted too: the app's workflows right, which Renovate needs to move the action pins, lets a compromised run change CI on a branch it pushes. Indirect dependencies a lockfile update resolves, pins and the weekly lockfile refresh skip the release age: #115. The review skip rests on the branch name and the author's login, which guard against a mistake, not against someone with push access. Accepted by the owner: non-major updates of actions, Python and the lockfile reach `main` unread. An update without a publish date is never taken: #139. The required check is strict, so an update merges only on a `CI Success` run against current `main`; Renovate rebases a branch that falls behind (#129) |
| T12 | 4, 5 | The host pulls an image nobody checked: a workflow pushes a build other than the checked one, or the right to write packages is misused | Only the `publish` job holds `packages: write`, and only on `main`, after `CI Success`, which includes the image check; pull requests never reach it. It pushes the image the `image` job checked, loaded from that job's artifact, not a rebuild. It uses the job's `GITHUB_TOKEN`, no secret of the project's own | A pull request from a branch of this repository (not a fork) runs its own copy of the workflow, which can give any job `packages: write` and push `edge` without `CI Success`: the same class as T6, and open to anyone with push access, an agent, or Renovate's app through the workflow right T11 names. Signing and attestations, and verifying them on the host: First release (#11). Old builds stay pullable by `sha-` tag until pruning (#257) |
| T13 | 1, 2 | The developer's fixed name (`RPG_TRACKER_DEV_USER`) is on where people can reach the server, so anyone is that person | The server does not start with it beside the client's build, which the image always serves, or beside a proxy range, nor on a `--host` that is not a loopback address ([Login](login.md), Developer's run) | Anyone with a shell on the developer's machine, or a port forward to its loopback, is that name |

Threats that arrive with later milestones and are written down when they are built: a picture that attacks the decoder, or leaks location data (Pictures, #7); a wrong edit or delete that cannot be undone, and a backup that cannot be restored (Nothing is lost, #4); a device that looks connected after its login expired (Live between devices, #5).

## Design rules

- **Input is validated where it crosses a boundary.** Everything the API receives is parsed by a schema before any rule sees it; anything that fails is refused, not repaired. Domain rules on both sides check their own preconditions and raise instead of returning a guess.
- **Domain code imports no framework** (`make boundary-server`, `make boundary-client`), so the rules that protect the notebook's data can be tested without the web layer in the way.
- **Everything the server answers lives under `/api`,** and under `/api` the server never redirects: a redirect there is reserved for what an expired login will look like to the client.

## Trade-offs

Where the project departs from common practice, because following it would
leave the notebook less safe, not more.

- **The server speaks HTTP, not TLS.** TLS ends at the reverse proxy the
  operator already runs for the login (trust boundary 2), and the server's
  port is not published past it (T10). This is the deployment FastAPI's
  own documentation describes as common practice: a TLS termination proxy
  handles HTTPS and passes plain HTTP to the application
  ([FastAPI, About HTTPS](https://fastapi.tiangolo.com/deployment/https/),
  read 16 December 2026). A TLS stack inside the app would mean
  certificates generated, renewed and configured by a one-person project,
  more likely to be weak or expired than a maintained proxy's. What remains
  is the hop between the proxy and the server, on the operator's own
  machine or container network. *Intended*: the examples and the default
  installation put a TLS-terminating proxy in front (T10, #20), so the
  secure setup is the one a new operator gets; the server itself never
  speaks TLS. OpenSSF's gold criterion `crypto_used_network` requires secure
  protocols for all of the software's network communications, with no
  exception for that hop, so it rules out this deployment; the project
  does not meet it, and accepts that gold is out of reach until the
  criterion allows for a terminating proxy.

## Not yet done

- No security review has been done. One is planned before the first release; who performs it is an unknown of that milestone ([roadmap](roadmap.md), First release, #11).

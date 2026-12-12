# mycoder installation contract for agents

Use this contract when an automation agent installs mycoder for a user. The agent
must not infer release URLs, expose secrets, publish artifacts, reset existing
configuration, or initialize a repository the user did not select.

## Required inputs

- Target operating system: macOS/Linux or Windows.
- Absolute path of the target Git repository.
- A local MyCoder checkout or access to the GitHub repository, Python 3.12 and uv.
- Provider choice and credentials supplied directly by the user.
- Whether a real billed first Turn is allowed. Default to no without explicit
  authorization.
- Whether a message channel is in scope. Default to no.

The current release does not bundle an external Memory implementation. Use
`--skip-memory`; do not guess an unpublished repository, package, or download
address from adapter names in the source tree.

## Installation

Use the selected checkout, or clone the repository into an agreed source directory. Run the remaining commands from the source root.

```bash
git clone https://github.com/apricity093/mycoder.git
cd mycoder
uv sync --frozen --extra dev --dev
uv run --frozen --extra dev mycoder --version
```

When the user wants the native TUI, install frontend dependencies with Node.js 22 and npm.

```bash
npm ci
npm ci --prefix ui-tui
npm run build --prefix ui-tui
```

Activate the environment with `source .venv/bin/activate` on Linux or macOS, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Preserve that environment when switching to the target repository.

The optional wheel installers default to Gitee Releases. Use them only for an intended release installation with a known source. Keep `mycoder_GITEE_TOKEN` and signed `mycoder_WHEEL_URL` values private.

## User-owned configuration boundary

Change into the exact target repository before onboarding:

```bash
cd <absolute-target-repository>
mycoder onboard --skip-memory --skip-test
```

The interactive wizard is the preferred secret-entry path. Pause while the
user enters Provider credentials.

Only use `--non-interactive --api-key ...` when the user explicitly authorizes
non-interactive secret handling. Shell arguments can be visible to local
process inspection and history tooling.

Do not add `--reset` automatically. Existing Provider, channel, Sandbox, and
workspace choices belong to the user.

## Verification

Run read-only checks from the target repository:

```bash
mycoder --version
mycoder plugins
mycoder channels list
mycoder doctor --json
```

Acceptance requires:

- The `mycoder` executable resolves to the selected environment.
- `mycoder --version` returns the installed version.
- `mycoder doctor --json` is valid JSON.
- Memory is explicitly disabled rather than pointed at an unavailable backend.
- No credential value appears in captured output.

If the user authorizes a billed live check, run one of these commands:

```bash
mycoder doctor --probe
mycoder run -m "Reply with: mycoder is ready"
```

Do not call a Provider verified unless the live command returned a model reply.
A successful installation, static doctor report, or skipped probe is not a live
Provider result.

## Feishu handoff

The user owns App ID and App Secret access, permission approval, application
publication, and the inbound test message. Follow
[feishu.zh-CN.md](feishu.zh-CN.md), then verify only redacted local state:

```bash
mycoder channels get feishu
mycoder gateway --workspace <absolute-target-repository> --verbose
```

Do not call Feishu connected until a human sends an inbound message and receives
the mycoder reply in the same conversation. Never paste Feishu secrets into an
issue, pull request, chat transcript, screenshot, or committed file.

## Handoff record

Report the installed mycoder version, target repository path, Memory state,
whether a billed probe ran, and whether a live channel round trip ran. Redact
credentials and signed URL query strings. If a layer was skipped, label it as
unverified instead of inferring success from another layer.

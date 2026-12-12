# Onboarding media manifest

Keep raw recordings and private screenshots outside Git. Reviewed, redacted images for public documentation may live under `docs/assets/`.

| ID | Scene | Required visible proof | Secret treatment |
| --- | --- | --- | --- |
| `first-turn` | `mycoder onboard --skip-memory` from language selection through the first reply | Provider selected, Memory explicitly disabled, and an `Agent:` reply | API key masked; disposable repository path |
| `feishu-config` | Feishu Open Platform plus mycoder CLI | long connection, `im.message.receive_v1`, published version, and redacted channel config | App Secret, Encrypt Key, Verification Token, and tenant identity redacted |
| `feishu-live` | one inbound Feishu message and the mycoder reply | accepted inbound event and reply in the same conversation | user names, open IDs, message IDs, and credentials redacted |
| `agent-install` | released mycoder installation and JSON health check | installed version plus `mycoder doctor --json` | Gitee Token, signed URL query strings, and local home paths redacted |

## Capture rules

- Identify the installation method shown. Use a published wheel for release demonstrations.
- Bind every asset to a mycoder commit or tag, operating system, and capture date in the
  external asset description.
- Use a disposable Git repository and disposable Provider or Feishu
  credentials.
- Keep commands and output readable at README width. Crop terminal chrome
  instead of shrinking text.
- A skipped probe, fixture, or simulated bot reply cannot be labelled as a live
  success.
- For externally hosted media, use a maintainer-approved location. Add README
  links only after the URLs are stable and readable by the intended audience.

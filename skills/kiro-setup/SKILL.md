---
name: kiro-setup
description: Set up and administer Kiro for an organization that signs in through AWS IAM Identity Center - fix missing models (model governance allowlist), choose console settings, install and sign in to the Kiro CLI on Windows, find CLI chat history, and answer what Kiro can and cannot do (e.g. image generation). Use when the user asks about Kiro models, Kiro admin settings, the Kiro CLI, Kiro sessions, or Kiro capabilities.
license: MIT
metadata:
  author: PlusPioneers
  version: "1.0.0"
---

# Kiro setup

Verified against Kiro IDE 1.7.x and Kiro CLI 3.14.0 (December 2026). Kiro changes fast: re-check `kiro-cli --help` and https://kiro.dev/changelog/ before trusting a flag or menu name.

## 1. A model is missing from the model picker

Most likely cause on an organization (IAM Identity Center) account: **model governance is on and the model is not on the approved list.** New models are not added automatically.

1. AWS console (management account, region of the Kiro profile, e.g. us-east-1) → **Kiro**.
2. Left menu → **Settings** → **Model availability** → **Manage approved list**.
   - The **Controls** page shows the same settings as read-only YAML. Look for `model_governance.enabled: true` and the `match:` list under `capability: model_use`. Do not click "Migrate to the new experience" just to fix this.
3. Approve the model, save, fully quit and reopen Kiro (or restart the CLI).

Other causes: the Kiro profile lives in an unsupported region (new models launch in US/EU first), or the subscription is in **Pending removal**.

Recommended lean catalog: see [references/admin-settings.md](references/admin-settings.md).

## 2. Console settings

Recommended on/off values and why: [references/admin-settings.md](references/admin-settings.md).

User management is in **Pool and Access Management**. Buttons such as *Change plan* stay greyed until a user row's radio button is selected. A subscription in **Pending removal** ends at the end of the billing period; re-add the user afterwards to restore access.

## 3. Install the Kiro CLI on Windows

The bash installer (`curl -fsSL https://cli.kiro.dev/install | bash`) supports only macOS and Linux; it fails in Git Bash (`Unsupported operating system: MINGW64...`). Use the PowerShell installer, which downloads a signed MSI and checks its SHA-256:

```powershell
irm 'https://cli.kiro.dev/install.ps1' | iex
```

Read the script before running it. The installer says it installs to `C:\Program Files\Kiro-Cli\`, but a per-user install lands in `%LOCALAPPDATA%\Kiro-Cli\kiro-cli.exe`. Open a new terminal so `kiro-cli` is on PATH, or use the full path.

Verify: `kiro-cli --version`, then `kiro-cli whoami`.

## 4. Sign in (IAM Identity Center)

Interactive: `kiro-cli login` → **Use with Your Organization** → start URL → region of the Identity Center instance (not the Kiro profile region).

Non-interactive (works for an agent; the user only approves in the browser):

```bash
kiro-cli login --license pro --use-device-flow \
  --identity-provider https://<org>.awsapps.com/start --region <identity-center-region>
```

It prints a code and a URL (`https://<org>.awsapps.com/start/#/device?user_code=XXXX-XXXX`). Keep the process running, send the user the URL, wait for them to confirm, then check `kiro-cli whoami`. The code expires after a few minutes.

If login fails, the admin setting **Device flow authentication** may be off.

Smoke test:

```bash
kiro-cli chat --no-interactive --trust-tools= "Reply with exactly: Kiro CLI is working"
```

`--trust-tools=` (empty) runs with no tools trusted.

## 5. Chat like Claude Code

```bash
cd <project>
kiro-cli            # interactive chat
/model              # inside chat: pick e.g. claude-opus-5.5
kiro-cli chat --list-models
```

## 6. Chat history

CLI sessions are stored **per directory** (local) unless started with `--cloud` (account-wide, visible in Kiro Web when the admin setting *Cloud Sessions* is on).

| Goal | Command |
|---|---|
| List sessions in this folder | `kiro-cli chat --list-sessions` |
| List sessions in every folder | `kiro-cli chat --list-sessions --all-cwds` |
| Pick one from a menu | `kiro-cli chat --resume-picker` |
| Continue the latest | `kiro-cli chat --resume` |
| Continue a specific one | `kiro-cli chat --resume-id <SESSION_ID>` |
| Visual dashboard (v3 engine) | `kiro-cli chat --tui --sessions` |
| Delete | `kiro-cli chat --delete-session <SESSION_ID>` |

The IDE's **Session History** panel lists IDE chats only; no way was found to show CLI chats there.

## 7. Capabilities

- **Image generation: no.** No model in the Kiro catalog generates images (feature requests kirodotdev/Kiro#8867 and kirodotdev/KiroCrew#21217, the latter "parked"). Kiro can *read* images and can draw with code (SVG/HTML/CSS). For free generation use the [local-image-generation](../local-image-generation/SKILL.md) skill (Z-Image Turbo on the local GPU, called from the shell). Paid alternatives: a Power (e.g. Magnific AI from https://kiro.dev/powers/) or an MCP server wrapping an image API.
- **Mobile:** no Kiro mobile app is known; Kiro Web (Cloud Sessions) runs in a browser.
- **API keys** (admin setting): let the CLI run without interactive sign-in (scripts, CI, servers). They are long-lived secrets; keep the setting off until needed.

## Rules

- Never paste or commit credentials, start URLs of other organizations, or user emails.
- Admin changes (model list, settings, subscriptions) are the user's to approve; give console steps, do not change them unasked.
- Report what was not verified (menus that were not seen, flags not run).

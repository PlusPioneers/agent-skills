# Kiro admin settings (small team)

Recommendations for a 2-person team on Kiro Pro / Pro Max, December 2026. Credit multipliers change; check the console.

## Approved model list

| Keep | Credits | Use |
|---|---|---|
| Auto (default) | 1x | Everyday work; Kiro picks per task |
| Claude Opus 5.5 | 2x | Hard work: architecture, tricky bugs, big refactors |
| Claude Sonnet 5.5 | 1.3x | Most hand-picked coding |
| Claude Haiku 5.5 | 0.06x | Quick, simple jobs |
| GPT 5.6 Luna (optional) | 0.6x | Cheap second opinion from another vendor |

Remove:

- Claude Opus 5 / 4.8 / 4.7 / 4.6 / 4.5 - Opus 5.5 is better and cheaper (2x vs 2.2x).
- Sonnet 5 / 4.6 / 4.5, Haiku 4.5 - replaced by the 5.5 versions.
- Kimi K3 - a "Kiro Excluded Model": no output indemnity (AWS Service Terms 50.10).
- Experimental previews (Amazon Ergo, DeepSeek V3.2, MiniMax M2.1, Qwen3 Coder Next) - may change or vanish.
- GPT 5.6 Sol (4.4x), Grok 4.7 (2.7x) - pricier than Opus 5.5 without being clearly better for coding.

## Settings

| Setting | Value | Why |
|---|---|---|
| Model Context Protocol (MCP) | On | Connect tools (docs, GitHub, DBs) |
| Model availability (governance) | On | Controls the approved list above |
| Web search and web fetch tools | On | Current docs instead of guesses |
| Cloud Memory | On | Remembers preferences across sessions and devices |
| Kiro usage dashboard | On | See where credits go |
| Include suggestions with code references | On | Default; suggestions carry attribution |
| Overages | Off | No surprise bills |
| Prompt logging | Off | Stores all prompts in S3: cost and privacy |
| API keys | Off | Long-lived secrets; enable only for automation |
| Custom KMS key | Off | Default AWS-managed encryption is fine |
| Referral program, user activity report | Off | No effect on work |
| Cloud Sessions (Kiro Web) | Your call | On only if you use Kiro in a browser |
| Device flow authentication | Your call | Needed for CLI sign-in without a local browser (SSH, servers); may be needed for `--use-device-flow` |

Restart Kiro after saving.

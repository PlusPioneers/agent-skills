# Workspace notes: MCP connectors, tools and conventions

Internal notes for the KDP / research workspace. No credentials live in this repo - connectors are authorized per account.

## MCP connectors in use

These are **claude.ai connectors**, not project config. Add or re-authorize them at claude.ai → Settings → Connectors; Claude Code picks them up automatically when signed in to the same account. Check status with `claude mcp list`.

| Connector | Used for |
|---|---|
| Google Drive / Docs / Sheets / Slides | Reading and sharing research and reports |
| Gmail | Reading KDP review / rejection emails |
| Google Calendar | Publishing schedule (weekly KDP limit resets Sunday 00:00 UTC) |
| Figma | Cover and design mockups |
| Claude Docs | Shareable living documents |
| Atlassian Rovo | Jira / Confluence (switch to the `/v2/mcp` endpoint before 2027-03-01) |
| Typefully | Social posts - needs authorization before use |

There are no project-level (`.mcp.json`) servers. If one is added, document it here and keep its keys in environment variables, never in the repo.

## Other tools

- **Codex CLI** (`codex exec`) - image generation for coloring pages ([kdp-coloring-book-pipeline](../skills/kdp-coloring-book-pipeline/SKILL.md)).
- **Claude Desktop** (signed in to KDP in its browser) - fills KDP forms from an upload prompt and saves drafts. It never publishes.
- **Playwright** (in `.video-tools/pwlib`) - Amazon search/BSR scraping for market research; raw JSON saved under `research/raw/<date>/` as proof.
- **FreeLLM API, Ponytail** - see [ai-coding-toolkit-setup](../skills/ai-coding-toolkit-setup/SKILL.md).

## Storage conventions

- **System drive is full: everything goes on the data drive inside the project folder.** That includes pip `--target` installs, npm cache, Hugging Face models (`HF_HOME`) and downloads.
- Shared tools: `<project>/.video-tools/` (yt-dlp, faster-whisper, Whisper models, Playwright, pdf libs).
- Videos: `<project>/youtube-<VIDEO_ID>/` - one folder per video with `v.webm`, `meta.txt`, `fr/` frame grids, `a.wav`, `transcript.txt`. Delete `v.webm` and `a.wav` after analysis if space is tight; keep `transcript.txt` and `fr/`.
- Books: `<project>/books/<book>/` with `scenes.txt`, `raw/`, `cover/`, `rejects/`, `out/`.
- Research proof: `<project>/research/raw/<YYYY-MM-DD_HH>/`; findings summarized in `research/market-research.md` with line references.

## How to watch a video

Use the [video-watch](../skills/video-watch/SKILL.md) skill: download with yt-dlp, make 4x2 frame grids at 1 fps with ffmpeg, transcribe with faster-whisper `small`, then read the grids and transcript together. The agent must never say it can't watch a video.

## Working rules

- Back every claim with a source (saved file or URL).
- Explore options before saying something can't be done.
- Validate every generated page at full size.
- Agents stop before any Publish / Send / irreversible button; the owner does it.

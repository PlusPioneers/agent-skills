---
name: video-watch
description: Watch a YouTube (or any yt-dlp supported) video for the user - download it, turn it into frame grids the agent can look at, and transcribe the audio locally with faster-whisper. Use when the user shares a video link and asks to watch, review, summarize or analyze it. Never reply that a video cannot be watched.
license: MIT
metadata:
  author: PlusPioneers
  version: "1.0.0"
---

# Video watch

Agents cannot stream video, but they can read images and text. So: download → frames → transcript → read both.

## Where things live

Keep everything inside the project folder, on the data drive (never the system drive):

```text
<project>/
├── .video-tools/            # one-time tool install, reused by every video (add to .gitignore)
│   ├── pylib/               # pip install --target: yt-dlp
│   ├── wlib/                # pip install --target: faster-whisper, numpy
│   └── hf/                  # Whisper model cache (HF_HOME), ~500 MB for "small"
└── youtube-<VIDEO_ID>/      # one folder per video
    ├── v.webm               # the download
    ├── meta.txt             # title | uploader | upload date
    ├── fr/t01.jpg ...       # frame grids (4x2 tiles, 1 frame per second)
    ├── a.wav                # 16 kHz mono audio
    └── transcript.txt       # timestamped transcript
```

## One-time setup

```bash
pip install --target .video-tools/pylib yt-dlp
pip install --target .video-tools/wlib faster-whisper numpy
```

Needs `ffmpeg` and `node` (yt-dlp uses node to solve YouTube's JS challenge) on PATH.

## Watch a video

```bash
ID=<video id>; mkdir -p youtube-$ID/fr && cd youtube-$ID
PYTHONPATH=../.video-tools/pylib python -m yt_dlp --js-runtimes node -f "b/bv*+ba" -o v.webm \
  --print-to-file "%(title)s | %(uploader)s | %(upload_date)s" meta.txt "https://www.youtube.com/watch?v=$ID"
ffmpeg -i v.webm -vf "fps=1,scale=360:-1,tile=4x2" fr/t%02d.jpg     # each image = 8 seconds
ffmpeg -i v.webm -ac 1 -ar 16000 a.wav
PYTHONPATH=../.video-tools/wlib HF_HOME=../.video-tools/hf python ../path/to/scripts/transcribe.py a.wav > transcript.txt
```

Then read every `fr/tNN.jpg` with the image reader, read `transcript.txt`, and answer with timestamps (grid N covers seconds `(N-1)*8` to `N*8`). For long videos raise the interval (`fps=1/5`).

## Known issue

faster-whisper's file input can crash with a PyAV `metadata_errors` error. [scripts/transcribe.py](scripts/transcribe.py) avoids it by reading the WAV with Python's `wave` module and passing a numpy array.

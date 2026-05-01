# songls

Download YouTube playlists as audio files, with incremental sync so only new tracks are fetched on repeat runs.

Built on [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Features

- **Audio extraction** — converts to MP3, M4A, AAC, FLAC, Opus, Vorbis, or WAV via FFmpeg
- **Quality control** — VBR scale (0 = best) or explicit kbps target
- **Auto-named folders** — creates `<output>/<Playlist Title>/` automatically
- **Incremental sync** — tracks downloaded IDs in `.archive`; reruns only fetch new tracks
- **Metadata + thumbnails** — embeds title, artist, and cover art into each file
- **Partial downloads** — pick a slice of a playlist with `--items`
- **Video mode** — opt out of audio-only to download video files instead

## Requirements

### Docker (recommended — no local installs needed)

```bash
docker build -t songls .
```

### Local

```bash
pip install yt-dlp
```

FFmpeg must also be installed and on your `PATH`.

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

## Usage

### Docker Compose (recommended)

```bash
# 1. Configure your output directory
cp .env.example .env
# edit .env and set OUTPUT_DIR to your preferred path

# 2. Build the image (once)
docker compose build

# 3. Download a playlist
docker compose run --rm songls "https://youtube.com/playlist?list=PLxxx"

# With options
docker compose run --rm songls "https://youtube.com/playlist?list=PLxxx" \
  --audio-format aac --quality 256

# Sync again later — new tracks only
docker compose run --rm songls "https://youtube.com/playlist?list=PLxxx"
```

### Docker (without Compose)

```bash
# Build once
docker build -t songls .

# Best-quality MP3 into ~/Music
docker run --rm -v ~/Music:/downloads songls "https://youtube.com/playlist?list=PLxxx"

# AAC at 256 kbps
docker run --rm -v ~/Music:/downloads songls "https://youtube.com/playlist?list=PLxxx" \
  --audio-format aac --quality 256
```

### Local

```
python download.py <url> [options]
```

```bash
# Best-quality MP3 into ~/Music
python download.py "https://youtube.com/playlist?list=PLxxx" -o ~/Music

# AAC at 256 kbps
python download.py "https://youtube.com/playlist?list=PLxxx" --audio-format aac --quality 256

# Sync again later — already-downloaded tracks are skipped automatically
python download.py "https://youtube.com/playlist?list=PLxxx" -o ~/Music
```

### Options

| Flag | Default | Description |
|---|---|---|
| `url` | *(required)* | YouTube playlist or video URL |
| `-o, --output PATH` | `./downloads` | Base output directory (local only; Docker uses `/downloads`) |
| `--audio-format FORMAT` | `mp3` | Audio codec: `mp3` `m4a` `aac` `flac` `opus` `vorbis` `wav` |
| `--quality N` | `0` | `0–10` VBR (0 = best), or kbps if `>10` (e.g. `192`) |
| `--video` | — | Download video instead of audio only |
| `--items SPEC` | — | Playlist subset, e.g. `1-5,8,10-13` |
| `-q, --quiet` | — | Suppress progress output |

## Output layout

```
~/Music/
└── Lo-fi Hip Hop Radio/
    ├── .archive          ← downloaded video IDs (do not delete)
    ├── 001 - Track One.mp3
    ├── 002 - Track Two.mp3
    └── ...
```

The `.archive` file is what enables incremental sync. Deleting it causes all tracks to be re-downloaded.

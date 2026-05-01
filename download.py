#!/usr/bin/env python3
"""
YouTube playlist downloader using yt-dlp.

Usage:
    python download.py <playlist_url> [options]

Examples:
    # Download as MP3 (best quality)
    python download.py "https://youtube.com/playlist?list=..." --audio-format mp3

    # Download as M4A at 192 kbps
    python download.py "https://youtube.com/playlist?list=..." --audio-format m4a --quality 192

    # Download to custom path, items 1-10 only
    python download.py "https://youtube.com/playlist?list=..." -o ~/Music --items 1-10

    # Download video instead of audio only
    python download.py "https://youtube.com/playlist?list=..." --video
"""

import argparse
import re
import sys
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    print("yt-dlp is not installed. Run: pip install yt-dlp")
    sys.exit(1)


AUDIO_FORMATS = ["mp3", "m4a", "opus", "flac", "wav", "vorbis", "aac"]


def build_progress_hook(quiet: bool):
    def hook(d: dict):
        if quiet:
            return
        status = d.get("status")
        if status == "downloading":
            pct = d.get("_percent_str", "?%").strip()
            eta = d.get("_eta_str", "?")
            speed = d.get("_speed_str", "?")
            print(f"\r  {pct}  ETA {eta}  @ {speed}      ", end="", flush=True)
        elif status == "finished":
            print(f"\r  Done: {Path(d['filename']).name}")
        elif status == "error":
            print(f"\n  Error: {d.get('filename', '')}")

    return hook


def normalize_name(name: str) -> str:
    """Convert a playlist title to a safe directory name."""
    name = name.strip()
    # Replace filesystem-unsafe characters with a dash
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", name)
    # Collapse runs of whitespace/dashes
    name = re.sub(r"[-\s]+", " ", name).strip(" -")
    return name or "playlist"


def resolve_output_path(base: str, url: str, quiet: bool) -> Path:
    base_path = Path(base).expanduser().resolve()

    # Fetch just the playlist metadata (no download) to get the title
    with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True, "no_warnings": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    playlist_title = (info or {}).get("title") or (info or {}).get("id") or "playlist"
    folder_name = normalize_name(playlist_title)
    output_path = base_path / folder_name

    if not quiet:
        print(f"Playlist   : {playlist_title}")
        print(f"Folder     : {output_path}")

    output_path.mkdir(parents=True, exist_ok=True)
    return output_path


def build_ydl_opts(args: argparse.Namespace, output_path: Path) -> dict:
    outtmpl = str(output_path / "%(playlist_index)s - %(title)s.%(ext)s")
    archive_file = str(output_path / ".archive")

    opts: dict = {
        "format": "m4a/bestaudio/best",
        "outtmpl": outtmpl,
        "download_archive": archive_file,  # skip already-downloaded video IDs
        "ignoreerrors": True,
        "quiet": args.quiet,
        "no_warnings": args.quiet,
        "progress_hooks": [build_progress_hook(args.quiet)],
        "windowsfilenames": True,
    }

    if args.items:
        opts["playlist_items"] = args.items

    if args.audio_only:
        # quality: 0-10 → VBR scale (0=best, 10=worst); >10 → kbps bitrate
        opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": args.audio_format,
                "preferredquality": str(args.quality),
            },
            {"key": "FFmpegMetadata", "add_metadata": True},
            {"key": "EmbedThumbnail", "already_have_thumbnail": False},
        ]
        opts["writethumbnail"] = False

    return opts


def main():
    parser = argparse.ArgumentParser(
        description="Download YouTube playlists via yt-dlp",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("url", help="YouTube playlist (or video) URL")
    parser.add_argument(
        "-o", "--output",
        default="./downloads",
        metavar="PATH",
        help="Output directory (default: ./downloads)",
    )

    audio_group = parser.add_argument_group("Audio options")
    audio_group.add_argument(
        "--audio-only",
        action="store_true",
        default=True,
        help="Extract audio only — default behaviour",
    )
    audio_group.add_argument(
        "--video",
        dest="audio_only",
        action="store_false",
        help="Download video instead of audio only",
    )
    audio_group.add_argument(
        "--audio-format",
        default="mp3",
        choices=AUDIO_FORMATS,
        metavar="FORMAT",
        help=f"Audio codec: {', '.join(AUDIO_FORMATS)} (default: mp3)",
    )
    audio_group.add_argument(
        "--quality",
        default=0,
        type=int,
        metavar="N",
        help=(
            "Audio quality: 0-10 VBR (0=best) or kbps if >10 "
            "(e.g. 192 for 192 kbps). Default: 0 (best)"
        ),
    )

    playlist_group = parser.add_argument_group("Playlist options")
    playlist_group.add_argument(
        "--items",
        metavar="SPEC",
        help="Playlist items to download, e.g. '1-5,8,10-13'",
    )

    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress progress output",
    )

    args = parser.parse_args()

    if not args.quiet:
        print(f"URL        : {args.url}")
        print(f"Base dir   : {Path(args.output).expanduser().resolve()}")
        print(f"Mode       : {'audio-only' if args.audio_only else 'video'}")
        if args.audio_only:
            q_label = f"VBR {args.quality}" if args.quality <= 10 else f"{args.quality} kbps"
            print(f"Format     : {args.audio_format}  quality={q_label}")
        if args.items:
            print(f"Items      : {args.items}")
        print()

    output_path = resolve_output_path(args.output, args.url, args.quiet)
    ydl_opts = build_ydl_opts(args, output_path)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ret = ydl.download([args.url])

    sys.exit(ret)


if __name__ == "__main__":
    main()

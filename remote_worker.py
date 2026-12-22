from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import yt_dlp

from autoclip_app.pipeline import process

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUTPUTS = DATA / "remote_outputs"


def download_source(url: str, destination: Path) -> Path:
    if not url.startswith(("https://", "http://")):
        raise ValueError("Source URL must start with http:// or https://")
    destination.mkdir(parents=True, exist_ok=True)
    options = {
        "outtmpl": str(destination / "%(title).80s-%(id)s.%(ext)s"),
        "format": "bv*+ba/b",
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=True)
        filename = Path(downloader.prepare_filename(info))
    if not filename.exists():
        merged = filename.with_suffix(".mp4")
        if merged.exists():
            filename = merged
    if not filename.exists():
        matches = [p for p in destination.iterdir()
                   if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"}]
        if not matches:
            raise RuntimeError("Source download completed but no video file was found.")
        filename = matches[0]
    return filename


def main() -> int:
    parser = argparse.ArgumentParser(description="Run AutoClip on a GitHub-hosted runner.")
    parser.add_argument("--url", required=True)
    parser.add_argument("--language", default="")
    parser.add_argument("--model", default="small")
    parser.add_argument("--count", type=int, default=5)
    args = parser.parse_args()

    count = max(1, min(args.count, 5))
    job_dir = OUTPUTS / os.getenv("GITHUB_RUN_ID", "manual")
    source = download_source(args.url, DATA / "remote_source")
    clips = process(source, job_dir, args.language or None, args.model, count)
    if not clips:
        raise RuntimeError("AutoClip did not produce any valid clips.")

    manifest = {
        "status": "preview_ready",
        "uploaded_count": 0,
        "clips": clips,
    }
    (job_dir / "preview.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(clips)} previews for human review. No uploads attempted.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"AutoClip remote run failed: {exc}", file=sys.stderr)
        raise

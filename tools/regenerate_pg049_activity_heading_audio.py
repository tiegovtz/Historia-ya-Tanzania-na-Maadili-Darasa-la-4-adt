#!/usr/bin/env python3
"""Ensure page 49's activity heading says “namba moja”."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
SPOKEN = "Kazi ya kufanya namba moja."
TARGETS = ("pg049_n0012", "pg049_n0012_easy_read")


def valid_mp3(path: Path) -> bool:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0 and float(result.stdout.strip() or 0) > 0


async def main() -> None:
    root = Path(__file__).resolve().parents[1]
    i18n = root / "content/i18n/sw-TZ"
    audios_path = i18n / "audios.json"
    audios = json.loads(audios_path.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(prefix="adt-pg049-heading-") as directory:
        staged = Path(directory)
        for text_id in TARGETS:
            filename = f"{text_id}.mp3"
            target = staged / filename
            await edge_tts.Communicate(SPOKEN, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=26"

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Regenerated page-49 activity-heading narration with Rehema Natural.")


if __name__ == "__main__":
    asyncio.run(main())

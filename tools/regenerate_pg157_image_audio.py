#!/usr/bin/env python3
"""Add page 157 image description text and narration."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
TEXT_ID = "pg157_im001"
DESCRIPTION = "Mchoro wa mwanafunzi akifikiri, akiwa ameshika kidevu."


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
    texts_path = i18n / "texts.json"
    audios_path = i18n / "audios.json"
    texts = json.loads(texts_path.read_text(encoding="utf-8"))
    audios = json.loads(audios_path.read_text(encoding="utf-8"))
    filename = f"{TEXT_ID}_rehema_description.mp3"

    with tempfile.TemporaryDirectory(prefix="adt-pg157-image-") as directory:
        target = Path(directory) / filename
        await edge_tts.Communicate(DESCRIPTION, VOICE).save(str(target))
        if not valid_mp3(target):
            raise RuntimeError("Invalid image-description narration")
        target.replace(i18n / "audio" / filename)

    texts[TEXT_ID] = DESCRIPTION
    audios[TEXT_ID] = f"{filename}?v=38"
    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Added page-157 image description and narration.")


if __name__ == "__main__":
    asyncio.run(main())

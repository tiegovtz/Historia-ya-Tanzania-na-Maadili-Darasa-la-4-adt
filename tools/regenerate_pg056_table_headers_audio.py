#!/usr/bin/env python3
"""Add Rehema narration for page 56 table title and column headings."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
SPOKEN = {
    "pg056_n0002": "Jedwali la 1, linaonesha hatua alizopitia binadamu katika Zama za Mawe.",
    "pg056_n0004": "Jedwali la 1. Hatua alizopitia binadamu katika Zama za Mawe.",
    "pg056_n0008": "Jedwali la 1. Safu ya Zama za Mawe za Kale.",
    "pg056_n0010": "Jedwali la 1. Safu ya Zama za Mawe za Kati.",
    "pg056_n0012": "Jedwali la 1. Safu ya Zama za Mawe za Mwisho.",
}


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
    targets = [(f"{text_id}{suffix}", speech) for text_id, speech in SPOKEN.items() for suffix in ("", "_easy_read")]

    with tempfile.TemporaryDirectory(prefix="adt-pg056-headers-") as directory:
        staged = Path(directory)
        semaphore = asyncio.Semaphore(4)

        async def make(text_id: str, speech: str) -> None:
            filename = f"{text_id}.mp3"
            target = staged / filename
            async with semaphore:
                await edge_tts.Communicate(speech, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=27"

        await asyncio.gather(*(make(text_id, speech) for text_id, speech in targets))

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(targets)} page-56 table title and heading narrations.")


if __name__ == "__main__":
    asyncio.run(main())

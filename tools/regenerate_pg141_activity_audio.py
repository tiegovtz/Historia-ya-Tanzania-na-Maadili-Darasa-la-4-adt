#!/usr/bin/env python3
"""Correct page 141 activity text and narration."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
TEXT = "Soma matini kuhusu utawala wa jadi, kisha andika taarifa fupi kuhusu viongozi watano (5) wa jadi ambao hawakutajwa katika sura hii."
SPOKEN = "Soma matini kuhusu utawala wa jadi, kisha andika taarifa fupi kuhusu viongozi watano, tarakimu tano, wa jadi ambao hawakutajwa katika sura hii."
TARGETS = ("pg141_n0040", "pg141_n0040_easy_read")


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

    for text_id in TARGETS:
        texts[text_id] = TEXT

    with tempfile.TemporaryDirectory(prefix="adt-pg141-activity-") as directory:
        staged = Path(directory)
        for text_id in TARGETS:
            filename = f"{text_id}_rehema_viongozi.mp3"
            target = staged / filename
            await edge_tts.Communicate(SPOKEN, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=36"

    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Corrected page-141 activity text and narration.")


if __name__ == "__main__":
    asyncio.run(main())

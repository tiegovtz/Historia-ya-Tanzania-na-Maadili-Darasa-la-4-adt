#!/usr/bin/env python3
"""Correct page 144 activity-heading text and narration."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
SPOKEN = "Kazi ya kufanya namba mbili."
TARGETS = ("pg144_n0006", "pg144_n0006_easy_read")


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
        texts[text_id] = "Kazi ya kufanya namba 2"

    with tempfile.TemporaryDirectory(prefix="adt-pg144-heading-") as directory:
        staged = Path(directory)
        for text_id in TARGETS:
            filename = f"{text_id}_rehema_heading.mp3"
            target = staged / filename
            await edge_tts.Communicate(SPOKEN, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=37"

    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Corrected page-144 activity heading text and narration.")


if __name__ == "__main__":
    asyncio.run(main())

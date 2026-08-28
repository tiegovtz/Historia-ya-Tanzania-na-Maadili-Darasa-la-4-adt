#!/usr/bin/env python3
"""Add Rehema narrations for the two instructional images on page 11."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
DESCRIPTIONS = {
    "pg011_im001": "Picha ya watu watatu wakijadili kuzunguka meza.",
    "pg011_im002": "Picha ya mwanafunzi akiandika kwenye dawati.",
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
    texts_path = i18n / "texts.json"
    audios_path = i18n / "audios.json"
    texts = json.loads(texts_path.read_text(encoding="utf-8"))
    audios = json.loads(audios_path.read_text(encoding="utf-8"))
    texts.update(DESCRIPTIONS)

    with tempfile.TemporaryDirectory(prefix="adt-pg011-images-") as directory:
        staged = Path(directory)
        for text_id, spoken in DESCRIPTIONS.items():
            filename = f"{text_id}.mp3"
            target = staged / filename
            await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=24"

    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(DESCRIPTIONS)} page-11 image narrations with Rehema Natural.")


if __name__ == "__main__":
    asyncio.run(main())

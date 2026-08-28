#!/usr/bin/env python3
"""Regenerate the TIE telephone contact narration with clear digit groups."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
PHONE_SPOKEN = (
    "Alama ya kujumlisha mbili tano tano, saba tatu tano, sifuri nne moja, moja sita nane. "
    "Au, plus mbili tano tano, saba tatu tano, sifuri nne moja, moja saba sifuri."
)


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
    targets = ("pg002_n0014", "pg002_n0014_easy_read")

    with tempfile.TemporaryDirectory(prefix="adt-phone-contact-") as directory:
        staged = Path(directory)
        for text_id in targets:
            filename = audios[text_id].split("?", 1)[0]
            target = staged / filename
            await edge_tts.Communicate(PHONE_SPOKEN, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=18"

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Regenerated 2 TIE telephone contact narrations with Rehema Neural.")


if __name__ == "__main__":
    asyncio.run(main())

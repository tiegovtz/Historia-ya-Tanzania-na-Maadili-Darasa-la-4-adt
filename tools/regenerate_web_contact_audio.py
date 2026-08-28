#!/usr/bin/env python3
"""Regenerate contact website and email narration with clear Swahili symbols."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
SPOKEN = {
    "pg002_n0015": "Barua pepe.",
    "pg002_n0016": "director, nukta, general, alama ya at, tie, nukta, go, nukta, t z.",
    "pg002_n0017": "Tovuti.",
    "pg002_n0018": "w w w, nukta, tie, nukta, go, nukta, t z.",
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
    targets = [(f"{text_id}{suffix}", spoken) for text_id, spoken in SPOKEN.items() for suffix in ("", "_easy_read")]

    with tempfile.TemporaryDirectory(prefix="adt-web-contact-") as directory:
        staged = Path(directory)
        for text_id, spoken in targets:
            filename = audios[text_id].split("?", 1)[0]
            target = staged / filename
            await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=21"

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Regenerated {len(targets)} contact website and email narrations with Rehema Natural.")


if __name__ == "__main__":
    asyncio.run(main())

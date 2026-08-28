#!/usr/bin/env python3
"""Provide an equivalent accessible narration for page 59 activity 3."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
ORIGINAL = "Onesha katika ramani maeneo yalipo makabila yaliyojishughulisha na ufuaji wa chuma."
ACCESSIBLE = (
    "Njia fikivu: Kwa mwanafunzi asiyeona, tumia ramani ya mguso au ramani itakayofafanuliwa na mwalimu, "
    "kisha taja kwa sauti maeneo yalipo makabila yaliyojishughulisha na ufuaji wa chuma."
)
TARGETS = {
    "pg059_n0016": ORIGINAL,
    "pg059_n0016_easy_read": ORIGINAL,
    "pg059_n0017": ACCESSIBLE,
    "pg059_n0017_easy_read": ACCESSIBLE,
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

    with tempfile.TemporaryDirectory(prefix="adt-pg059-accessible-activity-") as directory:
        staged = Path(directory)
        for text_id, spoken in TARGETS.items():
            filename = f"{text_id}.mp3"
            target = staged / filename
            await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=29"

    texts_path = i18n / "texts.json"
    texts = json.loads(texts_path.read_text(encoding="utf-8"))
    texts["pg059_n0017"] = ACCESSIBLE
    texts["pg059_n0017_easy_read"] = ACCESSIBLE
    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Generated accessible page-59 activity narration with Rehema Natural.")


if __name__ == "__main__":
    asyncio.run(main())

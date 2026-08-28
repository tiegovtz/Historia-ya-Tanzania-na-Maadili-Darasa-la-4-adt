#!/usr/bin/env python3
"""Read the Mtaa/Kijiji separator on page 11 as a dash, not subtraction."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
SPOKEN = {
    "pg011_n0009": "Vyombo vya ulinzi kuanzia ngazi za Mtaa dash Kijiji, Kata hadi Taifa vimewekwa kwa ajili ya ulinzi na usalama wa mtoto.",
    "pg011_n0009_easy_read": "Vyombo vya ulinzi vipo kuanzia ngazi ya Mtaa dash Kijiji, Kata, hadi Taifa. Vyombo hivi vimewekwa kwa ajili ya ulinzi na usalama wa mtoto.",
    "pg011_n0013": "Chunguza na andika zilipo ofisi za Mtaa dash Kijiji, Kata na Taifa maeneo yanayokuzunguka ambapo mtoto anaweza kutoa taarifa iwapo haki zake zitakiukwa.",
    "pg011_n0013_easy_read": "Chunguza na andika zilipo ofisi za Mtaa dash Kijiji, Kata na Taifa katika maeneo yanayokuzunguka. Hapo ndipo mtoto anaweza kutoa taarifa kama haki zake zitakiukwa.",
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

    with tempfile.TemporaryDirectory(prefix="adt-pg011-dash-") as directory:
        staged = Path(directory)
        for text_id, spoken in SPOKEN.items():
            filename = audios[text_id].split("?", 1)[0]
            target = staged / filename
            await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=23"

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Regenerated {len(SPOKEN)} page-11 dash narrations with Rehema Natural.")


if __name__ == "__main__":
    asyncio.run(main())

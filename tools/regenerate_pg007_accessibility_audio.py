#!/usr/bin/env python3
"""Improve page 7 dash pronunciation and add accessible image descriptions."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
DESCRIPTIONS = {
    "pg007_im001": "Picha ya mtoto akifikiri.",
    "pg007_im002": "Picha ya mtu akisoma kitabu.",
}
IBARA_SPOKEN = (
    "Ibara ya ishirini na tano dash ishirini na nane ya Katiba ya Jamhuri ya Muungano wa Tanzania "
    "inaeleza kuhusu wajibu wa Watanzania wote na"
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
    texts_path = i18n / "texts.json"
    audios_path = i18n / "audios.json"
    texts = json.loads(texts_path.read_text(encoding="utf-8"))
    audios = json.loads(audios_path.read_text(encoding="utf-8"))
    texts.update(DESCRIPTIONS)
    targets = [
        ("pg007_n0027", IBARA_SPOKEN),
        ("pg007_n0027_easy_read", IBARA_SPOKEN),
        *DESCRIPTIONS.items(),
    ]

    with tempfile.TemporaryDirectory(prefix="adt-pg007-accessibility-") as directory:
        staged = Path(directory)
        for text_id, spoken in targets:
            filename = audios.get(text_id, f"{text_id}.mp3").split("?", 1)[0]
            target = staged / filename
            await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=22"

    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Regenerated {len(targets)} accessible narrations for page 7.")


if __name__ == "__main__":
    asyncio.run(main())

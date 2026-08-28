#!/usr/bin/env python3
"""Regenerate the ISBN narrations with clear letter-by-letter pronunciation."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


IMANI_VOICE = "en-TZ-ImaniNeural"
REHEMA_VOICE = "sw-TZ-RehemaNeural"
ISBN_VALUE_SPOKEN = (
    "Mia tisa sabini na nane, dash, elfu tisa mia tisa kumi na mbili, "
    "dash, mia saba hamsini na tatu, dash, sabini na saba, dash, nane."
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
    targets = ("pg002_n0005", "pg002_n0005_easy_read")

    with tempfile.TemporaryDirectory(prefix="adt-isbn-audio-") as directory:
        staged = Path(directory)
        for text_id in targets:
            filename = audios[text_id].split("?", 1)[0]
            target = staged / filename
            acronym = staged / f"{text_id}-imani.mp3"
            number = staged / f"{text_id}-rehema.mp3"
            await edge_tts.Communicate("I B S N.", IMANI_VOICE).save(str(acronym))
            await edge_tts.Communicate(ISBN_VALUE_SPOKEN, REHEMA_VOICE).save(str(number))
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(acronym), "-i", str(number),
                    "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[a]",
                    "-map", "[a]", "-c:a", "libmp3lame", "-q:a", "2", str(target),
                ],
                check=True,
                capture_output=True,
            )
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=16"

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Regenerated 2 ISBN narrations with Imani for ISBN and Rehema for its value.")


if __name__ == "__main__":
    asyncio.run(main())

#!/usr/bin/env python3
"""Generate the shared Rehema end-of-page announcement."""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

import edge_tts


async def main() -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "content/i18n/sw-TZ/audio/adt_mwisho_wa_ukurasa_rehema.mp3"
    await edge_tts.Communicate("Mwisho wa ukurasa.", "sw-TZ-RehemaNeural").save(str(target))
    check = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(target)],
        capture_output=True,
        text=True,
        check=False,
    )
    if check.returncode != 0 or float(check.stdout.strip() or 0) <= 0:
        raise RuntimeError("Invalid end-of-page narration")
    print("Generated end-of-page narration.")


if __name__ == "__main__":
    asyncio.run(main())

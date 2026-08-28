#!/usr/bin/env python3
"""Make page 165's money activity and figure descriptions accessible."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
TEXTS = {
    "pg164_im001": "Picha ina sarafu nne za zamani juu ya noti nne za zamani za Tanzania. Noti hizo ni shilingi 5 yenye rangi ya waridi, shilingi 10 yenye rangi ya kijani, shilingi 20 yenye rangi ya samawati-kijivu, na shilingi 100 yenye rangi ya nyekundu-kahawia. Kila noti ina nembo ya Taifa na picha ya kiongozi.",
    "pg164_im002": "Picha ina noti za Tanzania zinazotumika sasa, zilizopangwa kwa mfanano: shilingi 1,000 ya samawati, shilingi 2,000 ya kahawia-machungwa, shilingi 5,000 ya zambarau, na shilingi 10,000 ya nyekundu-waridi yenye picha ya tembo. Juu ya noti kuna sarafu za rangi ya dhahabu na fedha, zikiwakilisha shilingi 50, 100, 200 na 500.",
    "pg165_n0006": "Njia fikivu: Tumia noti au sarafu halisi kwa mguso, au tumia maelezo ya kielelezo namba 7. Kielelezo kina noti za shilingi 1,000, 2,000, 5,000 na 10,000 zilizopangwa kwa mfanano, pamoja na sarafu za shilingi 50, 100, 200 na 500. Tambua thamani iliyoandikwa kwenye kila fedha, rangi yake na picha au alama inayoonekana, kisha andika alama hizo.",
    "pg165_n0006_easy_read": "Njia fikivu: Tumia noti au sarafu halisi kwa mguso. Unaweza pia kutumia maelezo ya kielelezo namba 7. Kielelezo kina noti za shilingi 1,000, 2,000, 5,000 na 10,000. Pia kina sarafu za shilingi 50, 100, 200 na 500. Tambua thamani, rangi, picha au alama kwenye kila fedha, kisha andika alama hizo.",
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

    with tempfile.TemporaryDirectory(prefix="adt-pg165-accessible-") as directory:
        staged = Path(directory)
        for text_id, value in TEXTS.items():
            filename = f"{text_id}_rehema_accessible.mp3"
            target = staged / filename
            await edge_tts.Communicate(value, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            texts[text_id] = value
            audios[text_id] = f"{filename}?v=39"

    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Added accessible page-165 activity and money descriptions.")


if __name__ == "__main__":
    asyncio.run(main())

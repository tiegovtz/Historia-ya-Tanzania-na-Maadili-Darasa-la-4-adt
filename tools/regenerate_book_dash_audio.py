#!/usr/bin/env python3
"""Regenerate genuine hyphen narrations so the reader says “dash”."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
TARGETS = {
    "pg001_im001_crop2": "Cheti cha ithibati cha kitabu cha Historia ya Tanzania na Maadili kwa Darasa la Nne, kilichoidhinishwa na Wizara ya Elimu, Sayansi na Teknolojia tarehe 11 Septemba 2024, kikiwa na namba 1601, I B S N mia tisa sabini na nane, dash, elfu tisa mia tisa kumi na mbili, dash, mia saba hamsini na tatu, dash, sabini na saba, dash, nane, na sahihi ya Kamishna wa Elimu.",
    "pg008_n0022": "Kwa mfano, Katiba ya Jamhuri ya Muungano wa Tanzania ya mwaka 1977, Sura ya Kwanza, Sehemu ya Tatu, Ibara ya 12 dash 24, inaeleza kuhusu haki za binadamu akiwamo mtoto katika jamii na Taifa.",
    "pg008_n0022_easy_read": "Kwa mfano, Katiba ya Jamhuri ya Muungano wa Tanzania ya mwaka 1977, Sura ya Kwanza, Sehemu ya Tatu, Ibara ya 12 dash 24, inaeleza haki za binadamu, akiwamo mtoto, katika jamii na Taifa.",
    "pg125_n0022": "Mtemi Isike, mwaka 1858 dash 1893, alikuwa kiongozi wa jamii za Wanyamwezi katika himaya ya Unyanyembe.",
    "pg125_n0022_easy_read": "Mtemi Isike, mwaka 1858 dash 1893, alikuwa kiongozi wa jamii za Wanyamwezi katika himaya ya Unyanyembe.",
    "pg164_im001": "Picha ina sarafu nne za zamani juu ya noti nne za zamani za Tanzania. Noti hizo ni shilingi 5 yenye rangi ya waridi, shilingi 10 yenye rangi ya kijani, shilingi 20 yenye rangi ya samawati dash kijivu, na shilingi 100 yenye rangi ya nyekundu dash kahawia. Kila noti ina nembo ya Taifa na picha ya kiongozi.",
    "pg164_im002": "Picha ina noti za Tanzania zinazotumika sasa, zilizopangwa kwa mfanano: shilingi 1,000 ya samawati, shilingi 2,000 ya kahawia dash machungwa, shilingi 5,000 ya zambarau, na shilingi 10,000 ya nyekundu dash waridi yenye picha ya tembo. Juu ya noti kuna sarafu za rangi ya dhahabu na fedha, zikiwakilisha shilingi 50, 100, 200 na 500.",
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

    with tempfile.TemporaryDirectory(prefix="adt-dash-narration-") as directory:
        staged = Path(directory)
        for text_id, spoken in TARGETS.items():
            filename = f"{text_id}_rehema_dash.mp3"
            target = staged / filename
            await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=40"

    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Regenerated {len(TARGETS)} dash narrations.")


if __name__ == "__main__":
    asyncio.run(main())

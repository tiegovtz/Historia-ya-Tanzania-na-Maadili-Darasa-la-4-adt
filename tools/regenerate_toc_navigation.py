#!/usr/bin/env python3
"""Synchronize table-of-contents labels and Rehema narration with ADT pages."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts


VOICE = "sw-TZ-RehemaNeural"
ENTRIES = {
    "pg003_n0005": ("Shukurani 4", "Kiungo cha Shukurani. Ukurasa wa nne."),
    "pg003_n0007": ("Utangulizi 5", "Kiungo cha Utangulizi. Ukurasa wa tano."),
    "pg003_n0009": ("Sura ya Kwanza 7", "Kiungo cha Sura ya Kwanza. Ukurasa wa saba."),
    "pg003_n0010": ("Wajibu na haki za mtoto katika jamii na Taifa 7", "Kiungo cha Wajibu na haki za mtoto katika jamii na Taifa. Ukurasa wa saba."),
    "pg003_n0012": ("Sura ya Pili 28", "Kiungo cha Sura ya Pili. Ukurasa wa ishirini na nane."),
    "pg003_n0013": ("Maendeleo ya jamii kabla ya ukoloni 28", "Kiungo cha Maendeleo ya jamii kabla ya ukoloni. Ukurasa wa ishirini na nane."),
    "pg003_n0015": ("Sura ya Tatu 48", "Kiungo cha Sura ya Tatu. Ukurasa wa arobaini na nane."),
    "pg003_n0016": ("Sayansi na teknolojia za asili kabla ya ukoloni 48", "Kiungo cha Sayansi na teknolojia za asili kabla ya ukoloni. Ukurasa wa arobaini na nane."),
    "pg003_n0018": ("Sura ya Nne 86", "Kiungo cha Sura ya Nne. Ukurasa wa themanini na sita."),
    "pg003_n0019": ("Shughuli za uchumi kabla ya ukoloni 86", "Kiungo cha Shughuli za uchumi kabla ya ukoloni. Ukurasa wa themanini na sita."),
    "pg003_n0021": ("Sura ya Tano 106", "Kiungo cha Sura ya Tano. Ukurasa wa mia moja na sita."),
    "pg003_n0022": ("Ushirikiano na uhusiano wa kijamii na kiuchumi 106", "Kiungo cha Ushirikiano na uhusiano wa kijamii na kiuchumi. Ukurasa wa mia moja na sita."),
    "pg003_n0024": ("Sura ya Sita 121", "Kiungo cha Sura ya Sita. Ukurasa wa mia moja ishirini na moja."),
    "pg003_n0025": ("Mamlaka za jadi kabla ya ukoloni 121", "Kiungo cha Mamlaka za jadi kabla ya ukoloni. Ukurasa wa mia moja ishirini na moja."),
    "pg003_n0027": ("Sura ya Saba 143", "Kiungo cha Sura ya Saba. Ukurasa wa mia moja arobaini na tatu."),
    "pg003_n0028": ("Mamlaka za jadi katika ukuzaji na utunzaji wa maadili 143", "Kiungo cha Mamlaka za jadi katika ukuzaji na utunzaji wa maadili. Ukurasa wa mia moja arobaini na tatu."),
    "pg003_n0030": ("Sura ya Nane 157", "Kiungo cha Sura ya Nane. Ukurasa wa mia moja hamsini na saba."),
    "pg003_n0031": ("Alama za Taifa na utambulisho wa Taifa 157", "Kiungo cha Alama za Taifa na utambulisho wa Taifa. Ukurasa wa mia moja hamsini na saba."),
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
    targets = []
    for text_id, (visible, spoken) in ENTRIES.items():
        for suffix in ("", "_easy_read"):
            target_id = f"{text_id}{suffix}"
            texts[target_id] = visible
            targets.append((target_id, spoken))

    with tempfile.TemporaryDirectory(prefix="adt-toc-navigation-") as directory:
        staged = Path(directory)
        semaphore = asyncio.Semaphore(4)

        async def generate(text_id: str, spoken: str) -> None:
            filename = audios[text_id].split("?", 1)[0]
            target = staged / filename
            async with semaphore:
                await edge_tts.Communicate(spoken, VOICE).save(str(target))
            if not valid_mp3(target):
                raise RuntimeError(f"Invalid narration generated for {text_id}")

        await asyncio.gather(*(generate(text_id, spoken) for text_id, spoken in targets))
        for text_id, _ in targets:
            filename = audios[text_id].split("?", 1)[0]
            target = staged / filename
            target.replace(i18n / "audio" / filename)
            audios[text_id] = f"{filename}?v=19"

    texts_path.write_text(json.dumps(texts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    audios_path.write_text(json.dumps(audios, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Regenerated {len(targets)} table-of-contents narrations with Rehema Natural.")


if __name__ == "__main__":
    asyncio.run(main())

"""
Build hexagrams.json from FateTown's Chinese data and Ask Yi's English translation.

One-off script to import hexagram definitions; gua itself does not need a network connection.
Sources: FateTown (original text from I Ching in simplified Chinese) and Ask Yi (English interpretations)
"""

import json
from pathlib import Path
from urllib.request import urlopen

FATETOWN_URL = (
    "https://raw.githubusercontent.com/shengyustudio/"
    "i-ching-hexagrams/main/hexagrams.json"
)
ASK_YI_URL = (
    "https://raw.githubusercontent.com/manpoai/"
    "ask-yi-i-ching/main/data/iching.json"
)
OUTPUT = Path(__file__).parent / "hexagrams.json"


def download_json(url: str) -> dict:
    with urlopen(url, timeout=30) as response:
        return json.load(response)


def strip_line_label(text: str) -> str:
    # ex. "初九：潜龙勿用。" -> "潜龙勿用。"
    label, separator, passage = text.partition("：")
    if not separator or not passage:
        raise ValueError(f"Unexpected line-text format: {text!r}")
    return passage


def build_hexagrams(fatetown: dict, ask_yi: dict) -> dict:
    if ask_yi["meta"]["version"] != "2.0.0":
        raise ValueError("Expected Ask Yi Edition 2, version 2.0.0")

    chinese_entries = fatetown["hexagrams"]
    english_entries = ask_yi["hexagrams"]
    assert len(chinese_entries) == len(english_entries) == 64

    english_by_number = {entry["number"]: entry for entry in english_entries}
    assert len(english_by_number) == 64

    result = {
        "_meta": {
            "sources": [
                {
                    "name": "FateTown / ShengyuStudio I Ching dataset",
                    "url": "https://github.com/shengyustudio/i-ching-hexagrams",
                    "credit": "FateTown (https://fatetown.com)",
                    "license": "CC BY 4.0",
                    "license_url": "https://creativecommons.org/licenses/by/4.0/",
                },
                {
                    "name": "The Ask Yi I Ching, Edition 2 (v2.0.0)",
                    "url": "https://github.com/manpoai/ask-yi-i-ching",
                    "credit": "The Ask Yi I Ching, translated by manpo (https://askyi.app)",
                    "license": "CC BY 4.0",
                    "license_url": "https://creativecommons.org/licenses/by/4.0/",
                },
            ],
            "modifications": (
                "Merged by King Wen number; converted FateTown line labels into "
                "ordered arrays; selected Ask Yi English passages by line position. "
                "Original Chinese text is from FateTown, not Ask Yi."
            ),
            "notes": (
                "JSON keys represent six lines top-to-bottom; line arrays are "
                "ordered bottom-to-top (初爻 to 上爻)."
            ),
        }
    }

    for chinese in chinese_entries:
        number = chinese["number"]
        translated = english_by_number[number]
        bits = chinese["binary"]

        # FateTown's binary string is top-to-bottom; Ask Yi's is bottom-to-top.
        assert bits == "".join(str(bit) for bit in reversed(chinese["lines"]))
        assert translated["binary"] == bits[::-1], number
        assert chinese["short_name"] == translated["name_zh"], number

        translated_lines = sorted(translated["lines"], key=lambda line: line["position"])
        assert [line["position"] for line in translated_lines] == list(range(1, 7))
        assert len(chinese["lines_text"]) == 6
        assert all(
            int(line["yang"]) == chinese["lines"][i]
            for i, line in enumerate(translated_lines)
        ), number

        entry = {
            "number": number,
            "name": chinese["short_name"],
            "name_en": chinese["english"],
            "judgment": chinese["judgment"],
            "judgment_en": translated["judgment"],
            "lines": [strip_line_label(text) for text in chinese["lines_text"]],
            "lines_en": [line["text"] for line in translated_lines],
        }

        if "extra" in chinese:
            assert "all_lines" in translated, number
            entry["special"] = strip_line_label(chinese["extra"])
            entry["special_en"] = translated["all_lines"]["text"]
        else:
            assert "all_lines" not in translated, number

        assert bits not in result
        result[bits] = entry

    records = {bits: entry for bits, entry in result.items() if bits != "_meta"}
    assert set(records) == {f"{i:06b}" for i in range(64)}
    assert {entry["number"] for entry in records.values()} == set(range(1, 65))
    assert all(len(entry["lines"]) == len(entry["lines_en"]) == 6 for entry in records.values())
    assert {entry["number"] for entry in records.values() if "special" in entry} == {1, 2}
    return result


def main() -> None:
    data = build_hexagrams(download_json(FATETOWN_URL), download_json(ASK_YI_URL))
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote 64 hexagrams to {OUTPUT}")


if __name__ == "__main__":
    main()

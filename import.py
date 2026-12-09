import json
from pathlib import Path
from urllib.request import urlopen

SOURCE = (
    "https://raw.githubusercontent.com/shengyustudio/"
    "i-ching-hexagrams/main/hexagrams.json"
)

with urlopen(SOURCE) as response:
    source = json.load(response)

data = {
    "_meta": {
        "source": "https://github.com/shengyustudio/i-ching-hexagrams",
        "credit": "FateTown (fatetown.com)",
        "license": "CC BY 4.0",
        "notes": "Lines are ordered bottom to top (初爻 to 上爻)."
    }
}

for entry in source["hexagrams"]:
    bits = entry["binary"]

    # JSON keys are top-to-bottom; source lines are bottom-to-top
    assert bits == "".join(str(bit) for bit in reversed(entry["lines"]))

    record = {
        "number": entry["number"],
        "name": entry["short_name"],
        "judgment": entry["judgment"],
        "lines": [
            text.split("：", 1)[1]
            for text in entry["lines_text"]
        ]
    }

    if "extra" in entry:
        record["special"] = entry["extra"].split("：", 1)[1]

    assert len(record["lines"]) == 6
    data[bits] = record

# Verify the entire mapping
hexagrams = {k: v for k, v in data.items() if k != "_meta"}

assert len(hexagrams) == 64
assert set(hexagrams) == {f"{i:06b}" for i in range(64)}
assert {h["number"] for h in hexagrams.values()} == set(range(1, 65))

assert hexagrams["111111"]["name"] == "乾"
assert hexagrams["000000"]["name"] == "坤"
assert hexagrams["010001"]["name"] == "屯"
assert hexagrams["100010"]["name"] == "蒙"

Path("hexagrams.json").write_text(
    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print("Generated and checked 64 hexagrams.")

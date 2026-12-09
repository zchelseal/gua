# gua (卦)

An interactive Python CLI for exploring the *I Ching* (易经 / *Book of Changes*) through the traditional 3-coin
method.

`gua` builds a hexagram (卦) one line at a time, animates the transformation of moving lines, and presents Chinese and
English passages selected according to a divination convention associated with Zhu Xi (朱熹).

The reading is intended as a framework for reflection rather than a prediction of future events.

## Getting started

Requires Python 3.10+ and a terminal. The interactive interface uses [Rich](https://github.com/Textualize/rich) and
works best in macOS Terminal or another modern terminal.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Enter a question, then press **Enter** to cast 3 coins for each of the 6 lines.
Watch the construction of your hexagram.
After casting, progress through the hexagram transformation, background judgments, selected passages, and reflection
prompts at your own pace.

Type `q` during casting to quit.

The program runs locally and does not require an API key or external service.
(The question you enter is not used or kept during this process - it's entirely for your reflection.)

## How it works

Each 3-coin toss produces one of four possible line types:

| Total | Line type        |
|-------|------------------|
| 6     | 老阴 — Moving yin  |
| 7     | 少阳 — Stable yang |
| 8     | 少阴 — Stable yin  |
| 9     | 老阳 — Moving yang |

6 lines form the **primary hexagram** (本卦). Moving lines reverse polarity to produce the **transformed hexagram** (
变卦).

The program presents both hexagrams' judgments (卦辞) for context, then selects passages for closer consideration based
on a convention described in Zhu Xi's *Yixue Qimeng* (易学启蒙·考变占).

| Moving lines | Selected passages                                             |
|--------------|---------------------------------------------------------------|
| 0            | Primary hexagram's judgment                                   |
| 1            | Moving line of the primary hexagram                           |
| 2            | Both moving lines of the primary hexagram, upper first        |
| 3            | Judgments of both hexagrams, primary first                    |
| 4            | Two unchanged lines of the transformed hexagram, lower first  |
| 5            | Sole unchanged line of the transformed hexagram               |
| 6            | For 乾/坤, 用九/用六; otherwise the transformed hexagram's judgment |

This is one interpretation convention, not the only way to read the *I Ching*. The internal reading model retains both
hexagrams and all six line texts, even when only a subset is selected for emphasis.

## Project structure

- `calculation.py` — 3-coin casting and bitwise hexagram calculations
- `reference.py` — reference-data loading and lookup
- `reading.py` — reading construction and passage selection
- `display.py` — interactive Rich terminal interface
- `main.py` — CLI entry point
- `hexagrams.json` — bilingual reference data for all 64 hexagrams
- `import.py` — one-off script for assembling the reference data
- `tests.py` — unit tests

The application separates casting mechanics, reference data, reading selection, and presentation.

### Running tests

```bash
python -m unittest discover -v
```

## Data attribution and licensing

The reference data in `hexagrams.json` is adapted from two sources licensed
under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

**Chinese texts:** [FateTown / ShengyuStudio I Ching dataset](https://github.com/shengyustudio/i-ching-hexagrams),
created for [FateTown](https://fatetown.com). Used for classical Chinese hexagram names, judgments (卦辞), and line
texts (爻辞).

**English translations:** [The Ask Yi I Ching, Edition 2 (v2.0.0)](https://github.com/manpoai/ask-yi-i-ching),
translated by manpo ([askyi.app](https://askyi.app)). Used for English judgments, line texts, and special passages.

**Modifications:** The datasets were merged by King Wen hexagram number, normalized into six-bit keys, and reorganized
into bottom-to-top line arrays. Chinese line labels were removed, and English translations were aligned with their
corresponding line positions.

Additional attribution and transformation details are included in `hexagrams.json` under `_meta`.

The underlying ancient Chinese *Zhouyi* text is public domain. The source datasets and modern English translations have
their own licensing terms. Attribution does not imply endorsement by the original creators.

**Code licensing:** No separate open-source license has been selected for the Python source code.

### Data attribution

Hexagram reference data is adapted
from [ShengyuStudio's I Ching dataset](https://github.com/shengyustudio/i-ching-hexagrams), created
for [FateTown](https://fatetown.com), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The data has been reformatted for this project, retaining the hexagram names, judgments (卦辞), and line texts (爻辞).
The classical *Zhouyi* texts are public domain, as noted by the source repository.
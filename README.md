# THE DAILY GLOBE — Saturday, 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Dimasapn-ai/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Dimasapn-ai/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

Entry for the make.fun bounty
[**Sum up 5 December's world news in one image**](https://make.fun/c/news-image-20261205)
($100, no entry fee).

## The image

`main.py` renders a newspaper front page — **THE DAILY GLOBE** — as a
1024×1024 PNG, summing up the world news of Saturday 5 December 2026:

- **Lead:** Iran's Revolutionary Guards say three oil tankers struck naval
  mines in the Strait of Hormuz overnight, exploding and catching fire.
- **Papua toll rises to 62** — police raise the death toll from riots
  across Indonesia's Papua region.
- **Fort Hood execution set for today** — Nidal Hasan due to face a firing
  squad at 1pm, the first US military execution since 1961.
- **King hosts the AI titans** — King Charles welcomes the heads of Nvidia,
  OpenAI and Anthropic to Buckingham Palace.
- **Gaza force "in a month"** — an international stabilisation force could
  enter Gaza in 30–60 days, the Board of Peace head tells AP.
- **Trump pardons Billie Holiday** — posthumous pardon for the jazz
  singer's 1947 drug conviction, made public on Friday.
- **Abby Choi: three get life** — Hong Kong court sentences her
  ex-husband and two former in-laws to life for her murder.
- **Also today:** Russia summons UK and French envoys; VP Sara Duterte
  testifies at her impeachment trial; Football Ferns beat Philippines 3-0;
  OpenAI revenue miss sparks an AI stock sell-off.

## How it works

Python 3 standard library only — no network, no clock, no randomness.
`main.py` contains an own 5×7 bitmap typeface, an own pixel canvas with
geometric pictograms per story, and an own PNG encoder (zlib/struct).
It writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `/output/`).

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Two runs produce byte-identical output (sha256 verified).

## License

MIT — see [LICENSE](LICENSE).

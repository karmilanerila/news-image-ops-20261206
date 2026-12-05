# The World in One Day — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?ref=h379tqrk)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/karmilanerila/news-image-ops-20261206/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?ref=h379tqrk)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/karmilanerila/news-image-ops-20261206/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?ref=h379tqrk)

A program that draws one newspaper-style front page summing up the
world news of **Sunday 6 December 2026** (UTC) as a single 1024×1024 PNG:
one lead story plus smaller stories, each naming its real source and
the date, with a small drawn scene per story.

## The page

- **Lead story** — U.S. F-16 down near the Strait of Hormuz, pilot
  rescued (Associated Press).
- **The World Today** — six stories with drawn scenes: hostages seized
  at Pakistan's Reko Diq mine (Reuters), tunnel fire kills 26 in China
  (Xinhua), Bolton jailed for six months (Associated Press), court lets
  the Fort Hood execution proceed (ABC News), Gambia votes as Barrow
  seeks a third term (Reuters), lava swallows a car as Kilauea erupts
  (ABC News).
- **In Brief** — ten more sourced one-liners, from Nvidia's delayed
  10-Q to Michael Caine's death at 93.

Every story was first reported by the named source and is specific,
dated 6 December 2026, and sourced on the page itself.

## How it works

`main.py` is pure Python standard library. It encodes the PNG by hand
(`zlib` + `struct`), sets the type from a built-in 5×7 bitmap font,
and draws every scene procedurally from rectangles, lines, circles and
polygons — no network, no randomness, no clock. Two runs produce a
byte-identical file.

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

## Competition

[Today's News in One Image: sum up Sunday 6 December 2026 in a single page](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?ref=h379tqrk) on make.fun — 10 places paid, judged pairwise on real,
dated and sourced stories, readability, even quality, hierarchy and
visual craft.

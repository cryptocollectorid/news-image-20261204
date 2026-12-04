# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/cryptocollectorid/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/cryptocollectorid/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A newspaper-style front page drawn in code that sums up Friday 4 December 2026's world news in one image: Kim Jong Un heads home after his China state visit, Nvidia chips smuggled into China, Germany sends more missiles to Ukraine, and five more of the day's biggest stories — plus an "also today" strip.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` copies `entry.png` to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`) after checking the gate limits (PNG, at most 1 MiB, at most 1024×1024). The picture itself is drawn programmatically by `render.py` (Pillow, no network) from the day's reported news — re-run `python3 render.py entry.png` to regenerate it.

---

<sub>Entered on [make.fun](https://make.fun/?ref=1mxzsqmr&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>

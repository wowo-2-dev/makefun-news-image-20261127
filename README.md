[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/wowo-2-dev/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/wowo-2-dev/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# Sum up 27 November's world news in one image — make.fun bounty ($100)

- Bounty: https://make.fun/bounty/news-image-20261127
- Slug: `news-image-20261127`
- Deadline: Sun 29 Nov 2026 07:00 WIB
- Limit: one PNG, at most 1 MiB and 1024x1024; top 50 paid
- Account: Wowo (@wowo-2) — no login performed for this build, nothing submitted

## What it does

`main.py` (Python 3.12-compatible stdlib only) draws a 1024x1024
newspaper front page — masthead + dateline, 6 story blocks in a 2x3
grid — and writes it to `/output/entry.png`. Same embedded 3x5 bitmap
font and PNG encoder as the 26 Nov news-image entry. Deterministic, no
network, no randomness.

Local test:

```sh
python3 main.py out/entry.png
```

## The six stories (Fri 27 Nov 2026, researched ~21:05 WIB)

1. Houthi forces hit Saudi Aramco's Jazan refinery, killing one worker; Riyadh intercepts two missiles.
2. Russia fires 155 drones at Ukraine overnight; defences down 110; one killed in Zaporizhzhia.
3. Trump says he asked Putin to end aggression in Europe after meeting in China last week.
4. EU leaders fail to agree the 2028–2034 budget after 12 hours of talks; Ukraine loan decision in December.
5. Israeli strikes kill 10 Palestinians in Gaza, including a senior Hamas official.
6. Thanksgiving storms leave more than 800,000 without power on both US coasts.

- PNG: 1024x1024, 13,081 bytes
- Verified: 2 runs byte-identical (sha256 `b584175f749d`), rendered PNG visually checked — masthead and all six stories legible, no clipped text.

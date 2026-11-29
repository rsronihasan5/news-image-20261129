# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/rsronihasan5/news-image-20261129/rank.svg)](https://make.fun/leaderboard/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/rsronihasan5/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A front page for one day's world news: **Sunday 29 November 2026**. Entered in the
make.fun bounty [Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129)
($100, top 50 share; result by 15 December 2026).

## What it is

`main.py` (Python 3.13, standard library only, no network) draws a light
newsprint front page — masthead, numbers strip, UTC timeline, 3 illustrated
leads, 10 illustrated cards, a pinned world map, a DATE CHECK box and a
24-item digest — and writes a deterministic 1024×1024 PNG to
`/output/entry.png`. Two runs produce byte-identical output.

**37 stories**, every one of them an event that happened, or was first
reported, on 29 November 2026. Stories from 26–28 November that dominated
the morning roundups — the Los Angeles quake, the Myanmar wedding strike,
the Davis Cup semi, the Taiwan elections, the Yemen hijack, the Ukraine
drone toll — are named in the DATE CHECK box as excluded, not passed off as
today's news. No verified 29 November story from Africa or Oceania was found
in time; none was invented. Sources for every story are in [STORIES.md](STORIES.md).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~34 KB)
```

## The day, in brief

- **Spain votes** in a snap general election: 38.6M voters, 350 seats, 176 to govern.
- **Netanyahu offers Eisenkot** the first turn as prime minister in a unity-government rotation.
- **Saudi defences** intercept a fresh Houthi drone and missile wave on Sunday.

## License

MIT. See [LICENSE](LICENSE).

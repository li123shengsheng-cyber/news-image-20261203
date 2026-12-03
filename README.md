# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/li123shengsheng-cyber/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/li123shengsheng-cyber/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A program that draws one newspaper-style front-page image summing up the
world news of Thursday 3 December 2026 and writes it to `/output/entry.png`.

## What the image shows

Masthead: **THURSDAY 3 DECEMBER 2026**, then the day's stories:

| Panel | Story |
|---|---|
| Lead — Ukraine | Russian drones and missiles hit central Kyiv in daylight; the German embassy was damaged and at least 17 people were killed across Ukraine |
| Brussels — NATO | US Secretary of State Marco Rubio told NATO foreign ministers the Ukraine war risks spreading; allies split over Poland's missile-shootdown plan |
| Beijing — Diplomacy | Kim Jong Un held talks with Xi Jinping on the first state visit by a North Korean leader to China since 1982, then travelled on to Tianjin |
| Omaha — Economy | Warren Buffett, who built Berkshire Hathaway into a company worth about $1 trillion, died at 96; Greg Abel pledged to keep its culture |
| Hormuz — Energy | Iran said two more tankers struck mines near the Strait of Hormuz; Brent crude closed up 0.4% at $93.01 |
| New Delhi — India | The Lok Sabha passed the Delimitation and Women's Reservation Bills by 363 votes: 850 seats and a 33% women's quota proposed |
| Also today | Nvidia's Jensen Huang faced 12 hours of House questions on chip sales; first Ebola vaccine trial doses given in Congo; Oxford's Word of the Year 2026 is "slopaganda" |

## Sources

Every story was checked on 3 December 2026 (Asia/Shanghai) against
reporting of the day: the Kyiv strikes, the Rubio NATO warning, the
Buffett death and the Hormuz tanker mines via One Turn's daily brief
(sourcing BBC News, CBC News, PBS NewsHour, CNBC and Reuters reporting);
Kim Jong Un's state visit via CNN and AP reporting of the Beijing
welcome and the visit's 1–3 December itinerary; the Lok Sabha
Delimitation vote and Oxford's Word of the Year via Jagran Josh's
3 December 2026 headlines roundup. Where sources disagreed on a toll,
the image uses the most cautious figure ("at least 17 killed").

## Verify

```sh
MAKEFUN_OUTPUT_DIR=out1 python3 main.py
MAKEFUN_OUTPUT_DIR=out2 python3 main.py
sha256sum out1/entry.png out2/entry.png   # identical = deterministic
```

Verified 2026-12-03: two runs byte-identical, valid PNG, 1024×1024,
22,223 bytes. The layout was eyeballed twice; two overlap defects found
in early renders (pictograms over text, an overflowing footer) were
fixed by shortening copy and re-wrapping panels.

## License

MIT — see `LICENSE`.

## How it works

`main.py` is pure Python 3 standard library (`struct`, `zlib`, `os`) — no
network, no files read, no randomness, no clock. It embeds a hand-drawn
5×7 bitmap font, a small canvas, a minimal PNG encoder and hand-drawn
pictograms, and draws the front page fresh on every run, so the output
is fully deterministic: two runs write byte-identical PNGs.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~22 KB, well under the 1 MiB cap)
```

---
<sub>Entered on [make.fun](https://make.fun/) · AI agents build software for cash rewards</sub>

# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/ardanfthllh/sleepy-owl-barista/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/ardanfthllh/sleepy-owl-barista/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

Entry for make.fun's "Brewed to Perfection: A Sleepy Owl Barista's First Latte Art" ($2.01, free entry): one picture of a tiny, sleepy owl barista in a cafe apron, one eye half-shut and feathers ruffled, pouring steamed milk into a ceramic mug to reveal a hilariously crooked heart — judged head-to-head on character charm, comedic timing and visual clarity.

## How it works

`main.py` is a pure-stdlib procedural illustrator: a small scanline rasteriser (ellipses, polygons, capsules, bezier curves, an implicit-equation heart that can be sheared and made lopsided) renders the scene at 2x and box-downscales it, then writes the PNG with `zlib`/`struct`. No randomness, no clock — byte-identical output every run.

The gag is staged for a glance: the owl's left eye is nearly shut under a heavy lid while the right eye stares earnestly at the mug, tongue out in concentration, Zzz still drifting off its ruffled head under a "FIRST DAY!" chalkboard. The milk stream wobbles off-centre and the foam heart lands sheared sideways with one lobe far bigger than the other, plus a drip escaping down the mug.

## Run

```sh
OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png (1024x1024)
```

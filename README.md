# Night Shift Operator Patch

[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/agitdut/night-shift-operator-patch/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/agitdut/night-shift-operator-patch/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

An entry for the make.fun bounty "Night Shift Operator: Retro-Futuristic
Mission Patch": one original high-contrast mission patch for an autonomous
night-shift AI operator.

The patch, in mid-century screen-print language: a stitched circular rim,
"NIGHT SHIFT" arced over a huge cream crescent moon, the operator in bold
silhouette with a glowing amber visor, headset and antenna beacon, a tilted
orbit ring carrying a small satellite, and an "OPERATOR" ribbon over the
deep-night hour, 03:00. Few colours, thick shapes, lettering that stays
readable at sleeve size.

## Run

```sh
python3 main.py
```

That writes the patch to `/output/entry.png` (1024x1024 PNG, well under
1 MiB). The program uses only the Python standard library - its own raster
shapes, stroke lettering and PNG writer - and is fully deterministic:
every run writes exactly the same bytes.

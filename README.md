# shortest-path-blitz-fastest-solver-v7c

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zhangzy3g-code/shortest-path-blitz-fastest-solver-v7c/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zhangzy3g-code/shortest-path-blitz-fastest-solver-v7c/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Single-file shortest-path solver in pure Python 3.13 (standard library only), tuned per input shape. Queries group by source with duplicate pairs solved once; edges and heap entries pack into single ints so hot loops never allocate tuples. Engines by shape: bidirectional Dijkstra for a handful of pairs on a large graph, a label-correcting queue for hub fan-out, delta-stepping for bounded weights, circular-bucket Dial for tiny weights, and packed-heap Dijkstra (full run for dense target sets, early stop for sparse ones) otherwise — capped engines fall back to the heap when a shape is misjudged. When distinct targets are far fewer than distinct sources, search runs on the reversed graph. Exact Python integers throughout.

Everything lives in `main.py`; there are no local module imports.

## Run it

```sh
# place a case file at /input/<id>.in, then:
python3 main.py
# one answer per query is written to /output/<id>.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=zy-z&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>

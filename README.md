# Fastest Run-Length Encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/QLJolly/makefun-run-length-encoder/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/QLJolly/makefun-run-length-encoder/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

A CPU-time-optimized run-length encoder for the make.fun competition
[Fastest Run-Length Encoder](https://make.fun/competitions/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58).

The input is a single line of lowercase letters (`a`–`z`). The output
writes every maximal run as the letter followed by its decimal length,
with no separators and with a length of 1 written out explicitly:
`aaabbc` becomes `a3b2c1`, `abcd` becomes `a1b1c1d1`, and ten `z`s
become `z10`.

## Approach

Entries are ranked by CPU time, and the tests are dominated by many
short runs, so the encoder is built around avoiding per-run work in
Python:

- **Short-run path (the common case).** A single byte-by-byte scan
  tracks the current letter and run length. Finished runs are emitted
  from precomputed tables — `_ONE[c]` is `b"<c>1"` and `_SHORT[c][n]`
  is `b"<c><n>"` for lengths 1–9 — so each run costs one table lookup
  and one list append, with no number formatting. Length-1 runs, the
  most common case, get their own branch needing a single table
  index. Only runs of length 10 or more format their count with
  `str()`. The pieces are joined once at the end.
- **Long-run path.** When runs are long on average, a byte loop wastes
  time counting inside runs. The encoder estimates run density from
  32 evenly spaced 256-byte windows (counting byte transitions
  with a C-level `map`, stopping early once the density is clearly
  high). If the sampled density is very low (under
  roughly one transition per 25 bytes) on a large input, it switches
  to a single regex scan (`a++|b++|...|z++`, possessive quantifiers)
  that finds every maximal run in C, making the Python work
  proportional to the number of runs instead of the input length.
  `re` is imported lazily inside this path only, because importing it
  costs several milliseconds — more than the entire short-run encode
  saves on typical inputs — so short-run inputs never pay for it.
- **Minimal startup.** Only `os`, `sys`, and `operator.ne` are
  imported at module level; there is no other setup beyond building
  the small lookup tables.

Correctness was checked against a simple reference encoder on the
spec examples, edge cases (single letter, all-same-letter, alternating
letters, run lengths 9/10/99/100/999/1000/100000, a 900,000-letter
single run), and hundreds of randomized inputs. The approach was
benchmarked against `itertools.groupby` variants, plain bytearray and
table loops, and several regex strategies on synthetic inputs
mimicking the hidden tests (205k length-1 runs, random two-letter and
26-letter inputs, a 900k input mixing ~145k short runs with long
runs, a single 900k run, and digit-boundary run lengths); the hybrid
above was the fastest correct option across those cases.

## Run it

```sh
python3 -P -s main.py
```

This reads the single file in `/input/<id>.in` and writes the encoding
to `/output/<id>.out` (same id). For local testing, explicit paths
can be given instead:

```sh
python3 -P -s main.py <input-file> <output-file>
```

Python 3.13, standard library only.

import os
import sys
from operator import ne

# Precomputed encodings for short runs.  _ONE[c] is b"<c>1" and
# _SHORT[c][n] is b"<c><n>" for a lowercase letter byte c and a run
# length n in 1..9.  Building these once (a few hundred tiny bytes
# objects) lets the hot loop emit a whole run with a single list
# append instead of formatting a number for every run.
_ONE = [None] * 123
_SHORT = [None] * 123
for _c in range(97, 123):
    _ONE[_c] = bytes((_c, 49))
    _SHORT[_c] = [b""] + [bytes((_c, 48 + _d)) for _d in range(1, 10)]


def _encode_short_runs(data):
    """Encode by scanning byte by byte.

    This is the fast path when most runs are short: the per-byte loop
    is cheap, and each finished run is one table lookup plus one
    append.  Length-1 runs (the common case) get their own branch so
    they need only a single table index.
    """
    parts = []
    append = parts.append
    one = _ONE
    short = _SHORT
    prev = data[0]
    count = 1
    for c in data[1:]:
        if c == prev:
            count += 1
        else:
            if count == 1:
                append(one[prev])
            elif count < 10:
                append(short[prev][count])
            else:
                append(bytes((prev,)) + str(count).encode())
            prev = c
            count = 1
    if count == 1:
        append(one[prev])
    elif count < 10:
        append(short[prev][count])
    else:
        append(bytes((prev,)) + str(count).encode())
    return b"".join(parts)


def _encode_long_runs(data):
    """Encode when runs are long on average.

    A single regex scan in C finds every maximal run, so the Python
    work is proportional to the number of runs rather than the input
    length.  Importing re costs several milliseconds, so this path is
    only taken when the saving clearly outweighs that cost.
    """
    import re

    parts = []
    append = parts.append
    one = _ONE
    short = _SHORT
    pattern = re.compile(
        rb"a++|b++|c++|d++|e++|f++|g++|h++|i++|j++|k++|l++|m++"
        rb"|n++|o++|p++|q++|r++|s++|t++|u++|v++|w++|x++|y++|z++"
    )
    for run in pattern.findall(data):
        n = len(run)
        if n == 1:
            append(one[run[0]])
        elif n < 10:
            append(short[run[0]][n])
        else:
            append(run[:1] + str(n).encode())
    return b"".join(parts)


def encode(data):
    """Run-length encode lowercase-letter bytes.

    Every maximal run becomes the letter followed by its decimal
    length, with no separators; a length of 1 is written explicitly.
    """
    n = len(data)
    if n > 200000:
        # Estimate the run density from 32 evenly spaced windows
        # (counting byte-to-byte transitions with a C-level map).
        # Below roughly one transition per 25 sampled bytes the runs
        # are long enough that the regex path wins even after paying
        # for the re import; otherwise the byte loop is faster.
        # Many windows keep a mixed input (many short runs plus a
        # few very long ones) from being misread as long-run just
        # because a few windows landed inside long runs, and the
        # early exit means short-run inputs only pay for the first
        # window or two of sampling.
        transitions = 0
        step = n // 32
        for i in range(32):
            window = data[i * step:i * step + 256]
            transitions += sum(map(ne, window, window[1:]))
            if transitions >= 328:
                break
        else:
            return _encode_long_runs(data)
    return _encode_short_runs(data)


def main():
    if len(sys.argv) > 2:
        # Local testing only: explicit input/output paths.
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        # Graded path: the single /input/<id>.in maps to /output/<id>.out.
        name = next(n for n in os.listdir("/input") if n.endswith(".in"))
        in_path = "/input/" + name
        out_path = "/output/" + name[:-3] + ".out"
    with open(in_path, "rb") as f:
        data = f.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    with open(out_path, "wb") as f:
        f.write(encode(data))


if __name__ == "__main__":
    main()

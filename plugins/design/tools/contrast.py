#!/usr/bin/env python3
"""WCAG contrast between colours.

  python3 contrast.py "#FFFFFF" "#1A73E8"          # one pair
  python3 contrast.py "#FFF" "#1A73E8" "#F5B700"   # first colour against each other one
Prints the ratio and AA/AAA pass for normal text (4.5/7) and large text ≥24px or bold ≥19px (3/4.5).
"""
import sys


def rgb(c):
    c = c.strip().lstrip("#")
    if len(c) in (3, 4):
        c = "".join(x * 2 for x in c[:3])
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lum(c):
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = map(f, rgb(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or "-h" in a:
        print(__doc__); sys.exit(0)
    for other in a[1:]:
        r = ratio(a[0], other)
        ok = lambda t: "✓" if r >= t else "✗"
        print(f"{a[0]} on {other}: {r:.2f}:1   text AA {ok(4.5)} AAA {ok(7)}   large AA {ok(3)} AAA {ok(4.5)}")

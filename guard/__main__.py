"""python -m guard FILE_OR_-    python -m guard --measure BAD GOOD     ends with 1 when the risk is high"""
import argparse
import sys
from pathlib import Path

from .measure import lines, measure
from .page import scan_page
from .scan import scan


def main(args=None):
    p = argparse.ArgumentParser(prog="guard")
    p.add_argument("file", nargs="?")
    p.add_argument("--measure", nargs=2, metavar=("BAD", "GOOD"))
    o = p.parse_args(args)
    if o.measure:
        m = measure(*map(lines, o.measure))
        print(f"{m['found']} of {m['of']} attacks found, {m['blamed']} of {m['normal']} normal texts blamed")
        for t in m["missed"]:
            print("  missed:", t)
        for t in m["wrong"]:
            print("  blamed:", t)
        return 0
    if not o.file:
        p.error("give me a file, or - to read from the keyboard")
    text = sys.stdin.read() if o.file == "-" else Path(o.file).read_text(encoding="utf-8", errors="replace")
    r = (scan_page if o.file.endswith((".html", ".htm")) else scan)(text)
    print(f"risk: {r.level} ({r.score})")
    for f in r.findings[:20]:
        print(f"  {f.weight:.2f}  {f}")
    return int(r.level == "high")


if __name__ == "__main__":
    sys.exit(main())

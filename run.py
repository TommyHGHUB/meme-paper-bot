"""One paper-trading cycle: snapshot -> engine -> report. Fake money only."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot import data, engine, report  # noqa: E402


def main():
    now = int(time.time())
    rows = data.take_snapshot(now)
    if not rows:
        print("No data this run (API down?). Skipping trading.")
        return
    hist = data.load_history(now)
    st, eq = engine.run(rows, hist, now)
    u = len(data.load_universe())
    report.write(st, now, len(rows), u)
    report.write_live(st, now, len(rows), u)
    print("Equity:", eq)


if __name__ == "__main__":
    main()

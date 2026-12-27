"""Offline recording index experiment. Python 3.9+, no network or device I/O."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

# Main streams 2-5, followed by their Fluent streams. Complete blocks per hour.
RATES = (2222, 2222, 5486, 2210, 195, 199, 198, 194)


def due(previous, current, handle, count, interval):
    """Called only after a successful uncached append, with accepted timestamps."""
    if count % 64 == 0:
        return True
    if not interval:
        return False
    old = (previous % 3600 + handle) // interval
    new = (current % 3600 + handle) // interval
    return old != new


def replay(rate, handle, interval, hours=2):
    """Suppress periodic sync, assume successful writes and rotate hourly."""
    peak = calls = 0
    for _ in range(hours):
        previous = published = count = 0
        for second in range(1, 3601):
            while count < second * rate // 3600:
                count += 1
                if due(previous, second, handle, count, interval):
                    published = second
                    calls += 1
                previous = second
            peak = max(peak, second - published)
    return peak, calls


def summarize(path):
    groups = defaultdict(list)
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            key = row['build'], row['channel'], row['quality']
            groups[key].append(int(row['lag_seconds']))
    print('Measured samples (seconds)')
    print('build channel quality count median peak')
    for key, values in sorted(groups.items()):
        print(*key, len(values), median(values), max(values))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--interval', type=int, default=8, help='bucket width in seconds')
    parser.add_argument('--rates', type=int, nargs=8, default=RATES,
                        help='eight completed 512 KiB block counts per hour')
    args = parser.parse_args()
    if not 1 <= args.interval <= 3600 or not all(0 < r <= 100000 for r in args.rates):
        parser.error('interval must be 1..3600, each block count 1..100000')
    summarize(Path(__file__).parent / 'data' / 'index-lag.csv')
    print('\nModeled peak lag (seconds) and supplemental flush requests over two hours')
    for width in (0, args.interval):
        results = [replay(rate, i + 2, width) for i, rate in enumerate(args.rates)]
        print('bucket', width or 'off', 'peaks', [p for p, _ in results],
              'requests', sum(n for _, n in results))


if __name__ == '__main__':
    main()

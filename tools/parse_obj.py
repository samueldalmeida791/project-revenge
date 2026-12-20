#!/usr/bin/env python3
"""Parse Payback .Obj model files (custom text-based format).

Format: one integer per line, CRLF line endings.
Line 0 = magic (1001). Some lines are texture name strings.
Structure of the integer arrays is TBD — this dumps the raw structure.

Usage:
    python3 tools/parse_obj.py <model.Obj>
"""
import sys


def parse_obj(path):
    with open(path, 'rb') as f:
        text = f.read().decode('latin1')
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    
    magic = None
    strings = []
    integers = []
    
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if i == 0:
            magic = int(stripped)
            continue
        try:
            integers.append((i, int(stripped)))
        except ValueError:
            strings.append((i, stripped))
    
    return {
        'magic': magic,
        'integers': integers,
        'strings': strings,
        'total_lines': len(lines),
    }


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    result = parse_obj(sys.argv[1])
    print(f"Magic: {result['magic']}")
    print(f"Total lines: {result['total_lines']}")
    print(f"Integers: {len(result['integers'])}")
    print(f"Strings: {len(result['strings'])}")
    if result['strings']:
        print(f"\nString lines:")
        for line_no, s in result['strings']:
            print(f"  Line {line_no}: {s!r}")
    print(f"\nFirst 30 integers:")
    for line_no, val in result['integers'][:30]:
        print(f"  Line {line_no}: {val}")


if __name__ == '__main__':
    main()

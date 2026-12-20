#!/usr/bin/env python3
"""Parse Payback .phrases files into JSON.

Format: plain text, `# [phrase number] = "[text]"` per line.
`#` lines are comments. Phrase IDs are integers.

Usage:
    python3 tools/extract_phrases.py <input.phrases> [output.json]
"""
import json
import re
import sys

PHRASE_RE = re.compile(r'^(\d+)\s*=\s*"(.*)"$')


def parse_phrases(path):
    phrases = {}
    comments = []
    with open(path, 'r', encoding='latin1') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line:
                continue
            if line.startswith('#'):
                comments.append(line)
                continue
            m = PHRASE_RE.match(line)
            if m:
                pid = int(m.group(1))
                text = m.group(2)
                phrases[pid] = text
    return {'phrases': phrases, 'comments': comments}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else inp + '.json'
    result = parse_phrases(inp)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"Parsed {len(result['phrases'])} phrases -> {out}")


if __name__ == '__main__':
    main()

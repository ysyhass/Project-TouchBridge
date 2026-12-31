#!/usr/bin/env python3
"""Check host binder tables against a device dump from scripts/oneui51/aidl_codes.py.

Every table entry (interface, method, code, signature) must appear in the dump with the same code and
signature. Missing or different entries are reported and the exit status is 1.

Usage: python3 check-host-tables.py DUMP TABLE [TABLE ...]
DUMP lines: interface<TAB>method<TAB>code<TAB>signature<TAB>jar
TABLE lines: '#' comments, then 'interface method code signature' (signature has no spaces).
"""
import sys


def read_dump(path):
    found = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 4:
                continue
            found.setdefault((p[0], p[1]), set()).add((int(p[2]), p[3]))
    return found


def read_table(path):
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        p = line.split(None, 3)
        yield (p[0], p[1]), int(p[2]), p[3].strip()


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    dump = read_dump(sys.argv[1])
    failed = False
    for table in sys.argv[2:]:
        total = bad = 0
        for key, code, sig in read_table(table):
            total += 1
            if key not in dump:
                bad += 1
                print(f"{table}: MISSING {key[0]} {key[1]}")
            elif (code, sig) not in dump[key]:
                bad += 1
                print(f"{table}: DIFFERS {key[0]} {key[1]} table={code} {sig} device={sorted(dump[key])}")
        print(f"{table}: {total} entries, {total - bad} match, {bad} bad")
        failed |= bad > 0
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

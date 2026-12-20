#!/usr/bin/env python3
"""Extract files from a Payback Amiga CD data track (MODE1/2352 -> ISO9660).

Usage:
    python3 tools/extract_iso.py <track01.bin> <output_dir>

Reads a raw MODE1/2352 CD data track, strips the 16-byte sector headers,
and extracts the ISO9660 filesystem to the output directory.
"""
import os
import struct
import sys

SECTOR_SIZE = 2352
USER_DATA_OFFSET = 16
USER_DATA_SIZE = 2048


class ISO9660:
    def __init__(self, iso_path):
        self.f = open(iso_path, 'rb')
        self.sector_size = 2048
        self._read_pvd()

    def _read_pvd(self):
        self.f.seek(16 * self.sector_size)
        pvd = self.f.read(self.sector_size)
        if pvd[0:6] != b'\x01CD001':
            raise ValueError(f"Not an ISO9660 PVD: {pvd[0:7].hex()}")
        self.volume_name = pvd[40:72].decode('ascii').strip()
        root_record = pvd[156:156 + 34]
        self.root_lba = struct.unpack('<I', root_record[2:6])[0]
        self.root_size = struct.unpack('<I', root_record[10:14])[0]

    def _read_dir_record(self, data, offset):
        length = data[offset]
        if length == 0:
            return None, offset + 1
        record = data[offset:offset + length]
        extent_lba = struct.unpack('<I', record[2:6])[0]
        data_length = struct.unpack('<I', record[10:14])[0]
        flags = record[25]
        name_len = record[32]
        name = record[33:33 + name_len]
        if name_len == 1 and name[0] == 0:
            name = '.'
        elif name_len == 1 and name[0] == 1:
            name = '..'
        else:
            name = name.decode('ascii', errors='replace')
            if ';' in name:
                name = name.split(';')[0]
        is_dir = bool(flags & 0x02)
        return {'name': name, 'lba': extent_lba, 'size': data_length,
                'is_dir': is_dir}, offset + length

    def list_dir(self, lba, size):
        self.f.seek(lba * self.sector_size)
        data = self.f.read(size)
        offset = 0
        entries = []
        while offset < len(data):
            record, offset = self._read_dir_record(data, offset)
            if record is None:
                offset = ((offset // self.sector_size) + 1) * self.sector_size
                continue
            if record['name'] in ('.', '..'):
                continue
            entries.append(record)
        return entries

    def read_file(self, lba, size):
        self.f.seek(lba * self.sector_size)
        return self.f.read(size)

    def walk(self, lba=None, size=None, prefix=''):
        if lba is None:
            lba, size = self.root_lba, self.root_size
        entries = self.list_dir(lba, size)
        results = []
        for e in entries:
            path = prefix + e['name']
            results.append((path, e))
            if e['is_dir']:
                results.extend(self.walk(e['lba'], e['size'], path + '/'))
        return results


def bin_to_iso(bin_path, iso_path):
    """Strip MODE1/2352 headers to get a raw ISO9660 image."""
    with open(bin_path, 'rb') as fin, open(iso_path, 'wb') as fout:
        sector_num = 0
        while True:
            fin.seek(sector_num * SECTOR_SIZE)
            sector = fin.read(SECTOR_SIZE)
            if len(sector) < SECTOR_SIZE:
                break
            fout.write(sector[USER_DATA_OFFSET:USER_DATA_OFFSET + USER_DATA_SIZE])
            sector_num += 1
    return sector_num


def sanitize_path(name):
    """Make a filename safe for the host filesystem."""
    return name.replace('..', '_').replace('/', '_').replace('\\', '_')


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    bin_path, out_dir = sys.argv[1], sys.argv[2]
    iso_path = '/tmp/track01_temp.iso'

    print(f"Extracting ISO from {bin_path}...")
    sectors = bin_to_iso(bin_path, iso_path)
    print(f"  {sectors} sectors -> {iso_path}")

    iso = ISO9660(iso_path)
    print(f"Volume: {iso.volume_name}")

    entries = iso.walk()
    print(f"Total entries: {len(entries)}")

    os.makedirs(out_dir, exist_ok=True)
    count = 0
    for path, e in entries:
        if e['is_dir']:
            os.makedirs(os.path.join(out_dir, path), exist_ok=True)
            continue
        data = iso.read_file(e['lba'], e['size'])
        safe_path = os.path.join(out_dir, *[sanitize_path(p) for p in path.split('/')])
        os.makedirs(os.path.dirname(safe_path), exist_ok=True)
        with open(safe_path, 'wb') as f:
            f.write(data)
        count += 1
        if count % 200 == 0:
            print(f"  Extracted {count} files...")

    print(f"Done. Extracted {count} files to {out_dir}")
    os.unlink(iso_path)


if __name__ == '__main__':
    main()

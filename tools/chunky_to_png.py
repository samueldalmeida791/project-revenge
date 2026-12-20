#!/usr/bin/env python3
"""Convert Payback .chunky textures to PNG using the Payback.col palette.

.chunky files are raw 8bpp pixel data (1 byte = 1 palette index).
Payback.col is an IFF ILBM file whose CMAP chunk holds 256 RGB triplets.

Usage:
    python3 tools/chunky_to_png.py <texture.chunky> <payback.col> <output.png> [width] [height]

If width/height are omitted, auto-detects from file size:
    4096   -> 64x64
    81920  -> 256x320
    245760 -> 512x480
    32768  -> 256x128
    65536  -> 256x256
"""
import struct
import sys

# Minimal PNG writer (no external deps)
import zlib


def write_png(path, width, height, rgb_rows):
    """Write an 8-bit RGB PNG. rgb_rows = list of rows, each row = list of (r,g,b)."""
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        c += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    raw = b''
    for row in rgb_rows:
        raw += b'\x00'  # filter type 0
        for r, g, b in row:
            raw += bytes([r, g, b])

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


def read_palette_col(path):
    """Extract 256 RGB colors from an IFF ILBM .col file's CMAP chunk."""
    with open(path, 'rb') as f:
        data = f.read()
    if data[:4] != b'FORM':
        raise ValueError('Not an IFF FORM file')
    # Walk IFF chunks
    offset = 12  # Skip FORM header + type
    while offset < len(data) - 8:
        chunk_id = data[offset:offset + 4]
        chunk_size = struct.unpack('>I', data[offset + 4:offset + 8])[0]
        chunk_data = data[offset + 8:offset + 8 + chunk_size]
        if chunk_id == b'CMAP':
            colors = []
            for i in range(0, min(chunk_size, 768), 3):
                r, g, b = chunk_data[i], chunk_data[i + 1], chunk_data[i + 2]
                # Amiga uses 8-bit RGB; scale to full range if needed
                colors.append((r, g, b))
            return colors
        offset += 8 + chunk_size + (chunk_size & 1)  # word-align
    raise ValueError('No CMAP chunk found')


def auto_dims(size):
    known = {
        4096: (64, 64),
        81920: (256, 320),
        245760: (512, 480),
        32768: (256, 128),
        65536: (256, 256),
        64000: (320, 200),
        196608: (512, 384),
        307200: (640, 480),
    }
    return known.get(size)


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    chunky_path, col_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(chunky_path, 'rb') as f:
        pixels = f.read()

    palette = read_palette_col(col_path)
    if len(palette) < 256:
        palette = palette + [(0, 0, 0)] * (256 - len(palette))

    if len(sys.argv) >= 6:
        width, height = int(sys.argv[4]), int(sys.argv[5])
    else:
        dims = auto_dims(len(pixels))
        if dims is None:
            print(f"Unknown size {len(pixels)}. Specify width and height.")
            sys.exit(1)
        width, height = dims

    if width * height != len(pixels):
        print(f"Size mismatch: {width}x{height}={width*height} != {len(pixels)}")
        sys.exit(1)

    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            idx = pixels[y * width + x]
            row.append(palette[idx])
        rows.append(row)

    write_png(out_path, width, height, rows)
    print(f"Wrote {out_path} ({width}x{height})")


if __name__ == '__main__':
    main()

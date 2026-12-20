# Payback (Amiga, 2001) — File Format Report

## Source

- **Amiga CD** (`Payback (Europe)`, Track 01 = ISO9660 data, Tracks 02–16 = Red Book audio)
- **Update 7** (`PaybackUpdate7.lha` from Aminet / Apex Designs)
- Extracted to `extracted/cd/` (1777 files) and `extracted/update7/` (366 files)

## Inventory Summary

| Type | Count | Total Size |
|------|------:|-----------:|
| `.chunky` textures | 1000 | 4.2 MB |
| `.Obj` models | 143 | 1.2 MB |
| `.phrases` text | 132 | 1.0 MB |
| Sounds (raw) | 74 | 848 KB |
| Amiga HUNK executables | 11 | 4.0 MB |
| `.map` level data | 8 | 2.0 MB |
| Amiga `.info` icons | 60 | 160 KB |
| Object textures | 20 | 564 KB |
| Guide docs | 23 | 338 KB |
| IFF ILBM palette | 1 | 816 B |
| Intro video + audio | 2 | 24 MB |
| **Total** | **2143** | **46.3 MB** |

---

## Executables (Amiga HUNK)

**Files:** `Payback.exe`, `PaybackWOS.exe`, `PaybackSetup.exe`, `MapEditor.exe`, `Installer`

**Format:** Amiga HUNK executable (m68k). First longword = `0x000003F3` (1011), the
`HUNK_HEADER` marker recognized by `file(1)` as "AmigaOS loadseg()ble executable".

| File | Size (CD) | Size (Update 7) |
|------|----------:|----------------:|
| Payback.exe | 691,488 | 1,231,948 |
| PaybackWOS.exe | — | 1,281,908 |
| PaybackSetup.exe | 26,980 | 24,244 |
| MapEditor.exe | 298,180 | 263,116 |
| Installer | 154,804 | — |

`PaybackWOS` = WorkbenchOS / WarpOS variant (PPC native?).

---

## Textures (`.chunky`)

**Files:** 1000 files in `CubeTextures/`, `ObjectTextures/`, `Backgrounds/`, `effecttextures/`

**Format:** Raw 8bpp pixel data, no header. 4096 bytes = **64×64 pixels** (1 byte = 1 palette
index). Larger variants: 81920 bytes = 256×320, 245760 bytes = 512×480 (`Clouds.chunky2`).

Pixel values are palette indices into `Payback.col` (IFF ILBM CMAP chunk).

---

## Models (`.Obj`)

**Files:** 143 files in `Objects/Scenery/`, `Objects/Vehicles/`, `Objects/Weapons/`, `Objects/Doors/`, `Objects/Options/`

**Format:** Custom **text-based** format. One integer per line, CRLF line endings.

```
 1001        <- magic/version?
 1           <- ?
 29 -26 61   <- vertex/group data (groups of ~6 ints)
 0 0 -28 69
...
Shine.All   <- texture reference (string on its own line)
```

Line 0 = `1001` (magic). Line 123 = texture name (e.g. `Shine.All`). Remaining lines are
integer arrays — vertices, normals, face indices, etc. Structure TBD.

---

## Maps (`.map`, `.vehicles`, `.mini`, `.thumb`, `.route`)

**Files:** `Maps/0.map`, `Maps/2.map` (Update 7 campaign levels), `UserMaps/*.map` (community maps)

**`.map`**: Binary, ~275 KB. Starts with `FF 00 00 00 01 00 00 00`. Structured binary
(level geometry, object placements, lighting).

**`.vehicles`**: 100–120 bytes binary. First BE long = `1` (count?). Array of vehicle entries.

**`.mini`**: 4225 bytes — minimap image data.

**`.thumb`**: 65536 bytes = 256×256 8bpp thumbnail.

**`.route`**: 276480 bytes — vehicle route/path data.

---

## Phrases (`.phrases`)

**Files:** 132 files in `Phrases/`, 13 languages (English, Deutsch, Français, Español,
Italiano, Svenska, Czech, Slovensko, Srpski, Nederlands, Norsk, Polski, Slovak, Suomi)

**Format:** **Plain text**, `# [phrase number] = "[text]"` per line. `#` = comment.

```
# [phrase number] = "[text]"

# The first few phrases in this file are glued together to make a sentence
123 = "Hello"
456 = "world"
```

Trivially parseable. Prefix numbers: `00`, `01`, `10`, `11`, `20`, `21`, `Global`.

---

## Sounds

**Files:** 74 files in `Sounds/` (no extension)

**Format:** Raw binary audio, no header. Likely 8-bit PCM or Amiga 4-bit ADPCM at a fixed
sample rate. Sizes vary (210 B – 57 KB). Needs sample rate/channels determination.

---

## Palettes & Color

**`Payback.col`** (816 B): **IFF ILBM** file (`FORM` → `ILBM` → `CMAP` chunk).
CMAP chunk = 256 RGB triplets (768 bytes) + IFF headers.

**`Alpha.256`** (720,896 B = 256 × 2816): Sequential byte ramp `08 01 02 03 ...`.
Likely 256 alpha levels × 2816-byte lookup table.

**`ObjectTextures/Cardef.*`** (32,768 B each): 256×128 8bpp car body textures in 9 colors
(black, blue, green, orange, red, silver, white, yellow + default).

---

## Icons & UI Images

**`TitleScreen`** variants: 64000 B (raw), 81920 B (medium), 196608 B (W3D), 307200 B (big).
**`Icons/`**: `bigpager.N` (112 B frames), `Blob.N`, `Siren.N` (208 B frames),
`You.cN` (160 B frames), `mobile`/`pager`/`phone` (1216 B), `LoadingPiece2` (256 B).

All raw pixel data, dimensions vary. Need dimension/palette analysis.

---

## Videos

**`Videos/intro.video`** (23.6 MB) + **`Videos/intro.audio`** (623 KB): Custom video format.
Header analysis needed. Likely Amiga animation format (ANIM?) or custom codec.

---

## Config & Scripts

**`.size` files** (4 B each): Expected file size checksums (`startup.size`, `map.size`,
`lighting.size`, `map_reload.size`, `ReloadObjectTextures.size`).

**`InstallPayback-*` / `UpdatePayback-*`**: Amiga ARexx/scripts, plain text starting
`; $VER: Payback Install Version`.

**`.CubeTextureList` / `.CubeTextureRemapList`**: Texture atlas index/remap tables.

**`.library` files**: `lowlevel.library` (6920 B), `iff.library` (3160 B) — Amiga shared libraries.

**`.info` files**: Amiga Workbench DiskObject icons (standard format).

---

## CD Audio (Tracks 02–16)

Red Book audio, 15 tracks. Track assignments (from re-payback docs):

| Track | Content |
|------:|---------|
| 2–7, 9–12, 14–16 | Radio music (Limo, Taxi, Vapour, Pug, Mundaneo, etc.) |
| 8 | Level/Game Complete + radio |
| 13 | All menus |

Can be ripped to WAV/FLAC from the `.bin` tracks.

---

## Decoded Cleanly

- ISO9660 filesystem extraction (CD Track 01)
- LHA archive extraction (Update 7)
- `.phrases` text files (plain text)
- Installer scripts (plain text)
- `.info` icons (standard Amiga format)
- `Payback.col` (IFF ILBM — standard)

## Needs Further RE

- `.Obj` model format (text-based, structure TBD)
- `.map` binary level format
- `.chunky` texture dimensions/palette mapping (partially known: 64×64 8bpp)
- Sound format (raw PCM vs ADPCM, sample rate)
- Icon/UI image dimensions
- Intro video format
- `.vehicles`, `.mini`, `.route` binary structures
- HUNK executable disassembly (m68k)

#!/usr/bin/env python3
"""Replace one file inside an "Event Horizon" GRF 0x300 archive, append-only.

usage: grf_replace.py ARCHIVE.grf "data\\path\\inside.ext" NEWFILE

Layout handled: 46-byte header (u64 table offset at byte 30, relative to byte 46;
u32 entry count at 38; u32 version 0x300 at 42); file table at the end of the archive:
u32 0, u32 compressed size, u32 real size, zlib(entries); each entry is
name\\0, u32 compressed, u32 compressed-aligned (padded to 8), u32 real size, u8 flags, u64 offset.

The new compressed data and a new table are appended after the current end of the archive,
then the header's table offset is updated. Existing bytes are not modified apart from those
8 header bytes, so the old data and old table remain as unused space.
"""
import os, struct, sys, zlib

def read_table(f):
    f.seek(0)
    h = f.read(46)
    if not h.startswith(b"Event Horizon"):
        raise SystemExit("not an Event Horizon GRF")
    off = struct.unpack("<Q", h[30:38])[0]
    cnt, ver = struct.unpack("<II", h[38:46])
    if ver != 0x300:
        raise SystemExit("unsupported version %#x" % ver)
    f.seek(off + 46)
    pad, csz, usz = struct.unpack("<III", f.read(12))
    raw = zlib.decompress(f.read(csz))
    if len(raw) != usz:
        raise SystemExit("table size mismatch")
    ents, p = [], 0
    while p < len(raw):
        e = raw.index(b"\0", p)
        name = raw[p:e]
        p = e + 1
        c, ca, u, fl, o = struct.unpack("<IIIBQ", raw[p:p + 21])
        p += 21
        ents.append([name, c, ca, u, fl, o])
    if len(ents) != cnt:
        raise SystemExit("entry count mismatch: header %d, table %d" % (cnt, len(ents)))
    return h, ents, pad

def read_entry(f, e):
    """Decompressed contents of entry e (from read_table) of the open archive f."""
    f.seek(46 + e[5])
    raw = zlib.decompress(f.read(e[2])[:e[1]]) if e[1] else b""
    if len(raw) != e[3]:
        raise SystemExit("size mismatch in %r" % e[0])
    return raw

def replace(grf, inner, data):
    """Replace the entry named inner (bytes, CP949, any case) of grf with data, append-only."""
    with open(grf, "r+b") as f:
        h, ents, pad = read_table(f)
        hits = [e for e in ents if e[0].lower() == inner.lower()]
        if len(hits) != 1:
            raise SystemExit("expected exactly one entry named %r, found %d" % (inner, len(hits)))
        ent = hits[0]
        comp = zlib.compress(data, 9)
        aligned = (len(comp) + 7) // 8 * 8
        f.seek(0, os.SEEK_END)
        data_pos = f.tell()
        f.write(comp + b"\0" * (aligned - len(comp)))
        ent[1], ent[2], ent[3], ent[5] = len(comp), aligned, len(data), data_pos - 46
        raw = b"".join(n + b"\0" + struct.pack("<IIIBQ", c, ca, u, fl, o) for n, c, ca, u, fl, o in ents)
        ctab = zlib.compress(raw, 9)
        table_pos = f.tell()
        f.write(struct.pack("<III", pad, len(ctab), len(raw)) + ctab)
        f.seek(30)
        f.write(struct.pack("<Q", table_pos - 46))
    return len(comp), data_pos, table_pos

def main():
    grf, inner, newfile = sys.argv[1], sys.argv[2].encode("cp949"), sys.argv[3]
    data = open(newfile, "rb").read()
    comp, data_pos, table_pos = replace(grf, inner, data)
    print("replaced %s: %d bytes (%d compressed) at %d; new table at %d"
          % (inner.decode("cp949"), len(data), comp, data_pos, table_pos))

if __name__ == "__main__":
    main()

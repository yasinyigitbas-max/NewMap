"""Graft the clothes codes into the committed far table (30 Nov). A rebuild of characters/meshy_far/far_poses.bin by
tools/city/traffic/make_people_new.gd (now with the clothes masks) also moves the poses by up to 0.4 m: the clip library
changed since the table was made. So the committed table is kept and only the colour blocks' 4th value is taken from
the rebuild (2 + top 0..15 + 16 * bottoms 0..15), after checking that the two tables have the same bodies, the same
corners and the same colours (the corners' colours the same within 1/64 in linear light by the median: the same corners).
    python3 -I tools/people/graft_far_clothes.py OLD_far_poses.bin NEW_far_poses.bin   (writes characters/meshy_far/far_poses.bin)
Needs: pip install zstandard numpy.
"""
import os
import struct
import sys

import numpy as np
import zstandard

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(p):
    b = open(p, 'rb').read()
    assert b[:4] == b'GCPF', p
    mode, bs, total = struct.unpack_from('<III', b, 4)
    nb = (total + bs - 1) // bs
    sizes = struct.unpack_from('<%dI' % nb, b, 16)
    off = 16 + 4 * nb
    d = zstandard.ZstdDecompressor()
    out = bytearray()
    for s in sizes:
        out += d.decompress(b[off:off + s], max_output_size=bs)
        off += s
    return bytes(out[:total]), mode, bs


def save(p, raw, mode, bs):
    c = zstandard.ZstdCompressor(level=3)
    blocks = [c.compress(raw[k:k + bs]) for k in range(0, len(raw), bs)]
    with open(p, 'wb') as f:
        f.write(b'GCPF' + struct.pack('<III', mode, bs, len(raw)))
        f.write(struct.pack('<%dI' % len(blocks), *[len(x) for x in blocks]))
        for x in blocks: f.write(x)


def main():
    old, mode, bs = load(sys.argv[1])
    new, _, _ = load(sys.argv[2])
    tw, th = struct.unpack_from('<II', old, 4)
    n = tw * th * 8
    if len(old) != len(new) or old[:-n] != new[:-n]: raise SystemExit('GRAFT ERROR: the tables differ in size or in their bodies')
    po = np.frombuffer(old[-n:], np.float16).reshape(-1, 4).copy()
    pn = np.frombuffer(new[-n:], np.float16).reshape(-1, 4)
    blk = po[:, 3] > 1.5
    if not np.array_equal(blk, pn[:, 3] > 1.5): raise SystemExit('GRAFT ERROR: the colour blocks are not in the same places')
    # (the rebuild reads the pictures through this machine's import, compressed anew: a corner's colour moves a little;
    # the same corners all the same, by the median)
    dc = float(np.median(np.abs(po[blk, :3].astype(float) - pn[blk, :3].astype(float)).max(1)))
    if dc > 1 / 64: raise SystemExit('GRAFT ERROR: the colour blocks differ (median %.4f): not the same corners' % dc)
    po[blk, 3] = pn[blk, 3]
    out = old[:-n] + po.tobytes()
    save(os.path.join(ROOT, 'characters', 'meshy_far', 'far_poses.bin'), out, mode, bs)
    print('GRAFT %d corners, %d with clothes (median colour difference %.4f)' % (int(blk.sum()), int((po[blk, 3] > 2.5).sum()), dc))


if __name__ == '__main__':
    main()

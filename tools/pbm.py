"""Write binary PBM (P4) files.

P4 is 1-bit, MSB-first, rows padded to whole bytes -- byte-for-byte the same
layout as framebuf.MONO_HLSB, which is why the badge can blit it with no
decoding step. Shared by the asset tools.
"""


def write(path, width, height, is_ink):
    """`is_ink(x, y)` returns True where the pixel should be black."""
    stride = (width + 7) // 8
    raster = bytearray(stride * height)
    for y in range(height):
        base = y * stride
        for x in range(width):
            if is_ink(x, y):
                raster[base + (x >> 3)] |= 0x80 >> (x & 7)  # PBM: 1 == black
    with open(path, "wb") as fh:
        fh.write(b"P4\n%d %d\n" % (width, height))
        fh.write(raster)
    return len(raster) + 16

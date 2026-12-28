import hashlib
import struct
import sys
from pathlib import Path


def align(n: int, page_size: int) -> int:
    return ((n + page_size - 1) // page_size) * page_size


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit("Usage: python repack_boot.py <boot_j2dt.img> <new_zImage> <out_boot.img>")

    boot_path, zimage_path, out_path = map(Path, sys.argv[1:4])
    buf = boot_path.read_bytes()
    new_zimage = zimage_path.read_bytes()

    if buf[:8] != b"ANDROID!":
        sys.exit(f"ERROR: Not a standard ANDROID! boot image (magic={buf[:8]!r})")

    (
        kernel_size, _kernel_addr,
        ramdisk_size, _ramdisk_addr,
        second_size, _second_addr,
        _tags_addr, page_size,
        dt_size, _unused,
    ) = struct.unpack_from("<10I", buf, 8)

    if page_size < 1024 or (page_size & (page_size - 1)) != 0:
        sys.exit(f"ERROR: Invalid page_size={page_size}")

    if dt_size in (1, 2):
        sys.exit(
            f"ERROR: Header field at offset 40 is {dt_size} (looks like bootimg header v{dt_size}, "
            "not Samsung v0 dt_size). Use magiskboot for v1/v2 images."
        )

    off = page_size
    old_kernel = buf[off : off + kernel_size]
    off += align(kernel_size, page_size)

    ramdisk = buf[off : off + ramdisk_size]
    ramdisk_blk = buf[off : off + align(ramdisk_size, page_size)]
    off += align(ramdisk_size, page_size)

    second = buf[off : off + second_size]
    second_blk = buf[off : off + align(second_size, page_size)]
    off += align(second_size, page_size)

    if dt_size > 0:
        dt_end = off + align(dt_size, page_size)
        if dt_end > len(buf):
            sys.exit(f"ERROR: dt_size={dt_size} extends past end of image ({len(buf)} bytes)")
        dt = buf[off : off + dt_size]
        dt_blk = buf[off : dt_end]
        off = dt_end
    else:
        dt = b""
        dt_blk = b""

    raw_tail = buf[off:]
    if raw_tail == b"\x00" * len(raw_tail) or raw_tail == b"\xff" * len(raw_tail):
        tail = b""  # Drop empty padding from raw partition dumps
    elif raw_tail.startswith(b"SEANDROIDENFORCE"):
        extra = raw_tail[16:]
        print(f"tail extra  : {len(extra)} leftover partition bytes dropped (first 16B: {extra[:16]!r})")
        tail = b"SEANDROIDENFORCE"
    else:
        tail = raw_tail


    if len(new_zimage) < 0x30 or struct.unpack_from("<I", new_zimage, 0x24)[0] != 0x016F2818:
        print("WARNING: new zImage lacks ARM32 zImage magic (0x016f2818) at 0x24 — double-check the file.")

    # Preserve appended DTB if old kernel stores DTB directly after zImage
    new_kernel = new_zimage
    if len(old_kernel) >= 0x30:
        z_magic, z_start, z_end = struct.unpack_from("<III", old_kernel, 0x24)
        z_size = z_end - z_start
        if z_magic == 0x016F2818 and 0 < z_size < len(old_kernel):
            if old_kernel[z_size : z_size + 4] == b"\xd0\x0d\xfe\xed":
                appended_dtb = old_kernel[z_size:]
                new_kernel = new_zimage + appended_dtb
                print(f"Detected appended DTB ({len(appended_dtb)} bytes) — preserved.")

    hdr = bytearray(buf[:page_size])
    struct.pack_into("<I", hdr, 8, len(new_kernel))

    sha = hashlib.sha1()
    for part in (new_kernel, ramdisk, second) + ((dt,) if dt_size > 0 else ()):
        sha.update(part)
        sha.update(struct.pack("<I", len(part)))
    hdr[576:608] = sha.digest() + b"\x00" * 12

    pad_len = align(len(new_kernel), page_size) - len(new_kernel)
    new_kernel_blk = new_kernel + b"\x00" * pad_len

    out_bytes = bytes(hdr) + new_kernel_blk + ramdisk_blk + second_blk + dt_blk + tail
    out_path.write_bytes(out_bytes)

    print(f"page_size   : {page_size}")
    print(f"old kernel  : {kernel_size} bytes")
    print(f"new kernel  : {len(new_kernel)} bytes")
    print(f"ramdisk     : {ramdisk_size} bytes (untouched)")
    print(f"second      : {second_size} bytes (untouched)")
    print(f"dt.img      : {dt_size} bytes (untouched)")
    print(f"tail/footer : {len(tail)} bytes ({tail[:16]!r})" if tail else "tail/footer : 0 bytes")
    print(f"output      : {out_path} ({len(out_bytes)} bytes)")


if __name__ == "__main__":
    main()

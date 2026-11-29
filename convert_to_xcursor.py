#!/usr/bin/env python3
"""Convert the ANI scheme named in install.inf into a KDE/Xcursor theme."""
from __future__ import annotations

import argparse
import re
import struct
import tarfile
from pathlib import Path

ROLE_TO_XCURSOR = {
    "pointer": "left_ptr", "help": "help", "work": "progress", "busy": "watch",
    "cross": "crosshair", "text": "text", "hand": "pencil", "unavailiable": "not-allowed",
    "vert": "ns-resize", "horz": "ew-resize", "dgn1": "nwse-resize",
    "dgn2": "nesw-resize", "move": "move", "alternate": "right_ptr",
    "link": "pointer", "pin": "pin", "person": "hand2",
}
ALIASES = {
    "left_ptr": ["default", "arrow", "top_left_arrow"],
    "help": ["question_arrow", "whats_this"],
    "progress": ["left_ptr_watch", "000000000000000200", "progress"] ,
    "watch": ["wait", "0426c"], "crosshair": ["cross", "tcross"],
    "text": ["xterm", "ibeam"], "pencil": ["draft", "handwriting"],
    "not-allowed": ["no", "forbidden"],
    "ns-resize": ["size_ver", "v_double_arrow", "sb_v_double_arrow"],
    "ew-resize": ["size_hor", "h_double_arrow", "sb_h_double_arrow"],
    "nesw-resize": ["size_bdiag", "fd_double_arrow"], "nwse-resize": ["size_fdiag", "bd_double_arrow"],
    "move": ["fleur", "size_all"], "pointer": ["hand", "hand1"], "hand2": ["pointing_hand", "openhand"],
}

def chunks(data: bytes, start: int, end: int):
    pos = start
    while pos + 8 <= end:
        tag = data[pos:pos+4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        body = pos + 8
        if body + size > end:
            raise ValueError("Truncated RIFF chunk")
        yield tag, data[body:body+size]
        pos = body + size + (size & 1)

def decode_cur(cur: bytes):
    if len(cur) < 22 or struct.unpack_from("<HH", cur, 0) != (0, 2):
        raise ValueError("ANI frame does not contain a valid CUR image")
    count = struct.unpack_from("<H", cur, 4)[0]
    best = None
    for i in range(count):
        p = 6 + i * 16
        w, h, _, _, hotx, hoty, size, off = struct.unpack_from("<BBBBHHII", cur, p)
        image = cur[off:off+size]
        if image[:8] == b"\x89PNG\r\n\x1a\n":
            raise ValueError("PNG CUR frames are not supported by this self-contained converter")
        dib = struct.unpack_from("<I", image, 0)[0]
        if dib < 40:
            raise ValueError("Unsupported CUR bitmap header")
        iw, doubled_h, planes, bpp, compression = struct.unpack_from("<iiHHI", image, 4)
        height = abs(doubled_h) // 2
        if iw <= 0 or height <= 0 or bpp not in (24, 32) or compression != 0:
            raise ValueError(f"Unsupported CUR bitmap ({iw}x{height}, {bpp} bpp)")
        w, h = iw, height
        stride = ((w * bpp + 31) // 32) * 4
        colors_used = struct.unpack_from("<I", image, 32)[0] if dib >= 40 else 0
        palette_entries = colors_used or (1 << bpp if bpp <= 8 else 0)
        pixoff = dib + palette_entries * 4
        xor = image[pixoff:pixoff + stride*h]
        mask_stride = ((w + 31)//32)*4
        maskoff = pixoff + stride*h
        mask = image[maskoff:maskoff + mask_stride*h]
        rgba = []
        alpha_seen = False
        for y in range(h):
            sy = h - 1 - y if doubled_h > 0 else y
            for x in range(w):
                q = sy*stride + x*(bpp//8)
                blue, green, red = xor[q:q+3]
                alpha = xor[q+3] if bpp == 32 else 255
                alpha_seen |= alpha != 0
                rgba.append((red, green, blue, alpha))
        # Some Windows cursors leave the alpha channel empty and use an AND mask.
        if bpp == 32 and not alpha_seen:
            rgba = [(r,g,b,0 if (mask[(h-1-y)*mask_stride+x//8] >> (7-x%8)) & 1 else 255)
                    for y in range(h) for x,(r,g,b,_) in enumerate(rgba[y*w:(y+1)*w])]
        argb = b"".join(bytes((a,r,g,b)) for r,g,b,a in rgba)
        candidate = (w*h, w, h, hotx, hoty, argb)
        if best is None or candidate[0] > best[0]:
            best = candidate
    if best is None:
        raise ValueError("CUR contains no images")
    _, w, h, hotx, hoty, argb = best
    return w, h, hotx, hoty, argb

def parse_ani(path: Path):
    data = path.read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"ACON":
        raise ValueError(f"{path} is not a Windows ANI file")
    header = {}
    raw_frames = []
    rates = []
    sequence = []
    for tag, body in chunks(data, 12, len(data)):
        if tag == b"anih" and len(body) >= 36:
            vals = struct.unpack_from("<9I", body)
            header = dict(cx=vals[1], cy=vals[2], jifrate=vals[7], flags=vals[8])
        elif tag == b"rate":
            rates = list(struct.unpack("<" + "I"*(len(body)//4), body[:len(body)//4*4]))
        elif tag == b"seq ":
            sequence = list(struct.unpack("<" + "I"*(len(body)//4), body[:len(body)//4*4]))
        elif tag == b"LIST" and body[:4] == b"fram":
            for subtag, frame in chunks(body, 4, len(body)):
                if subtag == b"icon": raw_frames.append(frame)
    if not raw_frames:
        raise ValueError(f"{path}: no ANI frames")
    order = sequence if sequence else list(range(len(raw_frames)))
    result=[]
    for step, frame_index in enumerate(order):
        if frame_index >= len(raw_frames):
            raise ValueError(f"{path}: animation sequence references missing frame")
        w,h,hx,hy,pixels = decode_cur(raw_frames[frame_index])
        ticks = rates[step] if step < len(rates) else header.get("jifrate", 6)
        delay = max(10, round(ticks * 1000 / 60))
        result.append((w,h,hx,hy,delay,pixels))
    return result

def write_xcursor(path: Path, frames):
    # Xcursor file header and image chunks (ARGB pixels, host-independent little endian).
    toc_start = 16
    chunk_start = toc_start + 12*len(frames)
    toc = bytearray()
    body = bytearray()
    for w,h,hx,hy,delay,pixels in frames:
        toc += struct.pack("<III", 0xFFFD0002, max(w,h), chunk_start + len(body))
        body += struct.pack("<9I", 36, 0xFFFD0002, max(w,h), 1, w, h, hx, hy, delay)
        for i in range(0, len(pixels), 4):
            body += struct.pack("<I", int.from_bytes(pixels[i:i+4], "big"))
    path.write_bytes(struct.pack("<4sIII", b"Xcur", 16, 1, len(frames)) + toc + body)

def parse_inf(path: Path):
    text = path.read_text(encoding="cp1252", errors="replace")
    strings = {}
    in_strings = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower() == "[strings]": in_strings=True; continue
        if stripped.startswith("[") and stripped.endswith("]"):
            in_strings=False
        if not in_strings or not stripped or stripped.startswith(";") or "=" not in line: continue
        key, value = line.split("=",1)
        value = value.split(";",1)[0].strip().strip('"')
        strings[key.strip().lower()] = value
    return strings

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inf", type=Path, default=Path("install.inf"))
    ap.add_argument("--output", type=Path, default=Path("dist"))
    args=ap.parse_args()
    values=parse_inf(args.inf)
    theme_name=values.get("scheme_name", "Converted Cursor Theme")
    folder=re.sub(r"-+", "-", re.sub(r"[^A-Za-z0-9_.-]+", "-", theme_name)).strip("-.") or "Cursor-Theme"
    root=args.output/folder
    cursors=root/"cursors"
    cursors.mkdir(parents=True, exist_ok=True)
    for role, cursor_name in ROLE_TO_XCURSOR.items():
        source_name=values.get(role)
        if not source_name: continue
        source=args.inf.parent/source_name
        if not source.exists():
            print(f"Skip {role}: {source_name} is not present")
            continue
        output_name=cursor_name.strip()
        write_xcursor(cursors/output_name, parse_ani(source))
    # conventional aliases make KDE, X11 and GTK applications resolve the same roles
    for canonical, aliases in ALIASES.items():
        target=cursors/canonical
        if target.exists():
            for alias in aliases:
                alias=alias.strip()
                if alias and not (cursors/alias).exists(): (cursors/alias).symlink_to(canonical)
    (root/"index.theme").write_text(
        "[Icon Theme]\nName="+theme_name+"\nComment=Converted from install.inf for KDE Plasma\n"
        "Inherits=breeze_cursors\nDirectories=cursors\n\n[cursors]\nSize=32\nContext=Cursors\n",
        encoding="utf-8")
    archive=args.output/(folder+".tar.gz")
    with tarfile.open(archive,"w:gz") as tar:
        tar.add(root, arcname=folder)
    print(f"Theme folder: {root}")
    print(f"Installable archive: {archive}")

if __name__ == "__main__": main()

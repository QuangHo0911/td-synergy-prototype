#!/usr/bin/env python3
"""Pack Ignis test frames (Idle + Attack03 + Arrow01) from Tiny RPG Soldier.aseprite
into a WebGL-safe Phaser 4 JSON Hash Texture Atlas with trim, padding >= 2, and extrude = 1.
"""

import json
import math
import struct
import zlib
from pathlib import Path
from PIL import Image

ASSET_PACK_ROOT = Path(
    "/Users/apple/Downloads/Tiny RPG Character Asset Pack 01 v2.0 -Free Soldier&Orc"
)
ASEPRITE_PATH = ASSET_PACK_ROOT / "Aseprite file" / "Soldier.aseprite"
ARROW_PATH = ASSET_PACK_ROOT / "Arrow(Projectile)" / "Arrow01(32x32).png"

OUT_DIR = Path(__file__).resolve().parent.parent / "public" / "assets" / "atlases"
OUT_PNG = OUT_DIR / "ignis-test.png"
OUT_JSON = OUT_DIR / "ignis-test.json"

PADDING = 2
EXTRUDE = 1


def load_aseprite_frames(ase_path: Path, exclude_layers: set[str]):
    data = ase_path.read_bytes()
    _, _, frame_count, width, height, _, _, _ = struct.unpack_from("<IHHHHHHI", data, 0)
    offset = 128
    layers = []
    tags = []
    frame_durations = []
    cels = [{} for _ in range(frame_count)]

    for fi in range(frame_count):
        f_bytes, _, old_chunks, f_dur, _, new_chunks = struct.unpack_from(
            "<IHHH2sI", data, offset
        )
        num_chunks = new_chunks if new_chunks != 0 else old_chunks
        frame_durations.append(f_dur)
        c_off = offset + 16
        for _ in range(num_chunks):
            c_size, c_type = struct.unpack_from("<IH", data, c_off)
            c_data = data[c_off + 6 : c_off + c_size]
            if c_type == 0x2004:  # Layer
                l_flags, _, _, _, _, _, l_opacity = struct.unpack_from(
                    "<HHHHHHB", c_data, 0
                )
                name_len = struct.unpack_from("<H", c_data, 16)[0]
                name = c_data[18 : 18 + name_len].decode("utf-8", errors="replace")
                layers.append(
                    {
                        "idx": len(layers),
                        "name": name,
                        "visible": bool(l_flags & 1),
                        "opacity": l_opacity,
                    }
                )
            elif c_type == 0x2018:  # Tags
                num_tags = struct.unpack_from("<H", c_data, 0)[0]
                t_off = 10
                for _t in range(num_tags):
                    from_f, to_f, _, _ = struct.unpack_from("<HHBH", c_data, t_off)
                    t_off += 17
                    t_name_len = struct.unpack_from("<H", c_data, t_off)[0]
                    t_name = c_data[t_off + 2 : t_off + 2 + t_name_len].decode(
                        "utf-8", errors="replace"
                    )
                    t_off += 2 + t_name_len
                    tags.append({"name": t_name, "from": from_f, "to": to_f})
            elif c_type == 0x2005:  # Cel
                layer_idx, x, y, _, cel_type, _ = struct.unpack_from(
                    "<HhhBHh", c_data, 0
                )
                if cel_type == 2:
                    w, h = struct.unpack_from("<HH", c_data, 16)
                    raw = zlib.decompress(c_data[20:])
                    cels[fi][layer_idx] = (x, y, w, h, raw, None)
                elif cel_type == 0:
                    w, h = struct.unpack_from("<HH", c_data, 16)
                    raw = c_data[20 : 20 + w * h * 4]
                    cels[fi][layer_idx] = (x, y, w, h, raw, None)
                elif cel_type == 1:
                    linked_f = struct.unpack_from("<H", c_data, 16)[0]
                    cels[fi][layer_idx] = (x, y, 0, 0, None, linked_f)
            c_off += c_size
        offset += f_bytes

    # Resolve linked cels
    for fi in range(frame_count):
        for li, cel in list(cels[fi].items()):
            if cel[5] is not None:
                src = cels[cel[5]][li]
                cels[fi][li] = (cel[0], cel[1], src[2], src[3], src[4], cel[5])

    # Render frames excluding specified layers (e.g., light opaque shadow)
    rendered = []
    for fi in range(frame_count):
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        for l in layers:
            if not l["visible"] or l["name"] in exclude_layers:
                continue
            li = l["idx"]
            if li in cels[fi]:
                x, y, w, h, raw, _ = cels[fi][li]
                cel_img = Image.frombytes("RGBA", (w, h), raw)
                canvas.alpha_composite(cel_img, (x, y))
        rendered.append(canvas)

    return width, height, tags, frame_durations, rendered


def extrude_image(img: Image.Image, extrude: int) -> Image.Image:
    """Extrude edge pixels by `extrude` px on all 4 sides to prevent WebGL bleeding."""
    w, h = img.size
    out = Image.new("RGBA", (w + 2 * extrude, h + 2 * extrude), (0, 0, 0, 0))
    out.paste(img, (extrude, extrude))

    # Top & bottom rows
    top_row = img.crop((0, 0, w, 1))
    bot_row = img.crop((0, h - 1, w, h))
    for i in range(extrude):
        out.paste(top_row, (extrude, i))
        out.paste(bot_row, (extrude, extrude + h + i))

    # Left & right cols (including corners from extruded rows)
    left_col = out.crop((extrude, 0, extrude + 1, h + 2 * extrude))
    right_col = out.crop((extrude + w - 1, 0, extrude + w, h + 2 * extrude))
    for i in range(extrude):
        out.paste(left_col, (i, 0))
        out.paste(right_col, (extrude + w + i, 0))

    return out


def next_pow2(n: int) -> int:
    return 1 << (n - 1).bit_length()


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src_w, src_h, tags, durations, rendered = load_aseprite_frames(
        ASEPRITE_PATH, exclude_layers={"shadow"}
    )

    tag_map = {t["name"]: t for t in tags}
    items = []

    for anim_name, prefix in [("Idle", "ignis_idle"), ("Attack03", "ignis_attack03")]:
        tag = tag_map[anim_name]
        for idx, fi in enumerate(range(tag["from"], tag["to"] + 1)):
            full = rendered[fi]
            bbox = full.getbbox()
            if bbox is None:
                bbox = (0, 0, 1, 1)
            cropped = full.crop(bbox)
            items.append(
                {
                    "name": f"{prefix}_{idx}",
                    "img": cropped,
                    "src_w": src_w,
                    "src_h": src_h,
                    "trim_x": bbox[0],
                    "trim_y": bbox[1],
                    "trim_w": bbox[2] - bbox[0],
                    "trim_h": bbox[3] - bbox[1],
                    "duration": durations[fi],
                }
            )

    # Add Arrow01 projectile (trimmed from 32x32)
    arrow_full = Image.open(ARROW_PATH).convert("RGBA")
    arrow_bbox = arrow_full.getbbox()
    arrow_crop = arrow_full.crop(arrow_bbox)
    items.append(
        {
            "name": "ignis_arrow",
            "img": arrow_crop,
            "src_w": arrow_full.width,
            "src_h": arrow_full.height,
            "trim_x": arrow_bbox[0],
            "trim_y": arrow_bbox[1],
            "trim_w": arrow_bbox[2] - arrow_bbox[0],
            "trim_h": arrow_bbox[3] - arrow_bbox[1],
            "duration": 100,
        }
    )

    # Simple shelf packer targeting <= 256px width (well below 2048px WebGL limit)
    max_width = 256
    x = PADDING
    y = PADDING
    row_h = 0
    placements = []

    for item in items:
        ext_img = extrude_image(item["img"], EXTRUDE)
        bw, bh = ext_img.size
        if x + bw + PADDING > max_width:
            x = PADDING
            y += row_h + PADDING
            row_h = 0
        placements.append((item, ext_img, x, y))
        x += bw + PADDING
        row_h = max(row_h, bh)

    atlas_w = next_pow2(max(p[2] + p[1].width + PADDING for p in placements))
    atlas_h = next_pow2(y + row_h + PADDING)
    assert atlas_w <= 2048 and atlas_h <= 2048, "Atlas exceeds WebGL mobile limit"

    atlas_img = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    frames_json = {}

    for item, ext_img, px, py in placements:
        atlas_img.paste(ext_img, (px, py))
        # Frame rect points inside the extruded border so extrude doesn't alter sprite dimensions
        fx = px + EXTRUDE
        fy = py + EXTRUDE
        fw = item["trim_w"]
        fh = item["trim_h"]
        frames_json[item["name"]] = {
            "frame": {"x": fx, "y": fy, "w": fw, "h": fh},
            "rotated": False,
            "trimmed": True,
            "spriteSourceSize": {
                "x": item["trim_x"],
                "y": item["trim_y"],
                "w": fw,
                "h": fh,
            },
            "sourceSize": {"w": item["src_w"], "h": item["src_h"]},
        }

    atlas_img.save(OUT_PNG, optimize=True)
    atlas_json = {
        "frames": frames_json,
        "meta": {
            "app": "synergy-td-pack-ignis-atlas",
            "version": "1.0",
            "image": OUT_PNG.name,
            "format": "RGBA8888",
            "size": {"w": atlas_w, "h": atlas_h},
            "scale": "1",
        },
    }
    OUT_JSON.write_text(json.dumps(atlas_json, indent=2), encoding="utf-8")
    print(
        f"Packed {len(items)} frames into {OUT_PNG.name} ({atlas_w}x{atlas_h}px, "
        f"{OUT_PNG.stat().st_size}B) with padding={PADDING}, extrude={EXTRUDE}, trim=True"
    )


if __name__ == "__main__":
    main()

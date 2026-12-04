#!/usr/bin/env python3
"""Pack Pyra (Pyro Soldier v2) frames — Idle (6f), Attack (6f), Projectile (4f), Impact VFX (5f) —
into a WebGL-safe Phaser 4 JSON Hash Texture Atlas with trim, padding >= 2, and extrude = 1.
"""

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "public" / "assets" / "pyro-soldier"
OUT_DIR = REPO_ROOT / "public" / "assets" / "atlases"
OUT_PNG = OUT_DIR / "pyra.png"
OUT_JSON = OUT_DIR / "pyra.json"

PADDING = 2
EXTRUDE = 1

SHEETS = [
    ("PyroSoldier_Idle_noshadow.png", "pyra_idle", 6),
    ("PyroSoldier_Attack_noshadow.png", "pyra_attack", 6),
    ("PyroProjectile_32x32.png", "pyra_projectile", 4),
    ("PyroImpactVFX_48x48.png", "pyra_impact", 5),
]


def extrude_image(img: Image.Image, extrude: int) -> Image.Image:
    """Extrude edge pixels by `extrude` px on all 4 sides to prevent WebGL bleeding."""
    w, h = img.size
    out = Image.new("RGBA", (w + 2 * extrude, h + 2 * extrude), (0, 0, 0, 0))
    out.paste(img, (extrude, extrude))

    top_row = img.crop((0, 0, w, 1))
    bot_row = img.crop((0, h - 1, w, h))
    for i in range(extrude):
        out.paste(top_row, (extrude, i))
        out.paste(bot_row, (extrude, extrude + h + i))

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
    items = []

    for filename, prefix, frame_count in SHEETS:
        sheet = Image.open(SRC_DIR / filename).convert("RGBA")
        assert sheet.width % frame_count == 0, f"{filename} width not divisible by {frame_count}"
        src_w = sheet.width // frame_count
        src_h = sheet.height

        for idx in range(frame_count):
            cell = sheet.crop((idx * src_w, 0, (idx + 1) * src_w, src_h))
            bbox = cell.getbbox()
            if bbox is None:
                bbox = (0, 0, 1, 1)
            cropped = cell.crop(bbox)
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
                }
            )

    # Shelf packer targeting <= 256px width (well below 2048px WebGL mobile limit)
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
            "app": "synergy-td-pack-pyra-atlas",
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

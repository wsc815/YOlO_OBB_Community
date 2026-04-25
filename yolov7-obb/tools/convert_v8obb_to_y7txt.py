#!/usr/bin/env python3
import argparse
import os
from pathlib import Path

import yaml
from PIL import Image

VALID_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def read_data_yaml(data_yaml: Path):
    with data_yaml.open("r", encoding="utf-8") as f:
        y = yaml.safe_load(f)
    names = y.get("names", [])
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names.keys(), key=lambda x: int(x))]
    if not isinstance(names, list) or not names:
        raise ValueError("Invalid names in data.yaml")
    return names


def img_size(p: Path):
    with Image.open(p) as im:
        return im.size


def convert_split(data_root: Path, split: str, names, out_txt: Path):
    img_dir = data_root / "images" / split
    lbl_dir = data_root / "labels" / split
    if not img_dir.exists() or not lbl_dir.exists():
        raise FileNotFoundError(f"Missing split dirs: {img_dir} or {lbl_dir}")

    image_paths = sorted([p for p in img_dir.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXT])
    written, skipped_no_label, skipped_bad = 0, 0, 0

    with out_txt.open("w", encoding="utf-8") as wf:
        for ip in image_paths:
            lp = lbl_dir / f"{ip.stem}.txt"
            if not lp.exists():
                skipped_no_label += 1
                continue

            w, h = img_size(ip)
            boxes = []
            ok = True
            with lp.open("r", encoding="utf-8") as f:
                for line in f:
                    s = line.strip().split()
                    if len(s) != 9:
                        continue
                    cls = int(float(s[0]))
                    if cls < 0 or cls >= len(names):
                        ok = False
                        break
                    coords = [float(x) for x in s[1:]]
                    abs_xy = []
                    for i, v in enumerate(coords):
                        px = v * w if i % 2 == 0 else v * h
                        abs_xy.append(px)
                    cls_name = names[cls]
                    boxes.append(",".join([
                        f"{abs_xy[0]:.6f}", f"{abs_xy[1]:.6f}",
                        f"{abs_xy[2]:.6f}", f"{abs_xy[3]:.6f}",
                        f"{abs_xy[4]:.6f}", f"{abs_xy[5]:.6f}",
                        f"{abs_xy[6]:.6f}", f"{abs_xy[7]:.6f}",
                        cls_name,
                    ]))

            if not ok:
                skipped_bad += 1
                continue
            if not boxes:
                continue

            wf.write(str(ip.resolve()))
            wf.write(" ")
            wf.write(" ".join(boxes))
            wf.write("\n")
            written += 1

    return {
        "written": written,
        "skipped_no_label": skipped_no_label,
        "skipped_bad": skipped_bad,
        "seen_images": len(image_paths),
    }


def write_classes(names, out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for n in names:
            f.write(f"{n}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--data-yaml", required=True)
    ap.add_argument("--out-train", required=True)
    ap.add_argument("--out-val", required=True)
    ap.add_argument("--out-classes", required=True)
    args = ap.parse_args()

    data_root = Path(args.data_root).resolve()
    data_yaml = Path(args.data_yaml).resolve()
    out_train = Path(args.out_train).resolve()
    out_val = Path(args.out_val).resolve()
    out_classes = Path(args.out_classes).resolve()

    names = read_data_yaml(data_yaml)
    write_classes(names, out_classes)

    train_stat = convert_split(data_root, "train", names, out_train)
    val_stat = convert_split(data_root, "val", names, out_val)

    print("[DONE] train:", train_stat)
    print("[DONE] val:", val_stat)
    print("[DONE] classes:", out_classes)


if __name__ == "__main__":
    main()

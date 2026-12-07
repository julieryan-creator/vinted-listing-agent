#!/usr/bin/env python3
"""Group item photos into items by capture time and write items.json.

The script starts a new item when the gap between two photos is longer than
gap_seconds, or when a group would grow past max_photos. The last photo of
each group is taken to be the tag photo. Claude confirms this visually and
works through any group that has warnings.

Capture time is the EXIF date the photo was taken, read with macOS `sips`
(works for JPEG and HEIC). If a photo has no EXIF date, the file's modified
time is used and the item gets a warning.

Usage: python3 group_photos.py [--dir PATH] [--gap SECONDS]
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXTS = {".jpg", ".jpeg", ".heic", ".png"}


def capture_time(path):
    try:
        out = subprocess.run(
            ["sips", "-g", "creation", path],
            capture_output=True, text=True, timeout=15,
        ).stdout
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("creation:") and "<nil>" not in line:
                stamp = line.split(":", 1)[1].strip()
                return dt.datetime.strptime(stamp, "%Y:%m:%d %H:%M:%S").timestamp(), "exif"
    except (subprocess.SubprocessError, ValueError):
        pass
    return os.path.getmtime(path), "mtime"


def main():
    cfg_path = os.path.join(HERE, "config.json")
    if not os.path.exists(cfg_path):
        cfg_path = os.path.join(HERE, "config.example.json")
    with open(cfg_path) as f:
        cfg = json.load(f)
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=cfg["photos_dir"])
    ap.add_argument("--gap", type=float, default=cfg["gap_seconds"])
    args = ap.parse_args()

    photos_dir = os.path.expanduser(args.dir)
    if not os.path.isdir(photos_dir):
        sys.exit(f"Photo folder not found: {photos_dir}")

    photos = []
    for name in os.listdir(photos_dir):
        p = os.path.join(photos_dir, name)
        if os.path.isfile(p) and os.path.splitext(name)[1].lower() in EXTS:
            t, src = capture_time(p)
            photos.append({"file": name, "time": t, "time_source": src})
    photos.sort(key=lambda x: (x["time"], x["file"]))

    groups = []
    for ph in photos:
        if (groups and ph["time"] - groups[-1][-1]["time"] <= args.gap
                and len(groups[-1]) < cfg["max_photos"]):
            groups[-1].append(ph)
        else:
            groups.append([ph])

    items = []
    for i, g in enumerate(groups, 1):
        warnings = []
        if len(g) < cfg["min_photos"]:
            warnings.append(f"only {len(g)} photos (expected {cfg['min_photos']}-{cfg['max_photos']})")
        if len(g) == cfg["max_photos"] and i < len(groups) and \
                groups[i][0]["time"] - g[-1]["time"] <= args.gap:
            warnings.append("hit max photos with no time gap; check where this item really ends")
        if any(ph["time_source"] == "mtime" for ph in g):
            warnings.append("some photos have no capture date; grouping used file modified time")
        items.append({
            "id": i,
            "photos": [ph["file"] for ph in g],
            "tag_photo": g[-1]["file"],
            "start": dt.datetime.fromtimestamp(g[0]["time"]).isoformat(timespec="seconds"),
            "warnings": warnings,
        })

    out = {"photos_dir": photos_dir, "gap_seconds": args.gap, "items": items}
    with open(os.path.join(HERE, "items.json"), "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    flagged = sum(1 for it in items if it["warnings"])
    print(f"{len(photos)} photos -> {len(items)} items ({flagged} with warnings). Wrote items.json")


if __name__ == "__main__":
    main()

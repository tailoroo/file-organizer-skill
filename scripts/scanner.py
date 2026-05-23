#!/usr/bin/env python3
"""File scanner for file-organizer skill.

Recursively scans a directory, filters out system/hidden files,
and outputs structured JSON for AI classification.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Directories to always skip
SKIP_DIRS = {
    ".git", ".svn", ".hg", "__pycache__", "node_modules", ".trash",
    ".vscode", ".idea", ".cache", "回收站-手动删除",
}

# File basenames to always skip
SKIP_BASENAMES = {
    "Thumbs.db", ".DS_Store", "desktop.ini",
}

# Filename prefixes to skip (Office lock files, editor swap files)
SKIP_PREFIXES = ("~$", ".~")

# Filename suffixes to skip
SKIP_SUFFIXES = (".swp", ".swo", ".tmp")

# Extension normalization map
EXT_MAP = {
    ".doc": "docx", ".docx": "docx", ".docm": "docx",
    ".xls": "xlsx", ".xlsx": "xlsx", ".xlsm": "xlsx", ".xlsb": "xlsx",
    ".ppt": "pptx", ".pptx": "pptx", ".pptm": "pptx",
    ".pdf": "pdf",
    ".dwg": "dwg", ".dxf": "dwg",
    ".jpg": "image", ".jpeg": "image", ".png": "image", ".gif": "image",
    ".bmp": "image", ".svg": "image", ".webp": "image", ".tiff": "image",
    ".mp4": "video", ".avi": "video", ".mov": "video", ".mkv": "video",
    ".mp3": "audio", ".wav": "audio", ".flac": "audio",
    ".zip": "archive", ".rar": "archive", ".7z": "archive", ".tar": "archive",
    ".gz": "archive", ".bz2": "archive",
    ".txt": "text", ".md": "text", ".rst": "text",
    ".csv": "data", ".json": "data", ".xml": "data", ".yaml": "data", ".yml": "data",
    ".py": "code", ".js": "code", ".ts": "code", ".sh": "code", ".bash": "code",
    ".html": "web", ".css": "web", ".htm": "web",
}


def should_skip_file(path: Path) -> bool:
    """Check if a file should be skipped based on filter rules."""
    name = path.name

    if name.startswith("."):
        return True
    if name in SKIP_BASENAMES:
        return True
    if any(name.startswith(p) for p in SKIP_PREFIXES):
        return True
    if any(name.endswith(s) for s in SKIP_SUFFIXES):
        return True
    if path.is_symlink():
        return True
    try:
        if path.stat().st_size == 0:
            return True
    except OSError:
        return True

    return False


def should_skip_dir(path: Path) -> bool:
    """Check if a directory should be skipped."""
    name = path.name

    if name.startswith("."):
        return True
    if name in SKIP_DIRS:
        return True
    if path.is_symlink():
        return True

    return False


def get_type_category(ext: str) -> str:
    """Map extension to a broad type category."""
    ext_lower = ext.lower()
    return EXT_MAP.get(ext_lower, ext_lower.lstrip("."))


def scan_directory(target: Path) -> dict:
    """Scan target directory and return structured result."""
    if not target.exists():
        print(f"Error: directory does not exist: {target}", file=sys.stderr)
        sys.exit(1)
    if not target.is_dir():
        print(f"Error: not a directory: {target}", file=sys.stderr)
        sys.exit(1)

    files = []
    type_stats = {}
    total_size = 0
    all_dirs = set()

    for root, dirs, filenames in os.walk(target):
        root_path = Path(root)
        rel_root = root_path.relative_to(target)

        dirs[:] = [d for d in dirs if not should_skip_dir(root_path / d)]

        if rel_root != Path("."):
            all_dirs.add(str(rel_root))

        for fname in filenames:
            fpath = root_path / fname

            if should_skip_file(fpath):
                continue

            try:
                stat = fpath.stat()
            except OSError:
                continue

            ext = fpath.suffix.lower()
            category = get_type_category(ext)

            file_info = {
                "name": fname,
                "ext": ext,
                "size": stat.st_size,
                "path": str(fpath.resolve()),
                "mtime": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d"),
            }
            files.append(file_info)

            type_stats[category] = type_stats.get(category, 0) + 1
            total_size += stat.st_size

    # Find empty directories (dirs with no files and no non-empty subdirs)
    empty_dirs = []
    dirs_with_files = set()

    for f in files:
        fpath = Path(f["path"])
        try:
            rel = fpath.relative_to(target)
            for parent in rel.parents:
                if parent != Path("."):
                    dirs_with_files.add(str(parent))
        except ValueError:
            pass

    for d in sorted(all_dirs):
        if d not in dirs_with_files:
            dpath = target / d
            is_empty = True
            for root, subdirs, subfiles in os.walk(dpath):
                rp = Path(root)
                if rp != dpath and should_skip_dir(rp):
                    subdirs[:] = []
                    continue
                subdirs[:] = [dd for dd in subdirs if not should_skip_dir(rp / dd)]
                for sf in subfiles:
                    sp = rp / sf
                    if not should_skip_file(sp):
                        is_empty = False
                        break
                if not is_empty:
                    break

            if is_empty:
                empty_dirs.append({
                    "name": Path(d).name,
                    "path": str((target / d).resolve()),
                })

    result = {
        "target": str(target.resolve()),
        "total_files": len(files),
        "total_size_bytes": total_size,
        "type_stats": dict(sorted(type_stats.items(), key=lambda x: -x[1])),
        "files": files,
        "empty_dirs": empty_dirs,
    }

    return result


def main():
    parser = argparse.ArgumentParser(description="Scan directory for file-organizer")
    parser.add_argument("target", type=str, help="Target directory to scan")
    parser.add_argument("--output", "-o", type=str, help="Write JSON to file instead of stdout")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    result = scan_directory(target)

    json_str = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(json_str, encoding="utf-8")
        print(f"Scan result written to {args.output}", file=sys.stderr)
    else:
        print(json_str)


if __name__ == "__main__":
    main()

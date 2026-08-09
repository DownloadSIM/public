#!/usr/bin/env python3
"""
Generates Apache mod_autoindex-style index.html files for every folder
in this repo, with click-to-copy raw.githubusercontent.com URLs.
Run from the repo root: python gen_index.py
"""

import os
from pathlib import Path
from datetime import datetime

# EDIT THESE THREE to match your repo
GITHUB_USER = "DownloadSIM"
GITHUB_REPO = "PublicFiles"
GITHUB_BRANCH = "main"

SKIP_DIRS = {".git", ".github", "node_modules"}
SKIP_FILES = {"index.html"}

STYLE = """
<style>
body { font-family: monospace; background:#fff; color:#000; padding:20px; }
h1 { font-size:1.2em; font-weight:normal; border-bottom:1px solid #ccc; padding-bottom:8px; }
table { border-collapse:collapse; width:100%; }
td, th { text-align:left; padding:4px 12px 4px 0; font-size:0.95em; vertical-align:middle; }
th { border-bottom:1px solid #ccc; }
a { color:#0000EE; text-decoration:none; }
a:hover { text-decoration:underline; }
tr:hover { background:#f5f5f5; }
thumb { display:inline-block; width:40px; height:40px; object-fit:cover; vertical-align:middle; margin-right:8px; border:1px solid #ddd; }
img.thumb { display:inline-block; width:40px; height:40px; object-fit:cover; vertical-align:middle; margin-right:8px; border:1px solid #ddd; }
.copybtn { font-size:0.85em; padding:2px 8px; cursor:pointer; border:1px solid #ccc; background:#f8f8f8; border-radius:3px; }
.copybtn:hover { background:#eee; }
.copybtn.copied { background:#d4f5d4; border-color:#8c8; }
</style>
<script>
function copyUrl(btn, url) {
  navigator.clipboard.writeText(url).then(() => {
    const orig = btn.textContent;
    btn.textContent = "Copied!";
    btn.classList.add("copied");
    setTimeout(() => { btn.textContent = orig; btn.classList.remove("copied"); }, 1200);
  });
}
</script>
"""

IMG_EXT = {".gif", ".jpg", ".jpeg", ".png", ".webp", ".svg"}

def human_size(num):
    for unit in ["B","KB","MB","GB"]:
        if num < 1024:
            return f"{num:.0f}{unit}" if unit == "B" else f"{num:.1f}{unit}"
        num /= 1024
    return f"{num:.1f}TB"

def gen_index(folder: Path, root: Path):
    entries = []
    for item in sorted(folder.iterdir()):
        if item.name in SKIP_DIRS or item.name in SKIP_FILES:
            continue
        if item.name.startswith("."):
            continue
        stat = item.stat()
        mtime = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
        if item.is_dir():
            entries.append((item.name + "/", "-", mtime, True))
        else:
            entries.append((item.name, human_size(stat.st_size), mtime, False))

    rel = folder.relative_to(root)
    rel_str = "" if str(rel) == "." else str(rel).replace(os.sep, "/")
    title = f"Index of /{rel_str}" if rel_str else "Index of /"

    rows = ""
    if rel_str:
        rows += '<tr><td colspan="4"><a href="../">../</a></td></tr>\n'
    for name, size, mtime, is_dir in entries:
        href = name
        if is_dir:
            rows += f'<tr><td><a href="{href}">{name}</a></td><td>{size}</td><td>{mtime}</td><td></td></tr>\n'
        else:
            file_path = f"{rel_str}/{name}" if rel_str else name
            raw_url = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/{GITHUB_BRANCH}/{file_path}"
            thumb = f'<img class="thumb" src="{href}" loading="lazy">' if Path(name).suffix.lower() in IMG_EXT else ""
            rows += (
                f'<tr><td>{thumb}<a href="{href}">{name}</a></td><td>{size}</td><td>{mtime}</td>'
                f'<td><button class="copybtn" onclick="copyUrl(this, \'{raw_url}\')">Copy URL</button></td></tr>\n'
            )

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title>{STYLE}</head>
<body>
<h1>{title}</h1>
<table>
<tr><th>Name</th><th>Size</th><th>Last Modified</th><th></th></tr>
{rows}
</table>
</body></html>
"""
    (folder / "index.html").write_text(html, encoding="utf-8")

    # recurse into subdirs
    for item in folder.iterdir():
        if item.is_dir() and item.name not in SKIP_DIRS and not item.name.startswith("."):
            gen_index(item, root)

if __name__ == "__main__":
    root = Path(".").resolve()
    gen_index(root, root)
    print("Done. index.html generated for all folders.")

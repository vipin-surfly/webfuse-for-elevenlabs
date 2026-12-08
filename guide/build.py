#!/usr/bin/env python3
"""Build the Webfuse for ElevenLabs guide.

Reads _source/guide.html (images referenced as img/*.png) and writes:
  dist/guide.html         - hosted version (relative img/ references kept)
  dist/index.html         - self-contained single file (images inlined as data URIs)
  dist/practice.html      - delivery-address practice page (from the starter kit)
  dist/downloads/         - starter-kit ZIP, widget extension ZIP, prompt, script, tool reference

Usage: python3 build.py
"""
import base64
import hashlib
import json
import mimetypes
import os
import re
import shutil
import zipfile
from html import escape
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "_source")
IMG = os.path.join(SRC, "img")
DIST = os.path.join(HERE, "dist")
KIT = Path(HERE).parent / "starter-kit"

TOOL_LABELS = {
    "take_dom_snapshot": "Reads the live page.",
    "click": "Clicks an element.",
    "type": "Types into a field.",
    "navigate": "Opens a URL in the session.",
    "scroll": "Scrolls an element into view, or the page.",
    "mouse_move": "Moves the pointer, for hover menus.",
    "text_select": "Highlights text for the customer.",
    "get_current_location": "Returns the current page URL.",
}


def package_widget_extension(downloads):
    """Zip the vendored example extension (repo source, minus git metadata)."""
    source_dir = KIT / "widget-extension"
    if not (source_dir / "manifest.json").is_file():
        raise SystemExit(f"missing widget extension source: {source_dir}")
    target = downloads / "webfuse-elevenlabs-widget.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for source in sorted(p for p in source_dir.rglob("*")
                             if p.is_file() and not any(part in (".git", ".gitignore") for part in p.parts)):
            archive.write(source, source.relative_to(source_dir))
    return target


def build_assets():
    downloads = Path(DIST) / "downloads"
    downloads.mkdir(exist_ok=True)
    package_widget_extension(downloads)
    records, cards = [], []
    for source in sorted((KIT / "client-tools").glob("*.json")):
        tool = json.loads(source.read_text())
        name = tool["name"]
        records.append({
            "name": name,
            "parameters": tool["parameters"],
            "timeout_seconds": tool["response_timeout_secs"],
            "expects_response": tool["expects_response"],
        })
        definition = escape(json.dumps(tool, indent=2))
        cards.append(
            f'<details class="tool-card"><summary><code>{name}</code> — {TOOL_LABELS[name]}</summary>'
            f'<button type="button" class="copy-button" data-copy="tool-{name}">Copy tool JSON</button>'
            f'<pre><code id="tool-{name}">{definition}</code></pre></details>'
        )
    (downloads / "tool-reference.json").write_text(json.dumps(records, indent=2) + "\n")
    # Explicit allowlist: never package workspace notes, screenshots, credentials or raw captures.
    files = [KIT / name for name in (
        "README.md", "agent-prompt.md", "practice.html", "walkthrough.json",
        "evidence.json", "capture-runbook.md", "trace-template.json", "add_webfuse_tools.py")]
    files += sorted((KIT / "client-tools").glob("*.json"))
    with zipfile.ZipFile(downloads / "webfuse-elevenlabs-starter-kit.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for source in files:
            archive.write(source, str(Path("starter-kit") / source.relative_to(KIT)))
        archive.write(downloads / "tool-reference.json", "starter-kit/tool-reference.json")
    for name in ("agent-prompt.md", "walkthrough.json", "evidence.json", "trace-template.json",
                 "capture-runbook.md", "add_webfuse_tools.py"):
        shutil.copyfile(KIT / name, downloads / name)
    shutil.copyfile(KIT / "practice.html", Path(DIST) / "practice.html")
    checksums = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in sorted(downloads.iterdir())
                 if p.name != "checksums.json" and p.is_file()}
    (downloads / "checksums.json").write_text(json.dumps(checksums, indent=2) + "\n")
    return "\n".join(cards)


def inline_images(html: str) -> str:
    def repl(m):
        path, alt = m.group(1), m.group(2)
        fname = os.path.join(IMG, os.path.basename(path))
        if not os.path.exists(fname):
            raise SystemExit(f"missing image: {fname}")
        mime = mimetypes.guess_type(fname)[0] or "image/png"
        b64 = base64.b64encode(open(fname, "rb").read()).decode()
        # The match ends after alt: preserve the original loading attribute and
        # closing bracket. Adding ">" here renders the remainder as visible text.
        return f'<img src="data:{mime};base64,{b64}" alt="{alt}"'

    return re.sub(r'<img src="(img/[^"]+)" alt="([^"]*)"', repl, html)


def main():
    os.makedirs(DIST, exist_ok=True)
    html = open(os.path.join(SRC, "guide.html")).read()
    html = html.replace("<!-- TOOL_REFERENCE -->", build_assets())
    html = html.replace("<!-- CANONICAL_PROMPT -->", escape((KIT / "agent-prompt.md").read_text()))
    html = html.replace("<!-- ADD_TOOLS_SCRIPT -->", escape((KIT / "add_webfuse_tools.py").read_text()))

    # sanity: every referenced image exists
    refs = re.findall(r'src="(img/[^"]+)"', html)
    missing = [r for r in refs if not os.path.exists(os.path.join(IMG, os.path.basename(r)))]
    if missing:
        raise SystemExit(f"missing images: {missing}")

    # hosted version: copy html + img dir
    hosted = os.path.join(DIST, "guide.html")
    open(hosted, "w").write(html)
    img_dist = os.path.join(DIST, "img")
    if os.path.isdir(img_dist):
        shutil.rmtree(img_dist)
    shutil.copytree(IMG, img_dist)

    # self-contained version
    selfcontained = inline_images(html)
    out = os.path.join(DIST, "index.html")
    open(out, "w").write(selfcontained)

    size = os.path.getsize(out)
    print(f"built {hosted} ({len(refs)} images referenced)")
    print(f"built {out} (self-contained, {size/1024:.0f} KB)")
    print("Upload the complete dist directory: downloads and practice.html are separate assets.")


if __name__ == "__main__":
    main()

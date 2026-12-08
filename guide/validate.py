#!/usr/bin/env python3
"""Check publication links, generated contracts and downloadable package."""
import hashlib
import json
import re
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
KIT = ROOT.parent / "starter-kit"
VOID = set("area base br col embed hr img input link meta param source track wbr".split())


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.stack, self.ids, self.links = path, [], set(), []
        self.feed(path.read_text())
        assert not self.stack, (path, self.stack)

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            assert len([key for key, _ in attrs if key == "loading"]) <= 1, (self.path, "duplicate loading attribute")
        attrs = dict(attrs)
        if tag not in VOID:
            self.stack.append(tag)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, "duplicate id", attrs["id"])
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])

    def handle_endtag(self, tag):
        if tag not in VOID:
            assert self.stack and self.stack.pop() == tag, (self.path, self.getpos(), tag)

    def handle_data(self, data):
        if not any(tag in self.stack for tag in ("script", "style", "code", "pre")):
            assert not re.search(r'loading\s*=\s*[\"\x27]lazy[\"\x27]\s*>', data), (self.path, self.getpos(), "visible image attribute fragment")


pages = {p: Page(p) for p in DIST.glob("*.html")}
for path, page in pages.items():
    for link in page.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        assert target.is_file(), (path, "missing asset", link)
        if url.fragment:
            assert target in pages and unquote(url.fragment) in pages[target].ids, (path, "missing anchor", link)
    text = path.read_text()
    assert not re.search(r'<!-- (TOOL_REFERENCE|CANONICAL_PROMPT|DEMO_VIDEO|WALKTHROUGH|ADD_TOOLS_SCRIPT) -->', text)

reference = json.loads((DIST / "downloads/tool-reference.json").read_text())
assert len(reference) == 8
tools = {json.loads(p.read_text())["name"]: json.loads(p.read_text()) for p in (KIT / "client-tools").glob("*.json")}


def check_arguments(name, args):
    params = {p["id"]: p for p in tools[name]["parameters"]}
    assert set(args) <= set(params), (name, args)
    assert all(p["id"] in args for p in params.values() if p.get("required"))
    for key, value in args.items():
        kind = params[key]["type"]
        assert ((kind == "string" and isinstance(value, str))
                or (kind == "number" and type(value) in (int, float))
                or (kind == "integer" and type(value) is int)), (name, key, kind)


for step in json.loads((KIT / "walkthrough.json").read_text())["steps"]:
    if "tool" in step:
        check_arguments(step["tool"], step["arguments"])
with zipfile.ZipFile(DIST / "downloads/webfuse-elevenlabs-starter-kit.zip") as archive:
    assert archive.testzip() is None
    assert archive.read("starter-kit/agent-prompt.md") == (KIT / "agent-prompt.md").read_bytes()
    assert archive.read("starter-kit/add_webfuse_tools.py") == (KIT / "add_webfuse_tools.py").read_bytes()
    assert len(archive.namelist()) == 17
with zipfile.ZipFile(DIST / "downloads/webfuse-elevenlabs-widget.zip") as archive:
    assert archive.testzip() is None
    names = archive.namelist()
    assert "manifest.json" in names and "popup.js" in names
    assert "elevenlabs_tools/take_dom_snapshot.json" in names
    assert "wss://*.elevenlabs.io/*" in archive.read("manifest.json").decode(), "widget manifest missing wss host permission"
for name, digest in json.loads((DIST / "downloads/checksums.json").read_text()).items():
    assert hashlib.sha256((DIST / "downloads" / name).read_bytes()).hexdigest() == digest
secret_pattern = re.compile(r'(?:\b(?:ak|wk)_[A-Za-z0-9_-]{16,}|\bsk-[A-Za-z0-9_-]{20,}|-----BEGIN .*PRIVATE KEY-----)')
extension_files = [p for p in (KIT / "widget-extension").rglob("*")
                  if p.is_file() and p.suffix in {".js", ".json", ".html", ".md"}]
for path in [*KIT.glob("*.md"), *KIT.glob("*.json"), *KIT.glob("*.py"), *extension_files, ROOT / "_source/guide.html"]:
    assert not secret_pattern.search(path.read_text()), f"credential-shaped content: {path}"
print(f"PASS: {len(pages)} HTML pages, balanced tags, unique IDs, local links/anchors, 8 tool schemas, walkthrough arguments, both ZIPs, checksums, text credential scan")

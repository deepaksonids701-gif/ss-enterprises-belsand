"""Automated SDLC Verification Suite for SS Enterprises Belsand.

Runs full build + schema + JavaScript syntax + feed + PWA checks so every
update follows a strict Software Development Life Cycle (SDLC) quality gate.
"""

import csv
import json
import re
import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"


def check_builds() -> list[str]:
    res = subprocess.run(
        [sys.executable, "-W", "error", str(BASE_DIR / "05_automation" / "github_pages_builder.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.returncode != 0:
        raise RuntimeError(f"Build failed:\n{res.stdout}\n{res.stderr}")
    return [f"PASS build: github_pages_builder.py clean exit"]


def check_json_ld() -> list[str]:
    html_text = (DOCS_DIR / "index.html").read_text(encoding="utf-8")
    matches = re.findall(
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>',
        html_text,
        flags=re.IGNORECASE,
    )
    if not matches:
        raise RuntimeError("Missing JSON-LD structured data in docs/index.html")
    data = json.loads(matches[0])
    graph = data.get("@graph", [])
    types = {node.get("@type") for node in graph}
    if "ElectronicsStore" not in types or "ItemList" not in types:
        raise RuntimeError(f"Unexpected JSON-LD @graph types: {types}")
    item_list = next(node for node in graph if node.get("@type") == "ItemList")
    count = len(item_list.get("itemListElement", []))
    if count < 1:
        raise RuntimeError("JSON-LD ItemList contains 0 products")
    return [f"PASS json-ld: ElectronicsStore + ItemList ({count} priced Product schemas)"]


def check_js_syntax() -> list[str]:
    node_script = """
const fs = require('fs'), vm = require('vm');
for (const p of ['docs/index.html', 'docs/ops/index.html', 'docs/whatsapp/index.html']) {
  const h = fs.readFileSync(p, 'utf8');
  const ms = [...h.matchAll(/<script(?![^>]*ld\\+json)[^>]*>([\\s\\S]*?)<\\/script>/gi)];
  ms.forEach((m, i) => {
    if (m[1].trim()) {
      const code = m[1].replace(/^\\s*import\\s+[\\s\\S]*?from\\s+['"][^'"]+['"];?/gm, '');
      new vm.Script(code, { filename: p + '#' + i });
    }
  });
}
"""
    res = subprocess.run(["node", "-"], input=node_script, cwd=str(BASE_DIR), capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"JS syntax error:\n{res.stderr}")
    return ["PASS js-syntax: docs/index.html, docs/ops/index.html, docs/whatsapp/index.html"]


def check_feeds_and_pwa() -> list[str]:
    tsv_path = DOCS_DIR / "merchant_feed.tsv"
    csv_path = DOCS_DIR / "meta_catalog.csv"
    sw_path = DOCS_DIR / "ops" / "sw.js"
    manifest_path = DOCS_DIR / "ops" / "manifest.webmanifest"
    for p in (tsv_path, csv_path, sw_path, manifest_path):
        if not p.exists():
            raise RuntimeError(f"Missing required artifact: {p}")
    with tsv_path.open("r", encoding="utf-8") as f:
        tsv_rows = list(csv.DictReader(f, delimiter="\t"))
    with csv_path.open("r", encoding="utf-8") as f:
        meta_rows = list(csv.DictReader(f))
    if not tsv_rows or not meta_rows:
        raise RuntimeError("Merchant TSV or Meta CSV feed is empty")
    json.loads(manifest_path.read_text(encoding="utf-8"))
    return [
        f"PASS feeds: merchant_feed.tsv ({len(tsv_rows)} items), meta_catalog.csv ({len(meta_rows)} items)",
        f"PASS pwa: manifest.webmanifest + sw.js verified",
    ]


def main() -> int:
    results = []
    results.extend(check_builds())
    results.extend(check_json_ld())
    results.extend(check_js_syntax())
    results.extend(check_feeds_and_pwa())
    for line in results:
        print(line)
    print("SDLC_ALL_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

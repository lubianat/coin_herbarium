"""Fail if any internal link/asset in docs/ points to a missing file. Run: python src/check_links.py"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

DOCS = Path(__file__).parent.parent / "docs"
broken = []
for page in DOCS.rglob("*.html"):
    for url in re.findall(r'(?:href|src)="([^"#]+)"', page.read_text()):
        if re.match(r"[a-z]+:|//|\{", url):  # external or template placeholder
            continue
        if not (page.parent / unquote(url)).resolve().is_file():
            broken.append(f"{page.relative_to(DOCS)} -> {url}")
print("\n".join(broken) or "all internal links OK")
sys.exit(bool(broken))

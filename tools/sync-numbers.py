#!/usr/bin/env python3
"""Copy the figures shown on the page from the CV repository into index.html.

The CV build (kursatkara/cv_kara, scripts/build_cv.py) writes generated/site_numbers.json.
Every element in index.html with data-n="<key>" gets that key's value as its text, and the
"Counts as of <as-of>...</as-of>" comment under the Research record gets the as-of month.

Usage (from the website repository root):
    python3 tools/sync-numbers.py [path/to/site_numbers.json]    # update index.html
    python3 tools/sync-numbers.py --check [path]                   # report drift, change nothing
The default path is ../cv_kara/generated/site_numbers.json.
"""
import html, json, re, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--check"]
check = "--check" in sys.argv
src = Path(args[0]) if args else Path(__file__).resolve().parents[1].parent / "cv_kara" / "generated" / "site_numbers.json"
page = Path(__file__).resolve().parents[1] / "index.html"
numbers = json.loads(src.read_text(encoding="utf-8"))
text = page.read_text(encoding="utf-8")

changes, unknown = [], []
def repl(m):
    key, old = m.group(3), m.group(4)
    if key not in numbers:
        unknown.append(key)
        return m.group(0)
    new = html.escape(str(numbers[key]), quote=False)
    if new != old:
        changes.append(f"{key}: {old} -> {new}")
    return m.group(1) + new + m.group(5)

# <tag ... data-n="key" ...>value</tag>; values never contain markup
text = re.sub(r'(<(\w+)\b[^>]*\bdata-n="([^"]+)"[^>]*>)([^<]*)(</\2>)', repl, text)
as_of = numbers.get("as_of")
if as_of:
    def asof(m):
        if m.group(1) != as_of:
            changes.append(f"as_of: {m.group(1)} -> {as_of}")
        return f"<as-of>{as_of}</as-of>"
    text = re.sub(r"<as-of>([^<]*)</as-of>", asof, text)

if unknown:
    print("Unknown data-n keys (not in site_numbers.json):", ", ".join(sorted(set(unknown))))
if not changes:
    print("Figures are up to date.")
else:
    print("\n".join(changes))
    if check:
        sys.exit(1)
    page.write_text(text, encoding="utf-8")
    print(f"Updated {page.name}. Also update 'Last updated' in the footer and <lastmod> in sitemap.xml.")
if unknown:
    sys.exit(2)

"""Check the public reading and play paths offline, without Steam credentials."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


root = Path.cwd()
readme = Path("README.md").read_text(encoding="utf-8")
demo = "https://store.steampowered.com/app/5107690/"
game = "https://store.steampowered.com/app/4338300/"
links = re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", readme)
for label, url in (("试玩", demo), ("游戏本体", game)):
    if not any(label in text and target == url for text, target in links):
        raise SystemExit(f"Missing or mismatched Steam destination for {label}: {url}")

errors = []
count = 0
for path in [*root.glob("*.md"), *(root / "docs").rglob("*.md")]:
    text = re.sub(r"^```.*?^```[^\n]*", "",
                  path.read_text(encoding="utf-8"), flags=re.M | re.S)
    for link in re.findall(r"\]\(([^)\s]+)\)", text):
        target = urlsplit(link)
        if target.scheme or target.netloc or not target.path:
            continue
        dest = (path.parent / unquote(target.path)).resolve()
        count += 1
        if not dest.is_relative_to(root) or not dest.exists():
            errors.append(f"{path.relative_to(root)}: {link}")
if not any((root / "examples").glob("*.gd")):
    errors.append("No GDScript examples available")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Verified distinct demo and game destinations, example availability and {count} local links.")

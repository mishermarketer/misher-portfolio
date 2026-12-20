"""Seed scripts/lastmod.json from git history.

For every sitemap page without a dateModified, walk back through the commits that
touched its file and find the commit that introduced its current content (by the
same fingerprint finalize.py uses, which ignores nav, footer, scripts and other
site-wide boilerplate). That commit's date becomes the page's lastmod.

Run once from a clean checkout:  python3 scripts/seed_lastmod.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import finalize  # noqa: E402

ROOT = finalize.ROOT


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


def main():
    sitemap = (ROOT / "sitemap.xml").read_text()
    urls = [u[len(finalize.SITE_URL):] for u in re.findall(r"<loc>([^<]+)</loc>", sitemap)]
    db = {}
    for url in urls:
        path = finalize.file_for(url)
        rel = path.relative_to(ROOT).as_posix()
        html = path.read_text()
        if re.search(r'"dateModified": "\d{4}-\d{2}-\d{2}', html):
            continue
        fp = finalize.content_fingerprint(html)
        date = None
        for line in git("log", "--format=%H %cs", "--", rel).splitlines():
            sha, day = line.split()
            old = git("show", f"{sha}:{rel}")
            if not old or finalize.content_fingerprint(old) != fp:
                break
            date = day
        db[url] = {"fp": fp, "date": date or git("log", "-1", "--format=%cs", "--", rel).strip()}
        print(f"{db[url]['date']}  {url}")
    finalize.LASTMOD_DB.write_text(json.dumps(dict(sorted(db.items())), indent=1) + "\n")


if __name__ == "__main__":
    main()

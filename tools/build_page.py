"""Build summaries_html/kl-ideas.html from transcripts/summaries/KL-ideas-RiceRadio.md.

Everything the page used to get by hand after pandoc is done here, so the page can be rebuilt after any change to the
Markdown (including `cite refresh --apply --build`, which runs this from projects.json):
  - pandoc: -f markdown with GitHub-style heading ids, straight quotes, no $...$ maths; table of contents to depth 2;
  - the site nav bar and the cache-busted stylesheet;
  - links rewritten for where the page sits: ../TXT/ -> ../transcripts/TXT/, citations-sidecar.md -> .html;
  - pandoc's <colgroup> width hints on tables removed (the page never had them).
Content (wording, order) lives only in the Markdown. Run from the repo root: python3 tools/build_page.py
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "transcripts/summaries/KL-ideas-RiceRadio.md"
OUT = ROOT / "summaries_html/kl-ideas.html"
TITLE = "KL's Ideas — RiceRadio Transcripts"
CSS = "../style.css?v=20261114"
NAV = ('<div class="site-nav"><a href="../index.html">&larr; Index</a> · <a href="kl-ideas.html">KL\'s Ideas</a> · '
       '<a href="citations-sidecar.html">Citation Sidecar</a></div>\n\n')


def build(md: Path = MD) -> str:
    cmd = ["pandoc", str(md), "--standalone", "--toc", "--toc-depth=2", "-c", CSS,
           "-f", "markdown+gfm_auto_identifiers-smart-tex_math_dollars", "-t", "html5", "--metadata", f"title={TITLE}"]
    page = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    page = page.replace("<body>\n", "<body>\n" + NAV, 1)
    page = re.sub(r'href="\.\./TXT/', 'href="../transcripts/TXT/', page)
    page = re.sub(r'href="citations-sidecar\.md(#|")', r'href="citations-sidecar.html\1', page)
    page = re.sub(r"<colgroup>.*?</colgroup>\n", "", page, flags=re.S)
    return page


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")

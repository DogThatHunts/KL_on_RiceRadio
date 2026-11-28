"""Build the two pages from their Markdown: summaries_html/kl-ideas.html (KL-ideas-RiceRadio.md) and
summaries_html/citations-sidecar.html (citations-sidecar.md).

Everything the page used to get by hand after pandoc is done here, so the page can be rebuilt after any change to the
Markdown (including `cite refresh --apply --build`, which runs this from projects.json):
  - pandoc: the ideas page as -f markdown with GitHub-style heading ids, straight quotes, no $...$ maths and a table
    of contents to depth 2; the sidecar as -f gfm with no table of contents (as each was first built);
  - the site nav bar and the cache-busted stylesheet;
  - links rewritten for where the page sits: ../TXT/ -> ../transcripts/TXT/, citations-sidecar.md -> .html;
  - pandoc's <colgroup> width hints on tables removed (the page never had them).
Content (wording, order) lives only in the Markdown. Run: python3 tools/build_page.py [out_dir]
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "transcripts/summaries"
OUT = ROOT / "summaries_html"
CSS = "../style.css?v=20261114"
NAV = ('<div class="site-nav"><a href="../index.html">&larr; Index</a> · <a href="kl-ideas.html">KL\'s Ideas</a> · '
       '<a href="citations-sidecar.html">Citation Sidecar</a></div>\n\n')
PAGES = [  # (markdown, page, title, pandoc options)
    ("KL-ideas-RiceRadio.md", "kl-ideas.html", "KL's Ideas — RiceRadio Transcripts",
     ["-f", "markdown+gfm_auto_identifiers-smart-tex_math_dollars", "--toc", "--toc-depth=2"]),
    ("citations-sidecar.md", "citations-sidecar.html", "Citation Sidecar — RiceRadio Transcripts", ["-f", "gfm"]),
]


def build(md: Path, title: str, opts: list) -> str:
    cmd = ["pandoc", str(md), "--standalone", "-c", CSS, *opts, "-t", "html5", "--metadata", f"title={title}"]
    page = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    page = page.replace("<body>\n", "<body>\n" + NAV, 1)
    page = re.sub(r'href="\.\./TXT/', 'href="../transcripts/TXT/', page)
    page = re.sub(r'href="citations-sidecar\.md(#|")', r'href="citations-sidecar.html\1', page)
    page = re.sub(r'href="KL-ideas-RiceRadio\.md(#|")', r'href="kl-ideas.html\1', page)
    page = re.sub(r"<colgroup>.*?</colgroup>\n", "", page, flags=re.S)
    return page


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    for md, html, title, opts in PAGES:
        (out / html).write_text(build(SRC / md, title, opts), encoding="utf-8")
        print(f"wrote {out / html}")
